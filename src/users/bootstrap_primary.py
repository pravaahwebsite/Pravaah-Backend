"""Provision the first Primary SuperAccount by verified internal user ID."""

from argparse import ArgumentParser
from uuid import UUID

from sqlalchemy.exc import IntegrityError

from src.utils.db import Session

from .models import User


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--user-id", type=UUID, required=True)
    args = parser.parse_args()
    with Session() as db:
        if db.query(User.id).filter(User.is_primary.is_(True)).first():
            raise SystemExit(
                "A Primary SuperAccount already exists. Use the dashboard to transfer it."
            )
        user = db.get(User, str(args.user_id), with_for_update=True)
        if not user:
            raise SystemExit(
                "User not found. Sign up first and verify the account's ID."
            )
        user.role = "superaccount"
        user.is_primary = True
        try:
            db.commit()
        except IntegrityError as error:
            raise SystemExit(
                "A Primary SuperAccount already exists or the account could not be updated."
            ) from error
        print(f"Primary SuperAccount assigned to user ID {user.id}.")


if __name__ == "__main__":
    main()
