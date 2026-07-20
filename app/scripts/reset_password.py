"""Rotate a local learner or administrator password without changing its role."""

import argparse
from getpass import getpass

from app.core.config import get_settings
from app.core.database import get_database
from app.domains.auth.service import AuthService


def _arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--username", required=True)
    parser.add_argument(
        "--password",
        help="New local password. Omit to enter it without terminal echo.",
    )
    return parser.parse_args()


def main() -> None:
    arguments = _arguments()
    password = arguments.password or getpass("New password: ")
    database = get_database()
    database.create_schema()
    with database.session_factory() as session:
        account = AuthService(session, get_settings()).rotate_password(
            username=arguments.username,
            password=password,
        )
    print(f"Password rotated for @{account.username}; role remains {account.role}.")


if __name__ == "__main__":
    main()
