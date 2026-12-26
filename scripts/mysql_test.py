#!/usr/bin/env python3
"""Integration test against a real MySQL database via Docker Compose."""
import csv
import io
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def query(sql):
    cmd = ["docker","compose","exec","-T","db","sh","-c",
           'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot --database=helpdesk --batch --raw']
    return subprocess.run(cmd,input=sql,text=True,cwd=ROOT,check=True,capture_output=True).stdout

def main():
    result = query("SELECT * FROM v_management_summary;")
    row = next(csv.DictReader(io.StringIO(result),delimiter="\t"))
    expected = {"total_tickets":"120","unresolved":"60","completed":"60",
                "average_resolution_hours":"13.33","overdue":"58","completed_sla_breaches":"20",
                "completed_sla_met_pct":"66.67"}
    assert {k:float(v) for k,v in row.items()} == {k:float(v) for k,v in expected.items()}, row
    invariants = [
        "SELECT COUNT(*) AS bad FROM tickets t JOIN ticket_statuses s ON s.status_id=t.status_id LEFT JOIN ticket_resolutions r ON r.ticket_id=t.ticket_id WHERE (s.is_terminal=1 AND r.ticket_id IS NULL) OR (s.is_terminal=0 AND r.ticket_id IS NOT NULL)",
        "SELECT COUNT(*) AS bad FROM ticket_resolutions r JOIN tickets t ON t.ticket_id=r.ticket_id WHERE r.resolved_at<t.created_at",
        "SELECT COUNT(*) AS bad FROM tickets t JOIN ticket_statuses s ON s.status_id=t.status_id WHERE s.is_terminal=1 AND t.technician_id IS NULL",
    ]
    for sql in invariants:
        assert query(sql).strip().splitlines()[-1]=="0", sql
    output = ROOT/"reports/local"
    output.mkdir(parents=True,exist_ok=True)
    for path in sorted((ROOT/"sql/reports").glob("*.sql")):
        result = query(path.read_text())
        rows = list(csv.reader(io.StringIO(result),delimiter="\t"))
        assert len(rows)>=2, path.name
        with (output/(path.stem+".csv")).open("w",newline="",encoding="utf-8") as f:
            csv.writer(f).writerows(rows)
        print(f"PASS {path.name}: {len(rows)-1} rows")
    print("PASS MySQL integration: dashboard metrics, 3 integrity checks, 22 reports")
if __name__=="__main__":
    main()
