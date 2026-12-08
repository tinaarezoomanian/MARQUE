USE vehicle_comparison_db;

-- 1. Database record counts
SELECT 'Manufacturer' AS table_name, COUNT(*) AS total
FROM Manufacturer
UNION ALL
SELECT 'Model', COUNT(*) FROM Model
UNION ALL
SELECT 'VehicleType', COUNT(*) FROM VehicleType
UNION ALL
SELECT 'Vehicle', COUNT(*) FROM Vehicle
UNION ALL
SELECT 'Engine', COUNT(*) FROM Engine;

-- 2. Representative vehicle data
SELECT * FROM Vehicle LIMIT 10;