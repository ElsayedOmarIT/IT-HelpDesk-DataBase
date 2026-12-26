#!/usr/bin/env python3
"""Generate actual sample output using the portable SQLite harness."""
import csv
from portable_db import connect,ROOT
def main():
    db=connect()
    out=ROOT/"reports"/"sample"
    out.mkdir(parents=True,exist_ok=True)
    for path in sorted((ROOT/"sql/reports").glob("*.sql")):
        cursor=db.execute(path.read_text())
        with (out/(path.stem+".csv")).open("w",newline="",encoding="utf-8") as f:
            writer=csv.writer(f)
            writer.writerow([col[0] for col in cursor.description])
            writer.writerows(cursor.fetchall())
    print(f"Exported {len(list(out.glob('*.csv')))} sample CSVs from SQLite compatibility harness.")
if __name__=="__main__":
    main()
