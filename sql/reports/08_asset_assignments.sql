-- 08 asset assignments
SELECT a.asset_tag, a.asset_type, a.model, a.asset_status, e.full_name, d.department_name
FROM equipment a LEFT JOIN employees e ON e.employee_id=a.assigned_employee_id
LEFT JOIN departments d ON d.department_id=e.department_id ORDER BY a.equipment_id;
