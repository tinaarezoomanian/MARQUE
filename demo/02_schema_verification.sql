USE vehicle_comparison_db;

-- 1. Display all five tables
SHOW TABLES;

-- 2. Verify the Vehicle-Engine relationship
SHOW CREATE TABLE Engine;

-- 3. Display representative engine records
SELECT * FROM Engine LIMIT 10;