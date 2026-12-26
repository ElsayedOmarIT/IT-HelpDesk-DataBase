-- 18 repeat requesters
SELECT e.employee_id, e.full_name, COUNT(t.ticket_id) AS ticket_count
FROM employees e JOIN tickets t ON t.requester_id=e.employee_id
GROUP BY e.employee_id,e.full_name HAVING COUNT(t.ticket_id)>=3
ORDER BY ticket_count DESC,e.employee_id;
