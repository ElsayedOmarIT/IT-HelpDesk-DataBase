-- 06 overdue open tickets
SELECT ticket_id, subject, priority_name, technician, elapsed_minutes, target_minutes,
 elapsed_minutes-target_minutes AS minutes_overdue
FROM v_open_tickets WHERE sla_state='Breached' ORDER BY minutes_overdue DESC, ticket_id;
