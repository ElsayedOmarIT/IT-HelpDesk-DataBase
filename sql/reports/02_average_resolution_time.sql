-- 02 average resolution time
SELECT COUNT(*) AS completed_tickets, ROUND(AVG(elapsed_minutes)/60.0,2) AS average_resolution_hours
FROM v_ticket_details WHERE is_terminal=1;
