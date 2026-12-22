"""One-time script: copy existing data.json content into the database.

Run this once, right after upgrading to database storage, so requests
you already logged aren't lost. Safe to run more than once — it skips
any id that's already in the database.
"""

import json
import os

from models import RequestRow, get_session

JSON_FILE = "data.json"


def main():
    if not os.path.exists(JSON_FILE):
        print("No data.json found — nothing to migrate.")
        return

    with open(JSON_FILE) as f:
        old_requests = json.load(f)

    session = get_session()
    existing_ids = {row.id for row in session.query(RequestRow).all()}

    added = 0
    for r in old_requests:
        if r["id"] in existing_ids:
            continue
        session.add(
            RequestRow(
                id=r["id"],
                unit=r["unit"],
                description=r["description"],
                priority=r["priority"],
                done=r["done"],
            )
        )
        added += 1

    session.commit()
    session.close()
    print(f"Migrated {added} request(s) from data.json into the database.")


if __name__ == "__main__":
    main()
