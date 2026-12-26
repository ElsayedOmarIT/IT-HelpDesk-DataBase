"""SQLite compatibility harness; not a substitute for real MySQL integration."""
from datetime import datetime
from pathlib import Path
import re
import sqlite3
ROOT=Path(__file__).resolve().parents[1]

def connect():
    db=sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys=ON")
    def diff(unit,start,end):
        if start is None or end is None:
            return None
        return int((datetime.fromisoformat(end)-datetime.fromisoformat(start)).total_seconds()/60)
    db.create_function("TIMESTAMPDIFF",3,diff)
    for path in sorted((ROOT/"sql/init").glob("*.sql")):
        sql=path.read_text()
        sql=sql.replace("START TRANSACTION;","BEGIN TRANSACTION;")
        sql=re.sub(r"TIMESTAMPDIFF\(MINUTE,", "TIMESTAMPDIFF('MINUTE',",sql)
        db.executescript(sql)
    return db
