USE vehicle_comparison_db;

-- Query 1: BMW vehicle specifications for 2024
SELECT 
    ma.manufacturer_name,
    mo.model_name,
    v.model_year,
    v.fuel_type,
    v.drive_type,
    v.combined_mpg,
    e.cylinders,
    e.displacement_liters
FROM Vehicle v
JOIN Model mo ON v.model_id = mo.model_id
JOIN Manufacturer ma 
    ON mo.manufacturer_id = ma.manufacturer_id
LEFT JOIN Engine e ON v.vehicle_id = e.vehicle_id
WHERE ma.manufacturer_name = 'BMW'
AND v.model_year = 2024;


-- Query 2: Top 20 fuel-efficient vehicles
SELECT *
FROM Vehicle
WHERE fuel_type = 'Regular'
AND drive_type = 'Front-Wheel Drive'
AND model_year BETWEEN 2020 AND 2024
ORDER BY combined_mpg DESC
LIMIT 20;


-- Query 3: Average MPG by manufacturer
SELECT 
    ma.manufacturer_name,
    COUNT(*) AS vehicle_count,
    ROUND(AVG(v.combined_mpg), 2) AS avg_mpg
FROM Vehicle v
JOIN Model mo ON v.model_id = mo.model_id
JOIN Manufacturer ma 
    ON mo.manufacturer_id = ma.manufacturer_id
GROUP BY ma.manufacturer_name
ORDER BY avg_mpg DESC;