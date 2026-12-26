-- 07 completed sla breaches
SELECT ticket_id, department_name, priority_name, elapsed_minutes, target_minutes
FROM v_ticket_details WHERE is_terminal=1 AND sla_state='Breached' ORDER BY elapsed_minutes DESC, ticket_id;
