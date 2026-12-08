
USE vehicle_comparison_db;

-- 1. Manufacturer
CREATE TABLE Manufacturer (
    manufacturer_id INT AUTO_INCREMENT PRIMARY KEY,
    manufacturer_name VARCHAR(150) NOT NULL UNIQUE
);

-- 2. Model
CREATE TABLE Model (
    model_id INT AUTO_INCREMENT PRIMARY KEY,
    manufacturer_id INT NOT NULL,
    model_name VARCHAR(200) NOT NULL,
    FOREIGN KEY (manufacturer_id)
        REFERENCES Manufacturer(manufacturer_id),
    UNIQUE (manufacturer_id, model_name)
);

-- 3. VehicleType
CREATE TABLE VehicleType (
    vehicle_type_id INT AUTO_INCREMENT PRIMARY KEY,
    vehicle_type_name VARCHAR(150) NOT NULL UNIQUE
);

-- 4. Vehicle
CREATE TABLE Vehicle (
    vehicle_id INT PRIMARY KEY,
    model_id INT NOT NULL,
    vehicle_type_id INT NOT NULL,
    model_year INT NOT NULL,
    drive_type VARCHAR(150),
    fuel_type VARCHAR(150),
    transmission VARCHAR(150),
    city_mpg INT,
    highway_mpg INT,
    combined_mpg INT,
    FOREIGN KEY (model_id)
        REFERENCES Model(model_id),
    FOREIGN KEY (vehicle_type_id)
        REFERENCES VehicleType(vehicle_type_id)
);

-- 5. Engine
CREATE TABLE Engine (
    vehicle_id INT PRIMARY KEY,
    cylinders INT,
    displacement_liters DECIMAL(4,1),
    FOREIGN KEY (vehicle_id)
        REFERENCES Vehicle(vehicle_id)
);

-- Verify the tables
SHOW TABLES;
