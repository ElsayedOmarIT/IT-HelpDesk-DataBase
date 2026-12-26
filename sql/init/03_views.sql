-- Report timestamps use a fixed snapshot so tests stay repeatable.
CREATE VIEW v_ticket_details AS
SELECT t.ticket_id, t.subject, t.description, t.created_at,
       e.full_name AS requester, d.department_name,
       tech.full_name AS technician, t.technician_id, eq.asset_tag,
       c.category_name, p.priority_name, s.status_name, s.is_terminal,
       sla.resolution_target_minutes AS target_minutes, tr.resolved_at,
       tr.resolution_notes, rc.as_of_utc,
       TIMESTAMPDIFF(MINUTE, t.created_at, COALESCE(tr.resolved_at, rc.as_of_utc)) AS elapsed_minutes,
       CASE
         WHEN TIMESTAMPDIFF(MINUTE, t.created_at, COALESCE(tr.resolved_at, rc.as_of_utc)) > sla.resolution_target_minutes
           THEN 'Breached'
         WHEN tr.resolved_at IS NOT NULL THEN 'Met'
         ELSE 'Within SLA'
       END AS sla_state
FROM tickets t
JOIN employees e ON e.employee_id = t.requester_id
JOIN departments d ON d.department_id = e.department_id
LEFT JOIN technicians tx ON tx.technician_id = t.technician_id
LEFT JOIN employees tech ON tech.employee_id = tx.employee_id
LEFT JOIN equipment eq ON eq.equipment_id = t.equipment_id
JOIN issue_categories c ON c.category_id = t.category_id
JOIN priorities p ON p.priority_id = t.priority_id
JOIN service_level_agreements sla ON sla.priority_id = t.priority_id
JOIN ticket_statuses s ON s.status_id = t.status_id
LEFT JOIN ticket_resolutions tr ON tr.ticket_id = t.ticket_id
CROSS JOIN report_context rc
WHERE t.created_at <= rc.as_of_utc
  AND (tr.resolved_at IS NULL OR tr.resolved_at <= rc.as_of_utc);

CREATE VIEW v_open_tickets AS
SELECT * FROM v_ticket_details WHERE is_terminal = 0;

CREATE VIEW v_technician_workload AS
SELECT tx.technician_id, e.full_name AS technician,
       COUNT(v.ticket_id) AS total_assigned,
       COUNT(CASE WHEN v.is_terminal = 0 THEN 1 END) AS open_tickets,
       COUNT(CASE WHEN v.is_terminal = 1 THEN 1 END) AS completed_tickets,
       COUNT(CASE WHEN v.is_terminal = 0 AND v.sla_state = 'Breached' THEN 1 END) AS overdue_tickets
FROM technicians tx JOIN employees e ON e.employee_id=tx.employee_id
LEFT JOIN v_ticket_details v ON v.technician_id=tx.technician_id
GROUP BY tx.technician_id, e.full_name;

CREATE VIEW v_management_summary AS
SELECT COUNT(*) AS total_tickets,
       COUNT(CASE WHEN is_terminal=0 THEN 1 END) AS unresolved,
       COUNT(CASE WHEN is_terminal=1 THEN 1 END) AS completed,
       ROUND(AVG(CASE WHEN is_terminal=1 THEN elapsed_minutes END)/60.0, 2) AS average_resolution_hours,
       COUNT(CASE WHEN is_terminal=0 AND sla_state='Breached' THEN 1 END) AS overdue,
       COUNT(CASE WHEN is_terminal=1 AND sla_state='Breached' THEN 1 END) AS completed_sla_breaches,
       ROUND(100.0 * COUNT(CASE WHEN is_terminal=1 AND sla_state='Met' THEN 1 END) /
          NULLIF(COUNT(CASE WHEN is_terminal=1 THEN 1 END),0), 2) AS completed_sla_met_pct
FROM v_ticket_details;
