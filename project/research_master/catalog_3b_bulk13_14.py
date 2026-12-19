"""Create the read-only Bulk12 pending position catalog for evidence review."""
import argparse
import sqlite3
from pathlib import Path

from organize_3b_bulk12 import require, sha
from prepare_3b_bulk14 import BASE12


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("working_db", type=Path)
    args = parser.parse_args()
    require(sha(args.base) == BASE12, "Bulk12 SHA-256")
    require(not args.working_db.exists(), "working catalog already exists")
    connection = sqlite3.connect(args.working_db, uri=True)
    try:
        connection.execute("attach database ? as original", (args.base.resolve().as_uri() + "?mode=ro&immutable=1",))
        connection.executescript("""
            CREATE TABLE pending AS
              SELECT source_id,section,locator,column_index,field,pointer,value,bulk11_status
              FROM original.org3br_pending;
            CREATE INDEX p_src ON pending(source_id,section,locator);
        """)
        require(connection.execute("select count(*) from pending").fetchone() == (440259,), "pending count")
    finally:
        connection.close()


if __name__ == "__main__":
    main()
