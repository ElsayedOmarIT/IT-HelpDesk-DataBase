-- 04 department demand
SELECT department_name, COUNT(*) AS ticket_count
FROM v_ticket_details GROUP BY department_name ORDER BY ticket_count DESC, department_name;
