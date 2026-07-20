"""Password hashing, account lifecycle, and signed local sessions."""

import base64
import binascii
from datetime import UTC, datetime, timedelta
import hashlib
import hmac
import json
import re
import secrets
from uuid import uuid4

from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.domains.auth.errors import (
    InvalidCredentialsError,
    InvalidRegistrationError,
    UsernameConflictError,
)
from app.domains.auth.models import AuthAccount
from app.domains.auth.repository import AuthRepository
from app.domains.auth.schemas import (
    AccountRead,
    AccountRegistration,
    AuthPrincipal,
    LoginCredentials,
)
from app.domains.profiles.models import utc_now
from app.domains.profiles.schemas import LearnerProfileCreate
from app.domains.profiles.service import ProfileService

_USERNAME_PATTERN = re.compile(r"^[a-z0-9](?:[a-z0-9._-]{1,38}[a-z0-9])?$")
_SCRYPT_N = 2**14
_SCRYPT_R = 8
_SCRYPT_P = 1
_SESSION_VERSION = 1


def _encode_bytes(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")


def _decode_bytes(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))


def _normalize_username(value: str) -> str:
    normalized = value.strip().lower()
    if not _USERNAME_PATTERN.fullmatch(normalized):
        raise InvalidRegistrationError(
            "Username must be 3-40 lowercase letters, numbers, dots, dashes, or underscores."
        )
    return normalized


def _validate_password(value: str) -> str:
    if not 8 <= len(value) <= 128:
        raise InvalidRegistrationError("Password must be 8-128 characters.")
    return value


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=_SCRYPT_N,
        r=_SCRYPT_R,
        p=_SCRYPT_P,
        dklen=32,
    )
    return f"scrypt${_SCRYPT_N}${_SCRYPT_R}${_SCRYPT_P}${_encode_bytes(salt)}${_encode_bytes(derived)}"


def verify_password(password: str, encoded: str) -> bool:
    try:
        algorithm, n_raw, r_raw, p_raw, salt_raw, digest_raw = encoded.split("$")
        if algorithm != "scrypt":
            return False
        expected = _decode_bytes(digest_raw)
        derived = hashlib.scrypt(
            password.encode("utf-8"),
            salt=_decode_bytes(salt_raw),
            n=int(n_raw),
            r=int(r_raw),
            p=int(p_raw),
            dklen=len(expected),
        )
    except (ValueError, TypeError, binascii.Error):
        return False
    return hmac.compare_digest(derived, expected)


class AuthService:
    def __init__(self, session: Session, settings: Settings) -> None:
        self.session = session
        self.settings = settings
        self.repository = AuthRepository(session)

    def register(self, payload: AccountRegistration) -> tuple[AuthAccount, str]:
        username = _normalize_username(payload.username)
        password = _validate_password(payload.password)
        if self.repository.by_username(username) is not None:
            raise UsernameConflictError()
        try:
            profile = ProfileService(self.session).create_pending(payload.profile)
            account = AuthAccount(
                id=str(uuid4()),
                learner_id=profile.id,
                username=username,
                password_hash=hash_password(password),
                role="learner",
            )
            self.repository.add(account)
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            raise UsernameConflictError() from error
        except SQLAlchemyError:
            self.session.rollback()
            raise
        return account, self.issue_session(account)

    def authenticate(self, payload: LoginCredentials) -> tuple[AuthAccount, str]:
        username = payload.username.strip().lower()
        account = self.repository.by_username(username)
        if account is None or not verify_password(payload.password, account.password_hash):
            raise InvalidCredentialsError()
        account.last_login_at = utc_now()
        self.session.commit()
        return account, self.issue_session(account)

    def create_or_update_admin(
        self,
        *,
        username: str,
        password: str,
        display_name: str,
        email: str | None = None,
    ) -> AuthAccount:
        normalized = _normalize_username(username)
        validated_password = _validate_password(password)
        account = self.repository.by_username(normalized)
        try:
            if account is None:
                profile = ProfileService(self.session).create_pending(
                    LearnerProfileCreate(
                        display_name=display_name,
                        email=email,
                        avatar="workflow-builder",
                    )
                )
                account = AuthAccount(
                    id=str(uuid4()),
                    learner_id=profile.id,
                    username=normalized,
                    password_hash=hash_password(validated_password),
                    role="admin",
                )
                self.repository.add(account)
            else:
                profile = ProfileService(self.session).get(account.learner_id)
                profile.display_name = display_name
                profile.email = email.strip().lower() if email else None
                profile.updated_at = utc_now()
                account.password_hash = hash_password(validated_password)
                account.role = "admin"
                account.updated_at = utc_now()
            self.session.commit()
        except SQLAlchemyError:
            self.session.rollback()
            raise
        return account

    def rotate_password(self, *, username: str, password: str) -> AuthAccount:
        normalized = _normalize_username(username)
        validated_password = _validate_password(password)
        account = self.repository.by_username(normalized)
        if account is None:
            raise InvalidCredentialsError()
        account.password_hash = hash_password(validated_password)
        account.updated_at = utc_now()
        try:
            self.session.commit()
        except SQLAlchemyError:
            self.session.rollback()
            raise
        return account

    def issue_session(self, account: AuthAccount) -> str:
        expires_at = datetime.now(UTC) + timedelta(
            hours=self.settings.auth_session_hours
        )
        payload = json.dumps(
            {
                "account_id": account.id,
                "expires_at": int(expires_at.timestamp()),
                "nonce": secrets.token_hex(8),
                "version": _SESSION_VERSION,
            },
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        encoded_payload = _encode_bytes(payload)
        signature = hmac.new(
            self.settings.auth_secret.encode("utf-8"),
            encoded_payload.encode("ascii"),
            hashlib.sha256,
        ).digest()
        return f"{encoded_payload}.{_encode_bytes(signature)}"

    def principal_from_session(self, token: str | None) -> AuthPrincipal | None:
        if not token:
            return None
        try:
            encoded_payload, encoded_signature = token.split(".", 1)
            expected = hmac.new(
                self.settings.auth_secret.encode("utf-8"),
                encoded_payload.encode("ascii"),
                hashlib.sha256,
            ).digest()
            if not hmac.compare_digest(expected, _decode_bytes(encoded_signature)):
                return None
            payload = json.loads(_decode_bytes(encoded_payload))
            if payload.get("version") != _SESSION_VERSION:
                return None
            if int(payload["expires_at"]) <= int(datetime.now(UTC).timestamp()):
                return None
            account = self.repository.by_id(str(payload["account_id"]))
        except (
            KeyError,
            TypeError,
            ValueError,
            binascii.Error,
            json.JSONDecodeError,
        ):
            return None
        return self.principal(account) if account else None

    def account_for_learner(self, learner_id: str) -> AuthAccount | None:
        return self.repository.by_learner_id(learner_id)

    @staticmethod
    def principal(account: AuthAccount) -> AuthPrincipal:
        return AuthPrincipal(
            account_id=account.id,
            learner_id=account.learner_id,
            username=account.username,
            role=account.role,
        )

    @staticmethod
    def read(account: AuthAccount) -> AccountRead:
        return AccountRead(
            id=account.id,
            learner_id=account.learner_id,
            username=account.username,
            role=account.role,
            created_at=account.created_at,
            last_login_at=account.last_login_at,
        )
