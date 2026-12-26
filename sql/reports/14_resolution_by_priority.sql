-- 14 resolution by priority
SELECT priority_name, COUNT(*) AS completed_tickets, ROUND(AVG(elapsed_minutes)/60.0,2) AS avg_hours
FROM v_ticket_details WHERE is_terminal=1 GROUP BY priority_name ORDER BY avg_hours DESC, priority_name;
