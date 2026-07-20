"""Persistence operations for local authentication accounts."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domains.auth.models import AuthAccount


class AuthRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, account: AuthAccount) -> None:
        self.session.add(account)

    def by_id(self, account_id: str) -> AuthAccount | None:
        return self.session.get(AuthAccount, account_id)

    def by_username(self, username: str) -> AuthAccount | None:
        return self.session.scalar(
            select(AuthAccount).where(AuthAccount.username == username)
        )

    def by_learner_id(self, learner_id: str) -> AuthAccount | None:
        return self.session.scalar(
            select(AuthAccount).where(AuthAccount.learner_id == learner_id)
        )
