"""Create or rotate the password for a local administrator account."""

import argparse
from getpass import getpass

from app.core.config import get_settings
from app.core.database import get_database
from app.domains.auth.service import AuthService


def _arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--username", default="admin")
    parser.add_argument("--display-name", default="Camunda Quest Admin")
    parser.add_argument("--email", default=None)
    parser.add_argument(
        "--password",
        help="Local password. Omit to enter it without terminal echo.",
    )
    return parser.parse_args()


def main() -> None:
    arguments = _arguments()
    password = arguments.password or getpass("Admin password: ")
    database = get_database()
    database.create_schema()
    with database.session_factory() as session:
        account = AuthService(session, get_settings()).create_or_update_admin(
            username=arguments.username,
            password=password,
            display_name=arguments.display_name,
            email=arguments.email,
        )
    print(
        f"Administrator @{account.username} is ready with learner id "
        f"{account.learner_id}."
    )


if __name__ == "__main__":
    main()
