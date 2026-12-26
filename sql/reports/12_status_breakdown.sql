-- 12 status breakdown
SELECT status_name, COUNT(*) AS ticket_count
FROM v_ticket_details GROUP BY status_name ORDER BY status_name;
