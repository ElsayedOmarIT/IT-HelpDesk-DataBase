-- 01 unresolved tickets
SELECT ticket_id, subject, requester, department_name, priority_name, status_name, technician, elapsed_minutes
FROM v_open_tickets ORDER BY created_at, ticket_id;
