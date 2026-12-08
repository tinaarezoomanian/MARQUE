
import pandas as pd
import mysql.connector
from getpass import getpass
from pathlib import Path

# Read the EPA dataset
csv_path = Path(__file__).parent / "data" / "vehicles.csv"
df = pd.read_csv(csv_path, low_memory=False)

# Keep only the columns needed for our database
columns = [
    "id", "make", "model", "year", "VClass",
    "drive", "fuelType", "trany", "city08",
    "highway08", "comb08", "cylinders", "displ"
]
df = df[columns].copy()

# Standardize manufacturer names so Python and MySQL match
df["make"] = df["make"].str.strip().str.upper()
df["model"] = df["model"].str.strip().str.casefold()

# Replace missing pandas values with Python None
def clean(value):
    if pd.isna(value):
        return None
    if hasattr(value, "item"):
        return value.item()
    return value

print(f"Loaded {len(df):,} records from CSV")

# Connect to MySQL
password = getpass("Enter your MySQL password: ")

conn = mysql.connector.connect(
    host="localhost",
    port=3306,
    user="vehicle_user",
    password=password,
    database="vehicle_comparison_db"
)
cursor = conn.cursor()

try:
    # Insert manufacturers
    makes = sorted(df["make"].dropna().unique())

    cursor.executemany(
        "INSERT IGNORE INTO Manufacturer (manufacturer_name) VALUES (%s)",
        [(make,) for make in makes]
    )
    conn.commit()

    cursor.execute(
        "SELECT manufacturer_id, manufacturer_name FROM Manufacturer"
    )
    make_ids = {name: mid for mid, name in cursor.fetchall()}

    # Insert models
    model_pairs = df[["make", "model"]].drop_duplicates()

    cursor.executemany(
        """INSERT IGNORE INTO Model
           (manufacturer_id, model_name)
           VALUES (%s, %s)""",
        [
            (make_ids[make], model)
            for make, model in model_pairs.itertuples(
                index=False, name=None
            )
        ]
    )
    conn.commit()

    cursor.execute(
        "SELECT model_id, manufacturer_id, model_name FROM Model"
    )
    model_ids = {
        (manufacturer_id, model_name): model_id
        for model_id, manufacturer_id, model_name
        in cursor.fetchall()
    }

    # Insert vehicle types
    types = sorted(df["VClass"].dropna().unique())

    cursor.executemany(
        """INSERT IGNORE INTO VehicleType
           (vehicle_type_name) VALUES (%s)""",
        [(vehicle_type,) for vehicle_type in types]
    )
    conn.commit()

    cursor.execute(
        "SELECT vehicle_type_id, vehicle_type_name FROM VehicleType"
    )
    type_ids = {name: tid for tid, name in cursor.fetchall()}

    # Insert vehicle records
    vehicle_rows = []

    for row in df.itertuples(index=False):
        manufacturer_id = make_ids[row.make]
        model_id = model_ids[(manufacturer_id, row.model)]
        type_id = type_ids[row.VClass]

        vehicle_rows.append((
            int(row.id),
            model_id,
            type_id,
            int(row.year),
            clean(row.drive),
            clean(row.fuelType),
            clean(row.trany),
            clean(row.city08),
            clean(row.highway08),
            clean(row.comb08)
        ))

    cursor.executemany(
        """INSERT IGNORE INTO Vehicle
           (vehicle_id, model_id, vehicle_type_id,
            model_year, drive_type, fuel_type,
            transmission, city_mpg, highway_mpg,
            combined_mpg)
           VALUES (%s, %s, %s, %s, %s,
                   %s, %s, %s, %s, %s)""",
        vehicle_rows
    )
    conn.commit()

    # Insert engine specifications
    engine_rows = []

    for row in df.itertuples(index=False):
        cylinders = clean(row.cylinders)
        displacement = clean(row.displ)

        if cylinders is not None or displacement is not None:
            engine_rows.append((
                int(row.id),
                int(cylinders) if cylinders is not None else None,
                float(displacement) if displacement is not None else None
            ))

    cursor.executemany(
        """INSERT IGNORE INTO Engine
           (vehicle_id, cylinders, displacement_liters)
           VALUES (%s, %s, %s)""",
        engine_rows
    )
    conn.commit()

    # Verify loaded records
    for table in [
        "Manufacturer", "Model", "VehicleType",
        "Vehicle", "Engine"
    ]:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"{table}: {count:,} rows")

    print("Data loading complete!")

finally:
    cursor.close()
    conn.close()
