-- 11 unassigned tickets
SELECT ticket_id, subject, created_at, priority_name
FROM v_open_tickets WHERE technician_id IS NULL ORDER BY created_at, ticket_id;
