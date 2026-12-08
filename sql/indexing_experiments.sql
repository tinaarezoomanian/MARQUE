-- DSCI 551: Vehicle Specification and Comparison Database
-- Physical Database Design and Indexing Experiments

USE vehicle_comparison_db;

-- ============================================
-- INDEX DEFINITIONS
-- ============================================

-- These indexes have already been created.
-- Uncomment and execute only for a new database.

-- CREATE INDEX idx_vehicle_model_year
-- ON Vehicle(model_id, model_year);

-- CREATE INDEX idx_vehicle_fuel_drive_year
-- ON Vehicle(fuel_type, drive_type, model_year);

-- Display existing indexes
SHOW INDEX FROM Vehicle;


-- ============================================
-- EXPERIMENT 1: BMW Vehicle Comparison
-- ============================================

-- Baseline: Force a full scan of Vehicle by
-- excluding indexes from query optimization.

EXPLAIN ANALYZE
SELECT
    m.manufacturer_name,
    mo.model_name,
    v.model_year,
    v.drive_type,
    e.cylinders,
    e.displacement_liters,
    v.combined_mpg
FROM Vehicle v USE INDEX ()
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


-- Optimized query: Allow composite index access

EXPLAIN ANALYZE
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

-- Recorded median execution times:
-- Full table scan: 29.8 ms
-- Composite index: 3.82 ms
-- Speedup: approximately 7.8x
-- Execution time reduction: 87.2%


-- ============================================
-- EXPERIMENT 2: Fuel Economy Filtering
-- ============================================

-- Baseline: Exclude the composite index

EXPLAIN ANALYZE
SELECT
    mo.model_name,
    v.model_year,
    v.fuel_type,
    v.drive_type,
    v.combined_mpg
FROM Vehicle v
IGNORE INDEX (idx_vehicle_fuel_drive_year)
JOIN Model mo
    ON v.model_id = mo.model_id
WHERE v.fuel_type = 'Regular'
  AND v.drive_type = 'Front-Wheel Drive'
  AND v.model_year BETWEEN 2020 AND 2024
ORDER BY v.combined_mpg DESC
LIMIT 20;


-- Optimized query: Allow composite index access

EXPLAIN ANALYZE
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

-- Recorded example execution times:
-- Full table scan: 34.8 ms
-- Composite index: 2.89 ms
-- Speedup: approximately 12.0x

-- Execution times may vary depending on hardware,
-- caching, and database configuration.