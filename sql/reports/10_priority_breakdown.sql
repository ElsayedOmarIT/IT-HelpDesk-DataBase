-- 10 priority breakdown
SELECT priority_name, COUNT(*) AS total_tickets,
 COUNT(CASE WHEN is_terminal=0 THEN 1 END) AS unresolved
FROM v_ticket_details GROUP BY priority_name ORDER BY total_tickets DESC, priority_name;
