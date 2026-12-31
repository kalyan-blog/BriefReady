"""Provision or verify the dedicated demo identity without printing credentials."""

import argparse

from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError

from app.database.session import SessionLocal
from app.services.demo import prune, setup

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prune", action="store_true", help="Only remove expired demo workspaces")
    args = parser.parse_args()
    with SessionLocal() as db:
        try:
            if args.prune:
                count = prune(db)
                db.commit()
                print(f"Expired demo workspaces removed: {count}")
            else:
                setup(db)
                print("Dedicated demo account ready.")
        except HTTPException as exc:
            raise SystemExit(f"Demo setup failed ({exc.status_code}): {exc.detail}") from None
        except SQLAlchemyError:
            raise SystemExit(
                "Demo database setup failed. Check the database and migrations."
            ) from None
