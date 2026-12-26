import csv
import importlib.util
from pathlib import Path
import sqlite3
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from portable_db import connect
from generate_seed import build_seed
from build_reports import REPORTS

class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.db=connect()
    def tearDown(self):
        self.db.close()
    def scalar(self,sql):
        return self.db.execute(sql).fetchone()[0]
    def test_seed_reproducible(self):
        self.assertEqual(build_seed(),(ROOT/"sql/init/02_seed.sql").read_text())
    def test_counts(self):
        for table,expected in {"departments":4,"employees":24,"technicians":3,"equipment":36,"tickets":120,"ticket_resolutions":60,"issue_categories":5}.items():
            with self.subTest(table=table):
                self.assertEqual(self.scalar(f"SELECT COUNT(*) FROM {table}"),expected)
    def test_summary(self):
        self.assertEqual(self.db.execute("SELECT * FROM v_management_summary").fetchone(),(120,60,60,13.33,58,20,66.67))
    def test_categories_equal(self):
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM tickets GROUP BY category_id").fetchall(),[(24,)]*5)
    def test_integrity(self):
        self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(),[])
        self.assertEqual(self.scalar("""SELECT COUNT(*) FROM tickets t JOIN ticket_statuses s ON s.status_id=t.status_id LEFT JOIN ticket_resolutions r ON r.ticket_id=t.ticket_id WHERE s.is_terminal != CASE WHEN r.ticket_id IS NULL THEN 0 ELSE 1 END"""),0)
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM ticket_resolutions r JOIN tickets t ON t.ticket_id=r.ticket_id WHERE resolved_at<created_at"),0)
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM v_ticket_details WHERE elapsed_minutes<0"),0)
    def test_invalid_fk_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE tickets SET requester_id=999 WHERE ticket_id=1")
    def test_invalid_asset_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE equipment SET assigned_employee_id=NULL WHERE equipment_id=1")
    def test_unique_asset_tag(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE equipment SET asset_tag=(SELECT asset_tag FROM equipment WHERE equipment_id=2) WHERE equipment_id=1")
    def test_sla_threshold_boundary(self):
        self.db.execute("UPDATE ticket_resolutions SET resolved_at='2026-01-01 10:00:00' WHERE ticket_id=3")
        self.assertEqual(self.scalar("SELECT sla_state FROM v_ticket_details WHERE ticket_id=3"),"Met")
        self.db.execute("UPDATE ticket_resolutions SET resolved_at='2026-01-02 08:00:00' WHERE ticket_id=3")
        self.assertEqual(self.scalar("SELECT sla_state FROM v_ticket_details WHERE ticket_id=3"),"Met")
        self.db.execute("UPDATE ticket_resolutions SET resolved_at='2026-01-02 08:01:00' WHERE ticket_id=3")
        self.assertEqual(self.scalar("SELECT sla_state FROM v_ticket_details WHERE ticket_id=3"),"Breached")
    def test_all_reports(self):
        paths=sorted((ROOT/"sql/reports").glob("*.sql"))
        self.assertEqual(len(paths),22)
        for path in paths:
            with self.subTest(report=path.stem):
                self.assertEqual(path.read_text().split("\n",1)[1].strip(), REPORTS[path.stem])
                cursor=self.db.execute(path.read_text())
                self.assertTrue(cursor.description)
                self.assertTrue(cursor.fetchall())
    def test_report_specific_results(self):
        expected={"01_unresolved_tickets":60,"03_common_issues":5,"04_department_demand":4,"05_technician_workload":3,"06_overdue_open_tickets":58,"07_completed_sla_breaches":20,"08_asset_assignments":36,"11_unassigned_tickets":15,"17_oldest_open_tickets":10,"18_repeat_requesters":24,"19_equipment_incident_counts":36,"20_above_average_resolution":20}
        for name,count in expected.items():
            with self.subTest(report=name):
                self.assertEqual(len(self.db.execute(REPORTS[name]).fetchall()),count)
    def test_workload_matches_assigned(self):
        self.assertEqual(self.scalar("SELECT SUM(total_assigned) FROM v_technician_workload"),105)
        self.assertEqual(self.scalar("SELECT SUM(open_tickets) FROM v_technician_workload"),45)
if __name__=="__main__":
    unittest.main()
