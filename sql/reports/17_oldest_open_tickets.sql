-- 17 oldest open tickets
SELECT ticket_id, subject, elapsed_minutes, status_name FROM v_open_tickets
ORDER BY elapsed_minutes DESC, ticket_id LIMIT 10;
