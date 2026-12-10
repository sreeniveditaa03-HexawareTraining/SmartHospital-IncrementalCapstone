# SmartHospital

Console-based hospital management project built with Python and Microsoft SQL Server.

## Project contents

- `smart_hospital/` — application code
- `sql/SmartHospitalCapstoneDB.sql` — database setup and sample data
- `sql/verification_queries.sql` — database verification queries
- `docs/ERD.png` — entity relationship diagram
- `tests/` — automated tests
- `config/db.properties` — local SQL Server connection settings

## Requirements

- Python 3
- Microsoft SQL Server
- Microsoft ODBC Driver 18 for SQL Server

## Database setup

1. Open `sql/SmartHospitalCapstoneDB.sql` in SQL Server Management Studio and execute it to create and populate `SmartHospitalCapstoneDB`.
2. To verify the tables, sample-data counts, indexes, foreign keys, and constraints, execute `sql/verification_queries.sql`.

> **Warning:** The setup script drops and recreates the project tables. Run it only when setting up or intentionally resetting `SmartHospitalCapstoneDB`. It deletes existing data in those tables.

## Connection settings

Set the SQL Server details in `config/db.properties`. For the local `SQLEXPRESS` instance using Windows authentication:

```ini
[database]
host = .\SQLEXPRESS
port =
database = SmartHospitalCapstoneDB
user =
password =
driver = ODBC Driver 18 for SQL Server
trust_server_certificate = yes
trusted_connection = yes
```

## Install and run

From the project folder, open a terminal and run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run the automated tests:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Run the console application:

```powershell
.\.venv\Scripts\python.exe -m smart_hospital.main.main_module
```