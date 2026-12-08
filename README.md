# MARQUE

### Vehicle Specification and Comparison Database System

**Author:** Tina Arezoomanians  
**University:** University of Southern California  
**Course:** DSCI 551 — Foundations of Data Management  
**Semester:** Fall 2026

## Overview

MARQUE is a vehicle research and comparison application built
with MySQL, Python, and Streamlit. I developed this project to
make it easier to explore vehicle specifications, compare fuel
economy, and search across manufacturers and model years.

The project focuses on relational database design, SQL query
processing, composite indexing, and performance optimization.

## Application Features

- **Vehicle Search:** Search by manufacturer and model year
  to explore vehicle and engine specifications.
- **Fuel Economy Filters:** Filter vehicles by fuel type,
  drivetrain, and model year range.
- **Manufacturer Comparison:** Compare manufacturers based
  on average combined fuel economy and view side-by-side
  comparisons.

## Dataset

The project uses publicly available fuel economy data from
the U.S. Department of Energy and the U.S. Environmental
Protection Agency.

Source: [FuelEconomy.gov](https://www.fueleconomy.gov/feg/download.shtml)

The included dataset is stored in `data/vehicles.csv`.

- Original records: 50,647
- Original attributes: 84
- Selected attributes: 13
- Dataset model years: 1984–2027

The ingestion script standardizes manufacturer and model
names, handles missing values, and transforms the original
CSV into five related database tables.

## Technologies

- MySQL 8.0
- Python 3.12
- Pandas
- MySQL Connector/Python
- Streamlit
- Altair
- HTML and CSS

## Database Design

Database name: `vehicle_comparison_db`

| Table | Records |
|---|---:|
| Manufacturer | 145 |
| Model | 5,762 |
| VehicleType | 34 |
| Vehicle | 50,647 |
| Engine | 48,917 |
| **Total** | **105,505** |

The database separates manufacturers, models, vehicle
classifications, vehicle configurations, and engine
specifications to reduce redundancy and maintain
referential integrity.

The Engine table uses vehicle_id as both its primary
key and foreign key, enforcing an optional one-to-one
relationship with Vehicle.

### Entity-Relationship Diagram

![MARQUE ER Diagram](diagrams/vehicle_er_diagram.png)

## Project Structure

```text
MARQUE/
├── app.py
├── load_data.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml.example
├── data/
│   └── vehicles.csv
├── diagrams/
│   └── vehicle_er_diagram.png
├── sql/
│   ├── create_tables.sql
│   ├── queries.sql
│   └── indexing_experiments.sql
├── demo/
│   ├── 01_database_overview.sql
│   ├── 02_schema_verification.sql
│   ├── 03_query_workload.sql
│   ├── 04_experiment1.sql
│   └── 05_experiment2.sql
├── results/
└── static/
```

## Installation and Setup

### 1. Install dependencies

From the project directory, run:

```bash
python3 -m pip install -r requirements.txt
```

### 2. Configure MySQL

Ensure MySQL Server is installed and running locally
on port 3306.

Using an administrative MySQL account, execute:

```sql
CREATE DATABASE IF NOT EXISTS vehicle_comparison_db;

CREATE USER IF NOT EXISTS 'vehicle_user'@'localhost'
IDENTIFIED BY 'YOUR_MYSQL_PASSWORD';

GRANT ALL PRIVILEGES ON vehicle_comparison_db.*
TO 'vehicle_user'@'localhost';
```

Replace YOUR_MYSQL_PASSWORD with your own password.
If the account already exists, use its existing password.

Execute `sql/create_tables.sql` using MySQL Workbench
to create the five relational tables in a new database.

### 3. Load the dataset

```bash
python3 load_data.py
```

Enter the MySQL password when prompted.

The script processes the CSV and populates all five
database tables. Run this against a newly created,
empty schema.

### 4. Create the composite indexes

Execute the following statements once in MySQL:

```sql
USE vehicle_comparison_db;

CREATE INDEX idx_vehicle_model_year
ON Vehicle(model_id, model_year);

CREATE INDEX idx_vehicle_fuel_drive_year
ON Vehicle(fuel_type, drive_type, model_year);
```

If the indexes already exist, skip their creation.

### 5. Configure Streamlit

```bash
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
```

Open `.streamlit/secrets.toml` and replace the placeholder
with your local MySQL password.

Private database credentials are excluded from the repository.

### 6. Launch MARQUE

```bash
python3 -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

## SQL Workload

The SQL queries demonstrate:

- Multi-table joins and optional engine relationships.
- Filtering using equality and range conditions.
- Sorting and limiting query results.
- Manufacturer-level aggregation using GROUP BY,
  COUNT, AVG, and HAVING.

Representative SQL queries are available in
`sql/queries.sql` and `demo/03_query_workload.sql`.

## Performance Experiments

I evaluated two composite indexes using MySQL's
EXPLAIN ANALYZE to compare execution plans and
query performance.

| Experiment | Without Index | With Index | Reduction |
|---|---:|---:|---:|
| Model and model year | 29.8 ms | 3.82 ms | 87.2% |
| Fuel type, drivetrain, and year | 34.8 ms | 2.89 ms | 91.7% |

Experiment 1 reports median execution times from five
executions per configuration. Experiment 2 reports
individual recorded execution times.

The indexes reduced unnecessary scanning of the Vehicle
table by allowing MySQL to retrieve matching records
through index-based access.

### Reproducing the Experiments

1. Complete the database setup and data loading.
2. Create both composite indexes.
3. Open `sql/indexing_experiments.sql`.
4. Execute the baseline and optimized queries separately.
5. Compare execution times, access methods, and rows processed.

The baseline queries exclude index access as specified
in the SQL script. The optimized queries allow MySQL
to select an execution plan using the available indexes.

Original execution plan screenshots and recorded
experimental results are available in `results/`.

Execution times may vary depending on hardware, caching,
database configuration, and optimizer decisions.

## Limitations

- The application is limited to the attributes available
  in the original dataset.
- Manufacturer averages represent vehicle configurations,
  not actual vehicle sales.
- Electric vehicle efficiency is measured in MPGe,
  while conventional fuel economy is measured in MPG.
- The fuel economy filter currently supports model years
  through 2026, although the included dataset contains
  2027 records.
- Additional indexes may improve read performance but
  introduce storage and maintenance costs.

## Acknowledgments

Vehicle data is provided by the U.S. Department of Energy
and the U.S. Environmental Protection Agency.

This project was developed individually as part of
DSCI 551 at the University of Southern California.
