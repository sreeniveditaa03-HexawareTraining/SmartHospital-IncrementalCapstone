USE SmartHospitalCapstoneDB;
GO

-- Confirm the expected sample-data counts.
SELECT N'Clinic' AS TableName, COUNT(*) AS RecordCount FROM dbo.Clinic
UNION ALL
SELECT N'Doctor', COUNT(*) FROM dbo.Doctor
UNION ALL
SELECT N'Patient', COUNT(*) FROM dbo.Patient
UNION ALL
SELECT N'Appointment', COUNT(*) FROM dbo.Appointment
UNION ALL
SELECT N'Prescription', COUNT(*) FROM dbo.Prescription
UNION ALL
SELECT N'Billing', COUNT(*) FROM dbo.Billing
ORDER BY TableName;
GO

-- List primary key, unique, and double-booking indexes.
SELECT name, type_desc, is_unique, filter_definition
FROM sys.indexes
WHERE object_id = OBJECT_ID(N'dbo.Appointment')
   OR object_id = OBJECT_ID(N'dbo.Patient')
ORDER BY object_id, name;
GO

-- Confirm foreign keys exist.
SELECT name, OBJECT_NAME(parent_object_id) AS TableName
FROM sys.foreign_keys
ORDER BY TableName, name;
GO

-- Confirm CHECK constraints exist.
SELECT name, OBJECT_NAME(parent_object_id) AS TableName, definition
FROM sys.check_constraints
ORDER BY TableName, name;
GO

-- Confirm DEFAULT constraints exist.
SELECT
    dc.name,
    OBJECT_NAME(dc.parent_object_id) AS TableName,
    COL_NAME(dc.parent_object_id, dc.parent_column_id) AS ColumnName,
    dc.definition
FROM sys.default_constraints AS dc
ORDER BY TableName, ColumnName;
GO