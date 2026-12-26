-- 15 sla compliance by priority
SELECT priority_name, COUNT(*) AS completed_tickets,
 ROUND(100.0*COUNT(CASE WHEN sla_state='Met' THEN 1 END)/COUNT(*),2) AS met_pct
FROM v_ticket_details WHERE is_terminal=1 GROUP BY priority_name ORDER BY priority_name;
