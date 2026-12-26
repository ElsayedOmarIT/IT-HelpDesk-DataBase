-- 19 equipment incident counts
SELECT a.asset_tag, COUNT(t.ticket_id) AS ticket_count
FROM equipment a LEFT JOIN tickets t ON t.equipment_id=a.equipment_id
GROUP BY a.equipment_id,a.asset_tag ORDER BY ticket_count DESC,a.asset_tag;
