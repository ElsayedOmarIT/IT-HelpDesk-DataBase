-- 21 asset inventory
SELECT asset_type, asset_status, COUNT(*) AS asset_count
FROM equipment GROUP BY asset_type,asset_status ORDER BY asset_type,asset_status;
