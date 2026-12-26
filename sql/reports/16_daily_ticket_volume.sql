-- 16 daily ticket volume
SELECT DATE(created_at) AS ticket_date, COUNT(*) AS ticket_count
FROM v_ticket_details GROUP BY DATE(created_at) ORDER BY ticket_date;
