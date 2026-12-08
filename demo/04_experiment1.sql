USE vehicle_comparison_db;

-- 1. Display existing indexes
SHOW INDEX FROM Vehicle;


-- 2. Without the composite index
EXPLAIN ANALYZE
SELECT
    mo.model_name,
    v.model_year,
    v.combined_mpg,
    e.cylinders,
    e.displacement_liters
FROM Vehicle v
IGNORE INDEX (idx_vehicle_model_year)
JOIN Model mo ON v.model_id = mo.model_id
JOIN Engine e ON v.vehicle_id = e.vehicle_id
WHERE mo.manufacturer_id = 16
AND v.model_year = 2024
ORDER BY v.combined_mpg DESC
LIMIT 20;


-- 3. With the composite index available
EXPLAIN ANALYZE
SELECT
    mo.model_name,
    v.model_year,
    v.combined_mpg,
    e.cylinders,
    e.displacement_liters
FROM Vehicle v
JOIN Model mo ON v.model_id = mo.model_id
JOIN Engine e ON v.vehicle_id = e.vehicle_id
WHERE mo.manufacturer_id = 16
AND v.model_year = 2024
ORDER BY v.combined_mpg DESC
LIMIT 20;