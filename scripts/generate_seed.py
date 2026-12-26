#!/usr/bin/env python3
"""Generate reproducible sample SQL records; no external dependencies."""
from datetime import datetime, timedelta
from pathlib import Path
BASE = Path(__file__).resolve().parents[1]
AS_OF = datetime(2026, 1, 23, 12)
CATEGORIES = [
    ("Account access", "Password reset requested", "Requester could not sign in to a corporate application.", "Verified requester identity and reset the account."),
    ("Networking", "Intermittent network connection", "Requester reported intermittent office connectivity.", "Checked cable and renewed the DHCP lease."),
    ("Hardware", "Laptop performance issue", "Assigned laptop was unusually slow.", "Checked disk space and removed temporary files."),
    ("Software", "Application launch failure", "A standard office application failed to start.", "Repaired the application and confirmed launch."),
    ("Printing", "Printer queue stuck", "A print job was waiting in the office queue.", "Cleared queue and ran a test print."),
]
SCENARIOS = [
    [
        ("MFA enrollment issue", "User was unable to complete multifactor enrollment after replacing a phone.", "Verified identity, reset enrollment and confirmed sign-in."),
        ("Account temporarily locked", "Repeated sign-in failures triggered an account lockout.", "Verified requester identity, unlocked the account and confirmed access."),
        ("Shared mailbox access", "User could not open the department shared mailbox.", "Verified approved access and refreshed mailbox permissions."),
    ],
    [
        ("VPN connection timeout", "Remote access client displayed a connection timeout.", "Checked client settings, verified connectivity and retested the VPN session."),
        ("Unable to obtain IP address", "Workstation reported limited network connectivity.", "Checked physical connectivity and recovered the DHCP lease."),
        ("Wireless connection drops", "Laptop disconnected intermittently from office wireless.", "Reviewed adapter settings and reconnected the workstation."),
    ],
    [
        ("External display not detected", "Docked workstation did not detect the second monitor.", "Reseated display connections, checked docking station and confirmed display output."),
        ("Laptop battery not charging", "Battery level did not increase while connected to AC power.", "Inspected charger and docking connection; confirmed normal charging."),
        ("Keyboard input intermittent", "Several keys were intermittently unresponsive.", "Inspected input device and replaced it with a working unit."),
    ],
    [
        ("Spreadsheet add-in error", "Office spreadsheet application displayed an add-in error.", "Isolated the add-in, updated its settings and confirmed the application opened."),
        ("Email client sync failure", "New messages were not appearing in the desktop client.", "Checked connection settings and rebuilt the local mail profile."),
        ("Software update pending", "A managed application displayed an update-required notice.", "Applied the approved update and verified the installed version."),
    ],
    [
        ("Printer unavailable", "Workstation displayed the shared printer as offline.", "Verified printer connectivity and restored the print queue."),
        ("Incorrect print driver", "Printed documents were missing expected page layout settings.", "Installed the approved driver and verified a test print."),
        ("Scan destination unavailable", "Scanner could not reach the designated department folder.", "Verified folder access and tested the configured scan destination."),
    ],
]
def quote(value):
    if value is None:
        return "NULL"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, datetime):
        value = value.strftime("%Y-%m-%d %H:%M:%S")
    return "'" + str(value).replace("'", "''") + "'"

def build_seed():
    lines = ["-- Initial seed records.", "START TRANSACTION;"]
    def insert(table, columns, rows):
        values = ",\n".join("(" + ", ".join(map(quote, row)) + ")" for row in rows)
        lines.append(f"INSERT INTO {table} ({', '.join(columns)}) VALUES\n{values};")
    departments = ["HR", "Finance", "IT", "Operations"]
    insert("departments", ["department_id","department_name"], enumerate(departments, 1))
    names = ["Avery Brooks", "Jordan Ellis", "Morgan Patel", "Casey Nguyen", "Taylor Reed", "Riley Chen",
             "Cameron Ortiz", "Jamie Rivera", "Drew Bennett", "Quinn Park", "Skyler Hayes", "Alex Morgan",
             "Samira Khan", "Elliot James", "Rowan Kim", "Sydney Cole", "Parker Lewis", "Reese Martin",
             "Blair Wilson", "Jules Robinson", "Dakota Lee", "Finley Adams", "Emerson Scott", "Harper Diaz"]
    insert("employees", ["employee_id","department_id","full_name","email","job_title"],
           [(i, (i-1)//6+1, names[i-1], names[i-1].lower().replace(" ", ".")+"@example.test",
             "IT Support Specialist" if 13<=i<=15 else f"{departments[(i-1)//6]} Associate") for i in range(1,25)])
    insert("technicians", ["technician_id","employee_id","support_tier"], [(1,13,1),(2,14,2),(3,15,3)])
    insert("issue_categories", ["category_id","category_name"], [(i+1,c[0]) for i,c in enumerate(CATEGORIES)])
    insert("priorities", ["priority_id","priority_name"], [(1,"High"),(2,"Medium"),(3,"Low")])
    insert("service_level_agreements", ["priority_id","resolution_target_minutes"], [(1,240),(2,720),(3,1440)])
    insert("ticket_statuses", ["status_id","status_name","is_terminal"], [(1,"Open",0),(2,"In Progress",0),(3,"Resolved",1),(4,"Closed",1)])
    laptop_models = ("Dell Latitude 5440", "Lenovo ThinkPad T14 Gen 4", "HP EliteBook 840 G10")
    monitor_models = ("Dell P2422H", "HP E24 G5", "Lenovo ThinkVision T24i-30")
    equipment = [(i,f"NB-LT-{i:03d}","Laptop",laptop_models[(i-1)%3],i,"Assigned") for i in range(1,25)]
    equipment += [(i,f"NB-MN-{i:03d}","Monitor",monitor_models[(i-25)%3],i-24 if i<=32 else None,
                   "Assigned" if i<=32 else ("Spare" if i<=34 else "Repair")) for i in range(25,37)]
    insert("equipment", ["equipment_id","asset_tag","asset_type","model","assigned_employee_id","asset_status"], equipment)
    tickets, resolutions = [], []
    for i in range(120):
        requester = i%24+1
        status = i%4+1
        priority = i%3+1
        category = i%5+1
        _, subject, description, notes = CATEGORIES[category-1]
        variant = (i//5)%4
        if variant:
            subject, description, notes = SCENARIOS[category-1][variant-1]
        created = datetime(2026,1,1)+timedelta(hours=4*i)
        if i in (116,117):
            created = AS_OF-timedelta(hours=1)
        technician = None if status==1 and i%8==0 else i%3+1
        tickets.append((i+1,requester,technician,requester,category,priority,status,subject,description,created))
        if status in (3,4):
            resolutions.append((i+1,created+timedelta(hours=(2,8,30)[priority-1]),notes))
    insert("tickets", ["ticket_id","requester_id","technician_id","equipment_id","category_id","priority_id","status_id","subject","description","created_at"], tickets)
    insert("ticket_resolutions", ["ticket_id","resolved_at","resolution_notes"], resolutions)
    insert("report_context", ["context_id","as_of_utc"], [(1,AS_OF)])
    return "\n\n".join(lines+["COMMIT;",""])

if __name__ == "__main__":
    (BASE/"sql/init/02_seed.sql").write_text(build_seed(), encoding="utf-8")
