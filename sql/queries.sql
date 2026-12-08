
USE vehicle_comparison_db;

-- Query 1: BMW Vehicle Comparison (2024)
SELECT
    m.manufacturer_name,
    mo.model_name,
    v.model_year,
    v.drive_type,
    e.cylinders,
    e.displacement_liters,
    v.combined_mpg
FROM Vehicle v
JOIN Model mo
    ON v.model_id = mo.model_id
JOIN Manufacturer m
    ON mo.manufacturer_id = m.manufacturer_id
JOIN Engine e
    ON v.vehicle_id = e.vehicle_id
WHERE m.manufacturer_name = 'BMW'
  AND v.model_year = 2024
ORDER BY v.combined_mpg DESC
LIMIT 20;


-- Query 2: Fuel Type, Drivetrain, and Model Year
SELECT
    mo.model_name,
    v.model_year,
    v.fuel_type,
    v.drive_type,
    v.combined_mpg
FROM Vehicle v
JOIN Model mo
    ON v.model_id = mo.model_id
WHERE v.fuel_type = 'Regular'
  AND v.drive_type = 'Front-Wheel Drive'
  AND v.model_year BETWEEN 2020 AND 2024
ORDER BY v.combined_mpg DESC
LIMIT 20;


-- Query 3: Average Fuel Efficiency by Manufacturer
SELECT
    m.manufacturer_name,
    COUNT(*) AS total_vehicles,
    ROUND(AVG(v.combined_mpg), 2) AS avg_combined_mpg
FROM Vehicle v
JOIN Model mo
    ON v.model_id = mo.model_id
JOIN Manufacturer m
    ON mo.manufacturer_id = m.manufacturer_id
WHERE v.combined_mpg IS NOT NULL
GROUP BY m.manufacturer_id, m.manufacturer_name
HAVING COUNT(*) >= 50
ORDER BY avg_combined_mpg DESC
LIMIT 20;
