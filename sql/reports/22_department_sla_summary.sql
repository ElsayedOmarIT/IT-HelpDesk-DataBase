-- 22 department sla summary
SELECT department_name,
 COUNT(CASE WHEN is_terminal=0 THEN 1 END) AS open_count,
 COUNT(CASE WHEN is_terminal=0 AND sla_state='Breached' THEN 1 END) AS overdue_count,
 COUNT(CASE WHEN is_terminal=1 AND sla_state='Met' THEN 1 END) AS completed_met,
 COUNT(CASE WHEN is_terminal=1 AND sla_state='Breached' THEN 1 END) AS completed_breached
FROM v_ticket_details GROUP BY department_name ORDER BY department_name;
