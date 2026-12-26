-- 20 above average resolution
SELECT ticket_id, category_name, elapsed_minutes FROM v_ticket_details
WHERE is_terminal=1 AND elapsed_minutes>(SELECT AVG(elapsed_minutes) FROM v_ticket_details WHERE is_terminal=1)
ORDER BY elapsed_minutes DESC,ticket_id;
