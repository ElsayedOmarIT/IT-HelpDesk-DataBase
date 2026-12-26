-- 03 common issues
SELECT category_name, COUNT(*) AS ticket_count
FROM v_ticket_details GROUP BY category_name ORDER BY ticket_count DESC, category_name;
