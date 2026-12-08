USE vehicle_comparison_db;

-- 1. Without the composite index
EXPLAIN ANALYZE
SELECT
    mo.model_name,
    v.model_year,
    v.fuel_type,
    v.drive_type,
    v.combined_mpg
FROM Vehicle v
IGNORE INDEX (idx_vehicle_fuel_drive_year)
JOIN Model mo ON v.model_id = mo.model_id
WHERE v.fuel_type = 'Regular'
AND v.drive_type = 'Front-Wheel Drive'
AND v.model_year BETWEEN 2020 AND 2024
ORDER BY v.combined_mpg DESC
LIMIT 20;


-- 2. With the composite index available
EXPLAIN ANALYZE
SELECT
    mo.model_name,
    v.model_year,
    v.fuel_type,
    v.drive_type,
    v.combined_mpg
FROM Vehicle v
JOIN Model mo ON v.model_id = mo.model_id
WHERE v.fuel_type = 'Regular'
AND v.drive_type = 'Front-Wheel Drive'
AND v.model_year BETWEEN 2020 AND 2024
ORDER BY v.combined_mpg DESC
LIMIT 20;