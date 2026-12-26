#!/usr/bin/env python3
"""Materialize the report catalog as individual, editable SQL files."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
REPORTS = {
"01_unresolved_tickets": """SELECT ticket_id, subject, requester, department_name, priority_name, status_name, technician, elapsed_minutes
FROM v_open_tickets ORDER BY created_at, ticket_id;""",
"02_average_resolution_time": """SELECT COUNT(*) AS completed_tickets, ROUND(AVG(elapsed_minutes)/60.0,2) AS average_resolution_hours
FROM v_ticket_details WHERE is_terminal=1;""",
"03_common_issues": """SELECT category_name, COUNT(*) AS ticket_count
FROM v_ticket_details GROUP BY category_name ORDER BY ticket_count DESC, category_name;""",
"04_department_demand": """SELECT department_name, COUNT(*) AS ticket_count
FROM v_ticket_details GROUP BY department_name ORDER BY ticket_count DESC, department_name;""",
"05_technician_workload": """SELECT * FROM v_technician_workload ORDER BY open_tickets DESC, technician_id;""",
"06_overdue_open_tickets": """SELECT ticket_id, subject, priority_name, technician, elapsed_minutes, target_minutes,
 elapsed_minutes-target_minutes AS minutes_overdue
FROM v_open_tickets WHERE sla_state='Breached' ORDER BY minutes_overdue DESC, ticket_id;""",
"07_completed_sla_breaches": """SELECT ticket_id, department_name, priority_name, elapsed_minutes, target_minutes
FROM v_ticket_details WHERE is_terminal=1 AND sla_state='Breached' ORDER BY elapsed_minutes DESC, ticket_id;""",
"08_asset_assignments": """SELECT a.asset_tag, a.asset_type, a.model, a.asset_status, e.full_name, d.department_name
FROM equipment a LEFT JOIN employees e ON e.employee_id=a.assigned_employee_id
LEFT JOIN departments d ON d.department_id=e.department_id ORDER BY a.equipment_id;""",
"09_management_summary": """SELECT * FROM v_management_summary;""",
"10_priority_breakdown": """SELECT priority_name, COUNT(*) AS total_tickets,
 COUNT(CASE WHEN is_terminal=0 THEN 1 END) AS unresolved
FROM v_ticket_details GROUP BY priority_name ORDER BY total_tickets DESC, priority_name;""",
"11_unassigned_tickets": """SELECT ticket_id, subject, created_at, priority_name
FROM v_open_tickets WHERE technician_id IS NULL ORDER BY created_at, ticket_id;""",
"12_status_breakdown": """SELECT status_name, COUNT(*) AS ticket_count
FROM v_ticket_details GROUP BY status_name ORDER BY status_name;""",
"13_resolution_by_category": """SELECT category_name, COUNT(*) AS completed_tickets, ROUND(AVG(elapsed_minutes)/60.0,2) AS avg_hours
FROM v_ticket_details WHERE is_terminal=1 GROUP BY category_name ORDER BY avg_hours DESC, category_name;""",
"14_resolution_by_priority": """SELECT priority_name, COUNT(*) AS completed_tickets, ROUND(AVG(elapsed_minutes)/60.0,2) AS avg_hours
FROM v_ticket_details WHERE is_terminal=1 GROUP BY priority_name ORDER BY avg_hours DESC, priority_name;""",
"15_sla_compliance_by_priority": """SELECT priority_name, COUNT(*) AS completed_tickets,
 ROUND(100.0*COUNT(CASE WHEN sla_state='Met' THEN 1 END)/COUNT(*),2) AS met_pct
FROM v_ticket_details WHERE is_terminal=1 GROUP BY priority_name ORDER BY priority_name;""",
"16_daily_ticket_volume": """SELECT DATE(created_at) AS ticket_date, COUNT(*) AS ticket_count
FROM v_ticket_details GROUP BY DATE(created_at) ORDER BY ticket_date;""",
"17_oldest_open_tickets": """SELECT ticket_id, subject, elapsed_minutes, status_name FROM v_open_tickets
ORDER BY elapsed_minutes DESC, ticket_id LIMIT 10;""",
"18_repeat_requesters": """SELECT e.employee_id, e.full_name, COUNT(t.ticket_id) AS ticket_count
FROM employees e JOIN tickets t ON t.requester_id=e.employee_id
GROUP BY e.employee_id,e.full_name HAVING COUNT(t.ticket_id)>=3
ORDER BY ticket_count DESC,e.employee_id;""",
"19_equipment_incident_counts": """SELECT a.asset_tag, COUNT(t.ticket_id) AS ticket_count
FROM equipment a LEFT JOIN tickets t ON t.equipment_id=a.equipment_id
GROUP BY a.equipment_id,a.asset_tag ORDER BY ticket_count DESC,a.asset_tag;""",
"20_above_average_resolution": """SELECT ticket_id, category_name, elapsed_minutes FROM v_ticket_details
WHERE is_terminal=1 AND elapsed_minutes>(SELECT AVG(elapsed_minutes) FROM v_ticket_details WHERE is_terminal=1)
ORDER BY elapsed_minutes DESC,ticket_id;""",
"21_asset_inventory": """SELECT asset_type, asset_status, COUNT(*) AS asset_count
FROM equipment GROUP BY asset_type,asset_status ORDER BY asset_type,asset_status;""",
"22_department_sla_summary": """SELECT department_name,
 COUNT(CASE WHEN is_terminal=0 THEN 1 END) AS open_count,
 COUNT(CASE WHEN is_terminal=0 AND sla_state='Breached' THEN 1 END) AS overdue_count,
 COUNT(CASE WHEN is_terminal=1 AND sla_state='Met' THEN 1 END) AS completed_met,
 COUNT(CASE WHEN is_terminal=1 AND sla_state='Breached' THEN 1 END) AS completed_breached
FROM v_ticket_details GROUP BY department_name ORDER BY department_name;""",
}
if __name__ == "__main__":
    for name, sql in REPORTS.items():
        (ROOT/"sql/reports"/(name+".sql")).write_text("-- "+name.replace("_"," ")+"\n"+sql+"\n",encoding="utf-8")
