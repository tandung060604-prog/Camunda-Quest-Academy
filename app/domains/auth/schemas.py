"""Transport and request-context schemas for local accounts."""

from dataclasses import dataclass
from datetime import datetime

from pydantic import BaseModel, Field

from app.domains.profiles.schemas import LearnerProfileCreate


class AccountRegistration(BaseModel):
    username: str = Field(min_length=3, max_length=40)
    password: str = Field(min_length=8, max_length=128)
    profile: LearnerProfileCreate


class LoginCredentials(BaseModel):
    username: str = Field(min_length=1, max_length=40)
    password: str = Field(min_length=1, max_length=128)


class AccountRead(BaseModel):
    id: str
    learner_id: str
    username: str
    role: str
    created_at: datetime
    last_login_at: datetime | None


@dataclass(frozen=True, slots=True)
class AuthPrincipal:
    account_id: str
    learner_id: str
    username: str
    role: str

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"
