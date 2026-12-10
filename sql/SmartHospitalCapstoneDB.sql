IF DB_ID(N'SmartHospitalCapstoneDB') IS NULL
BEGIN
    CREATE DATABASE SmartHospitalCapstoneDB;
END
GO

USE SmartHospitalCapstoneDB;
GO

IF OBJECT_ID(N'dbo.Billing', N'U') IS NOT NULL DROP TABLE dbo.Billing;
IF OBJECT_ID(N'dbo.Prescription', N'U') IS NOT NULL DROP TABLE dbo.Prescription;
IF OBJECT_ID(N'dbo.Appointment', N'U') IS NOT NULL DROP TABLE dbo.Appointment;
IF OBJECT_ID(N'dbo.Doctor', N'U') IS NOT NULL DROP TABLE dbo.Doctor;
IF OBJECT_ID(N'dbo.Patient', N'U') IS NOT NULL DROP TABLE dbo.Patient;
IF OBJECT_ID(N'dbo.Clinic', N'U') IS NOT NULL DROP TABLE dbo.Clinic;
GO

CREATE TABLE dbo.Clinic (
    ClinicID INT IDENTITY(1,1) PRIMARY KEY,
    ClinicName NVARCHAR(100) NOT NULL,
    City NVARCHAR(50) NOT NULL,
    ContactNumber NVARCHAR(20) NOT NULL
);

CREATE TABLE dbo.Patient (
    PatientID INT IDENTITY(1,1) PRIMARY KEY,
    FirstName NVARCHAR(50) NOT NULL,
    LastName NVARCHAR(50) NOT NULL,
    DateOfBirth DATE NOT NULL,
    Gender NVARCHAR(10) NULL,
    Phone NVARCHAR(20) NULL,
    Email NVARCHAR(100) UNIQUE NULL,
    BloodGroup NVARCHAR(5) NULL,
    RegisteredDate DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE)
);

CREATE TABLE dbo.Doctor (
    DoctorID INT IDENTITY(1,1) PRIMARY KEY,
    FirstName NVARCHAR(50) NOT NULL,
    LastName NVARCHAR(50) NOT NULL,
    Specialization NVARCHAR(80) NOT NULL,
    ClinicID INT NULL,
    ConsultationFee DECIMAL(10,2) NOT NULL CHECK (ConsultationFee >= 0),
    YearsOfExperience INT NOT NULL DEFAULT 0 CHECK (YearsOfExperience >= 0),
    CONSTRAINT FK_Doctor_Clinic FOREIGN KEY (ClinicID) REFERENCES dbo.Clinic(ClinicID)
);

CREATE TABLE dbo.Appointment (
    AppointmentID INT IDENTITY(1,1) PRIMARY KEY,
    PatientID INT NOT NULL,
    DoctorID INT NOT NULL,
    AppointmentDate DATETIME2 NOT NULL,
    Status NVARCHAR(20) NOT NULL DEFAULT N'SCHEDULED',
    Reason NVARCHAR(200) NULL,
    CONSTRAINT FK_Appointment_Patient FOREIGN KEY (PatientID) REFERENCES dbo.Patient(PatientID),
    CONSTRAINT FK_Appointment_Doctor FOREIGN KEY (DoctorID) REFERENCES dbo.Doctor(DoctorID)
);

IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE name = N'UX_Appointment_DoctorSlot'
      AND object_id = OBJECT_ID(N'dbo.Appointment')
)
BEGIN
    CREATE UNIQUE INDEX UX_Appointment_DoctorSlot
    ON dbo.Appointment (DoctorID, AppointmentDate)
    WHERE Status <> N'CANCELLED';
END;

IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE name = N'UX_Appointment_PatientSlot'
      AND object_id = OBJECT_ID(N'dbo.Appointment')
)
BEGIN
    CREATE UNIQUE INDEX UX_Appointment_PatientSlot
    ON dbo.Appointment (PatientID, AppointmentDate)
    WHERE Status <> N'CANCELLED';
END;

CREATE TABLE dbo.Prescription (
    PrescriptionID INT IDENTITY(1,1) PRIMARY KEY,
    AppointmentID INT NOT NULL,
    MedicineName NVARCHAR(100) NOT NULL,
    Dosage NVARCHAR(50) NOT NULL,
    DurationDays INT NOT NULL CHECK (DurationDays > 0),
    CONSTRAINT FK_Prescription_Appointment FOREIGN KEY (AppointmentID) REFERENCES dbo.Appointment(AppointmentID)
);

CREATE TABLE dbo.Billing (
    BillID INT IDENTITY(1,1) PRIMARY KEY,
    AppointmentID INT NOT NULL,
    Amount DECIMAL(10,2) NOT NULL CHECK (Amount >= 0),
    PaymentStatus NVARCHAR(20) NOT NULL DEFAULT N'PENDING',
    BillDate DATE NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    CONSTRAINT FK_Billing_Appointment FOREIGN KEY (AppointmentID) REFERENCES dbo.Appointment(AppointmentID)
);
GO

INSERT INTO dbo.Clinic (ClinicName, City, ContactNumber) VALUES
(N'Meridian Central Clinic', N'Chennai', N'044-28110001'),
(N'Meridian North Clinic', N'Chennai', N'044-28110002'),
(N'Meridian South Clinic', N'Bengaluru', N'080-41120003'),
(N'Meridian West Clinic', N'Hyderabad', N'040-23110004'),
(N'Meridian Regional Hospital', N'Chennai', N'044-28110005'),
(N'Meridian Heart & Care', N'Bengaluru', N'080-41120006'),
(N'Meridian Ortho Center', N'Hyderabad', N'040-23110007'),
(N'Meridian Family Clinic', N'Nellore', N'0861-2320008'),
(N'Meridian Diagnostics & Care', N'Coimbatore', N'0422-2210009'),
(N'Meridian Specialty Hub', N'Kochi', N'0484-2340010');

INSERT INTO dbo.Doctor (FirstName, LastName, Specialization, ClinicID, ConsultationFee, YearsOfExperience) VALUES
(N'Arjun', N'Rao', N'Cardiology', 1, 800.00, 12),
(N'Meera', N'Nair', N'Dermatology', 1, 600.00, 8),
(N'Karthik', N'Iyer', N'Orthopedics', 2, 750.00, 10),
(N'Divya', N'Menon', N'Pediatrics', 3, 550.00, 7),
(N'Rohan', N'Sharma', N'General Medicine', 5, 500.00, 15),
(N'Ananya', N'Das', N'Neurology', 5, 950.00, 14),
(N'Vikram', N'Patil', N'Cardiology', 6, 850.00, 11),
(N'Sneha', N'Kulkarni', N'Orthopedics', 7, 700.00, 9),
(N'Pradeep', N'Verma', N'General Medicine', 8, 450.00, 6),
(N'Pooja', N'Bhat', N'Dermatology', 9, 650.00, 5),
(N'Suresh', N'Reddy', N'Neurology', 10, 900.00, 13),
(N'Kavita', N'Joshi', N'Pediatrics', 4, 600.00, 9);

INSERT INTO dbo.Patient (FirstName, LastName, DateOfBirth, Gender, Phone, Email, BloodGroup, RegisteredDate) VALUES
(N'Aarav', N'Kumar', '1992-04-12', N'Male', N'9840111001', N'aarav.kumar@example.com', N'O+', '2025-01-10'),
(N'Diya', N'Krishnan', '1996-08-22', N'Female', N'9840111002', N'diya.krishnan@example.com', N'A+', '2025-02-14'),
(N'Rishi', N'Pillai', '1988-11-05', N'Male', N'9840111003', N'rishi.pillai@example.com', N'B+', '2025-03-01'),
(N'Neha', N'Gupta', '2000-01-19', N'Female', N'9840111004', N'neha.gupta@example.com', N'AB+', '2025-03-18'),
(N'Siddharth', N'Rao', '1985-06-30', N'Male', N'9840111005', N'siddharth.rao@example.com', N'O-', '2025-04-05'),
(N'Anjali', N'Varghese', '1994-09-14', N'Female', N'9840111006', N'anjali.v@example.com', N'A-', '2025-04-20'),
(N'Manish', N'Tiwari', '1979-12-25', N'Male', N'9840111007', N'manish.tiwari@example.com', N'B-', '2025-05-11'),
(N'Harini', N'Subramanian', '1998-03-08', N'Female', N'9840111008', N'harini.sub@example.com', N'O+', '2025-06-02'),
(N'Varun', N'Chawla', '1991-07-17', N'Male', N'9840111009', N'varun.chawla@example.com', N'A+', '2025-07-15'),
(N'Tanya', N'Sen', '1995-02-28', N'Female', N'9840111010', N'tanya.sen@example.com', N'B+', '2025-08-09'),
(N'Kiran', N'Desai', '1983-05-10', N'Male', N'9840111011', N'kiran.desai@example.com', N'AB-', '2025-09-21'),
(N'Ishita', N'Roy', '2001-10-03', N'Female', N'9840111012', N'ishita.roy@example.com', N'O+', '2025-10-12'),
(N'Nikhil', N'Kapoor', '1989-08-15', N'Male', N'9840111013', N'nikhil.kapoor@example.com', N'A+', '2025-11-04'),
(N'Shruti', N'Bansal', '1997-11-27', N'Female', N'9840111014', N'shruti.bansal@example.com', N'B+', '2025-12-01'),
(N'Aditi', N'Malhotra', '1993-01-23', N'Female', N'9840111015', N'aditi.malhotra@example.com', N'O-', '2026-01-19');

;WITH Numbers AS (
    SELECT TOP (210) ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS n
    FROM sys.all_objects a CROSS JOIN sys.all_objects b
)
INSERT INTO dbo.Appointment (PatientID, DoctorID, AppointmentDate, Status, Reason)
SELECT
    ((n - 1) % 15) + 1,
    ((n - 1) % 12) + 1,
    DATEADD(MINUTE, ((n - 1) / 12) * 30, CAST('2026-01-05 09:00:00' AS DATETIME2)),
    CASE
        WHEN n % 7 = 0 THEN N'CANCELLED'
        WHEN n <= 180 THEN N'COMPLETED'
        ELSE N'SCHEDULED'
    END,
    CONCAT(N'Consultation visit #', n)
FROM Numbers;

INSERT INTO dbo.Prescription (AppointmentID, MedicineName, Dosage, DurationDays)
SELECT TOP (20) AppointmentID, N'Atorvastatin 10mg', N'1 tablet once daily', 14
FROM dbo.Appointment
WHERE Status = N'COMPLETED'
ORDER BY AppointmentID;

INSERT INTO dbo.Billing (AppointmentID, Amount, PaymentStatus, BillDate)
SELECT TOP (20)
    a.AppointmentID,
    d.ConsultationFee,
    CASE WHEN a.AppointmentID % 4 = 0 THEN N'PENDING' ELSE N'PAID' END,
    CAST(a.AppointmentDate AS DATE)
FROM dbo.Appointment a
JOIN dbo.Doctor d ON a.DoctorID = d.DoctorID
WHERE a.Status = N'COMPLETED'
ORDER BY a.AppointmentID;
GO
