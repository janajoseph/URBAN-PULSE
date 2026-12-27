# BEGINNER NYC 311 PROJECT - LOAD CSV INTO MYSQL
# Install once in Command Prompt:
# pip install pandas mysql-connector-python

import pandas as pd
import mysql.connector

# 1. Read the CSV file
csv_file = r"nyc311_raw_sample.csv"
data = pd.read_csv(csv_file)

# 2. Change date columns into proper date values
data["created_date"] = pd.to_datetime(data["created_date"], errors="coerce")
data["closed_date"] = pd.to_datetime(data["closed_date"], errors="coerce")

# 3. Replace missing values in text columns with None for MySQL
text_columns = ["agency", "complaint_type", "descriptor", "borough", "status"]
for column in text_columns:
    data[column] = data[column].where(data[column].notna(), None)

# 4. Connect to MySQL
# Change the password to your own MySQL password.
connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="janajoseph"
)

cursor = connection.cursor()

# 5. Create database and table
cursor.execute("CREATE DATABASE IF NOT EXISTS urban_pulse_db")
cursor.execute("USE urban_pulse_db")

cursor.execute("""
CREATE TABLE IF NOT EXISTS service_requests (
    unique_key BIGINT PRIMARY KEY,
    created_date DATETIME,
    agency VARCHAR(50),
    complaint_type VARCHAR(150),
    descriptor VARCHAR(255),
    borough VARCHAR(50),
    status VARCHAR(50),
    latitude DECIMAL(10,7),
    longitude DECIMAL(10,7),
    closed_date DATETIME,
    is_closed TINYINT,
    has_coordinates TINYINT
)
""")

# 6. Prepare the INSERT query
insert_query = """
INSERT INTO service_requests
(unique_key, created_date, agency, complaint_type, descriptor,
 borough, status, latitude, longitude, closed_date,
 is_closed, has_coordinates)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
ON DUPLICATE KEY UPDATE
created_date = VALUES(created_date),
agency = VALUES(agency),
complaint_type = VALUES(complaint_type),
descriptor = VALUES(descriptor),
borough = VALUES(borough),
status = VALUES(status),
latitude = VALUES(latitude),
longitude = VALUES(longitude),
closed_date = VALUES(closed_date),
is_closed = VALUES(is_closed),
has_coordinates = VALUES(has_coordinates)
"""

# 7. Load records in small batches
batch_size = 1000
total_rows = len(data)

for start in range(0, total_rows, batch_size):
    batch = data.iloc[start:start + batch_size]
    rows = []

    for _, row in batch.iterrows():
        created = row["created_date"]
        closed = row["closed_date"]

        if pd.isna(created):
            created = None
        else:
            created = created.to_pydatetime()

        if pd.isna(closed):
            closed = None
        else:
            closed = closed.to_pydatetime()

        latitude = None if pd.isna(row["latitude"]) else float(row["latitude"])
        longitude = None if pd.isna(row["longitude"]) else float(row["longitude"])

        rows.append((
            int(row["unique_key"]),
            created,
            row["agency"],
            row["complaint_type"],
            row["descriptor"],
            row["borough"],
            row["status"],
            latitude,
            longitude,
            closed,
            int(bool(row["is_closed"])),
            int(bool(row["has_coordinates"]))
        ))

    cursor.executemany(insert_query, rows)
    connection.commit()
    print("Loaded", min(start + batch_size, total_rows), "of", total_rows)

# 8. Check how many records are in MySQL
cursor.execute("SELECT COUNT(*) FROM service_requests")
result = cursor.fetchone()
print("Total records in MySQL:", result[0])

cursor.close()
connection.close()
print("Data loading completed.")
