"""DatabaseContext and service implementations using parameterized SQL queries."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
import re
import pyodbc

from smart_hospital.dao.interfaces import (
    IAppointmentService,
    IBillingService,
    IClinicService,
    IDoctorService,
    IPatientService,
    IPrescriptionService,
)
from smart_hospital.exception.errors import (
    AppointmentConflictError,
    BillingError,
    ClinicCapacityError,
    DoctorUnavailableError,
    InvalidPatientDataError,
    PatientNotFoundError,
    PrescriptionValidationError,
    SmartHospitalError,
)
from smart_hospital.util.db_util import DBConnection


class DatabaseContext:
    """Encapsulates SQL Server connection and parameterized query execution."""

    def __init__(self, connection: pyodbc.Connection | None = None) -> None:
        self._conn = connection or DBConnection.get_connection()

    @property
    def connection(self) -> pyodbc.Connection:
        return self._conn

    def fetch_one(self, query: str, params: tuple = ()) -> dict | None:
        cursor = self._conn.cursor()
        cursor.execute(query, params)
        row = cursor.fetchone()
        if not row:
            return None
        columns = [col[0] for col in cursor.description]
        return dict(zip(columns, row))

    def fetch_all(self, query: str, params: tuple = ()) -> list[dict]:
        cursor = self._conn.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, r)) for r in rows]

    def execute_and_get_id(self, query: str, params: tuple = ()) -> int:
        cursor = self._conn.cursor()
        cursor.execute(query, params)
        row = cursor.fetchone()
        return int(row[0]) if row and row[0] is not None else 0

    def execute_non_query(self, query: str, params: tuple = ()) -> int:
        cursor = self._conn.cursor()
        cursor.execute(query, params)
        return cursor.rowcount

    def commit(self) -> None:
        self._conn.commit()

    def rollback(self) -> None:
        self._conn.rollback()


class PatientService(IPatientService):
    connection = None
    _EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, db_context: DatabaseContext | None = None) -> None:
        PatientService.connection = DBConnection.get_connection()
        self._db = db_context or DatabaseContext(PatientService.connection)

    @staticmethod
    def _validate_patient_data(data: dict) -> None:
        first_name = (data.get("first_name") or "").strip()
        last_name = (data.get("last_name") or "").strip()
        email = (data.get("email") or "").strip()
        dob = data.get("date_of_birth")

        if not first_name or not last_name:
            raise InvalidPatientDataError("Patient first name and last name are required.")
        if not PatientService._EMAIL_RE.match(email):
            raise InvalidPatientDataError("Patient email format is invalid.")
        if isinstance(dob, datetime):
            dob = dob.date()
        if isinstance(dob, str):
            dob = date.fromisoformat(dob)
        if isinstance(dob, date) and dob > date.today():
            raise InvalidPatientDataError("Date of birth cannot be in the future.")

    def get_patient_by_id(self, patient_id: int) -> dict:
        try:
            row = self._db.fetch_one(
                "SELECT * FROM dbo.Patient WHERE PatientID = ?",
                (patient_id,),
            )
            if not row:
                raise PatientNotFoundError(f"Patient with ID {patient_id} not found.")
            return row
        except PatientNotFoundError:
            raise
        except pyodbc.Error as err:
            raise SmartHospitalError(f"Failed to fetch patient {patient_id}.") from err

    def get_all_patients(self) -> list[dict]:
        try:
            return self._db.fetch_all("SELECT * FROM dbo.Patient ORDER BY PatientID")
        except pyodbc.Error as err:
            raise SmartHospitalError("Failed to retrieve patients.") from err

    def add_patient(self, patient_data: dict) -> int:
        self._validate_patient_data(patient_data)
        try:
            new_id = self._db.execute_and_get_id(
                """
                INSERT INTO dbo.Patient
                    (FirstName, LastName, DateOfBirth, Gender, Phone, Email, BloodGroup, RegisteredDate)
                OUTPUT INSERTED.PatientID
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    patient_data["first_name"].strip(),
                    patient_data["last_name"].strip(),
                    patient_data["date_of_birth"],
                    patient_data.get("gender", "Other"),
                    patient_data.get("phone", "9000000000"),
                    patient_data["email"].strip(),
                    patient_data.get("blood_group", "O+"),
                    patient_data.get("registered_date", date.today()),
                ),
            )
            self._db.commit()
            return new_id
        except InvalidPatientDataError:
            self._db.rollback()
            raise
        except pyodbc.IntegrityError as err:
            self._db.rollback()
            raise InvalidPatientDataError("Duplicate or invalid patient record.") from err
        except pyodbc.Error as err:
            self._db.rollback()
            raise SmartHospitalError("Failed to add patient.") from err

    def update_patient(self, patient_data: dict) -> bool:
        self._validate_patient_data(patient_data)
        patient_id = int(patient_data["patient_id"])
        self.get_patient_by_id(patient_id)
        try:
            updated = self._db.execute_non_query(
                """
                UPDATE dbo.Patient
                SET FirstName = ?, LastName = ?, DateOfBirth = ?, Gender = ?, Phone = ?, Email = ?, BloodGroup = ?
                WHERE PatientID = ?
                """,
                (
                    patient_data["first_name"].strip(),
                    patient_data["last_name"].strip(),
                    patient_data["date_of_birth"],
                    patient_data.get("gender", "Other"),
                    patient_data.get("phone", "9000000000"),
                    patient_data["email"].strip(),
                    patient_data.get("blood_group", "O+"),
                    patient_id,
                ),
            )
            self._db.commit()
            return updated > 0
        except pyodbc.Error as err:
            self._db.rollback()
            raise SmartHospitalError("Failed to update patient.") from err

    def delete_patient(self, patient_id: int) -> bool:
        self.get_patient_by_id(patient_id)
        try:
            deleted = self._db.execute_non_query(
                "DELETE FROM dbo.Patient WHERE PatientID = ?",
                (patient_id,),
            )
            self._db.commit()
            return deleted > 0
        except pyodbc.Error as err:
            self._db.rollback()
            raise SmartHospitalError("Failed to delete patient.") from err


def self_or_email_valid(email: str) -> bool:
    return bool(PatientService._EMAIL_RE.match(email))


class DoctorService(IDoctorService):
    connection = None

    def __init__(self, db_context: DatabaseContext | None = None) -> None:
        DoctorService.connection = DBConnection.get_connection()
        self._db = db_context or DatabaseContext(DoctorService.connection)

    def get_doctor_by_id(self, doctor_id: int) -> dict:
        row = self._db.fetch_one("SELECT * FROM dbo.Doctor WHERE DoctorID = ?", (doctor_id,))
        if not row:
            raise SmartHospitalError(f"Doctor with ID {doctor_id} not found.")
        return row

    def get_all_doctors(self) -> list[dict]:
        return self._db.fetch_all("SELECT * FROM dbo.Doctor ORDER BY DoctorID")

    def add_doctor(self, doctor_data: dict) -> int:
        fee = Decimal(str(doctor_data.get("consultation_fee", 0)))
        if fee < Decimal("0.00"):
            raise SmartHospitalError("Consultation fee cannot be negative.")
        doc_id = self._db.execute_and_get_id(
            """
            INSERT INTO dbo.Doctor
                (FirstName, LastName, Specialization, ClinicID, ConsultationFee, YearsOfExperience)
            OUTPUT INSERTED.DoctorID
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                doctor_data["first_name"].strip(),
                doctor_data["last_name"].strip(),
                doctor_data["specialization"].strip(),
                doctor_data.get("clinic_id"),
                fee,
                int(doctor_data.get("years_of_experience", 0)),
            ),
        )
        self._db.commit()
        return doc_id

    def update_doctor(self, doctor_data: dict) -> bool:
        fee = Decimal(str(doctor_data.get("consultation_fee", 0)))
        if fee < Decimal("0.00"):
            raise SmartHospitalError("Consultation fee cannot be negative.")
        updated = self._db.execute_non_query(
            """
            UPDATE dbo.Doctor
            SET FirstName = ?, LastName = ?, Specialization = ?, ClinicID = ?, ConsultationFee = ?, YearsOfExperience = ?
            WHERE DoctorID = ?
            """,
            (
                doctor_data["first_name"].strip(),
                doctor_data["last_name"].strip(),
                doctor_data["specialization"].strip(),
                doctor_data.get("clinic_id"),
                fee,
                int(doctor_data.get("years_of_experience", 0)),
                int(doctor_data["doctor_id"]),
            ),
        )
        self._db.commit()
        return updated > 0

    def delete_doctor(self, doctor_id: int) -> bool:
        deleted = self._db.execute_non_query("DELETE FROM dbo.Doctor WHERE DoctorID = ?", (doctor_id,))
        self._db.commit()
        return deleted > 0


class ClinicService(IClinicService):
    connection = None
    DEFAULT_DAILY_CAPACITY = 20

    def __init__(self, db_context: DatabaseContext | None = None) -> None:
        ClinicService.connection = DBConnection.get_connection()
        self._db = db_context or DatabaseContext(ClinicService.connection)

    def get_clinic_by_id(self, clinic_id: int) -> dict:
        row = self._db.fetch_one("SELECT * FROM dbo.Clinic WHERE ClinicID = ?", (clinic_id,))
        if not row:
            raise SmartHospitalError(f"Clinic with ID {clinic_id} not found.")
        return row

    def get_all_clinics(self) -> list[dict]:
        return self._db.fetch_all("SELECT * FROM dbo.Clinic ORDER BY ClinicID")

    def add_clinic(self, clinic_data: dict) -> int:
        clinic_id = self._db.execute_and_get_id(
            """
            INSERT INTO dbo.Clinic (ClinicName, City, ContactNumber)
            OUTPUT INSERTED.ClinicID
            VALUES (?, ?, ?)
            """,
            (
                clinic_data["clinic_name"].strip(),
                clinic_data["city"].strip(),
                clinic_data["contact_number"].strip(),
            ),
        )
        self._db.commit()
        return clinic_id

    def update_clinic(self, clinic_data: dict) -> bool:
        updated = self._db.execute_non_query(
            """
            UPDATE dbo.Clinic
            SET ClinicName = ?, City = ?, ContactNumber = ?
            WHERE ClinicID = ?
            """,
            (
                clinic_data["clinic_name"].strip(),
                clinic_data["city"].strip(),
                clinic_data["contact_number"].strip(),
                int(clinic_data["clinic_id"]),
            ),
        )
        self._db.commit()
        return updated > 0

    def delete_clinic(self, clinic_id: int) -> bool:
        deleted = self._db.execute_non_query("DELETE FROM dbo.Clinic WHERE ClinicID = ?", (clinic_id,))
        self._db.commit()
        return deleted > 0

    def assign_appointment(self, clinic_id: int, appointment_data: dict) -> int:
        self.get_clinic_by_id(clinic_id)
        appt_dt = appointment_data["appointment_date"]
        if isinstance(appt_dt, str):
            appt_dt = datetime.fromisoformat(appt_dt)
        day_start = appt_dt.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = appt_dt.replace(hour=23, minute=59, second=59, microsecond=999999)

        count_row = self._db.fetch_one(
            """
            SELECT COUNT(*) AS cnt
            FROM dbo.Appointment a
            JOIN dbo.Doctor d ON a.DoctorID = d.DoctorID
            WHERE d.ClinicID = ? AND a.AppointmentDate BETWEEN ? AND ? AND a.Status <> 'CANCELLED'
            """,
            (clinic_id, day_start, day_end),
        )
        daily_cap = int(appointment_data.get("daily_capacity", self.DEFAULT_DAILY_CAPACITY))
        if count_row and int(count_row["cnt"]) >= daily_cap:
            raise ClinicCapacityError(f"Clinic {clinic_id} reached daily capacity of {daily_cap}.")

        appt_service = AppointmentService(self._db)
        return appt_service.book_appointment(appointment_data)


class AppointmentService(IAppointmentService):
    connection = None

    def __init__(self, db_context: DatabaseContext | None = None) -> None:
        AppointmentService.connection = DBConnection.get_connection()
        self._db = db_context or DatabaseContext(AppointmentService.connection)

    def get_appointment_by_id(self, appointment_id: int) -> dict:
        row = self._db.fetch_one(
            "SELECT * FROM dbo.Appointment WHERE AppointmentID = ?",
            (appointment_id,),
        )
        if not row:
            raise SmartHospitalError(f"Appointment with ID {appointment_id} not found.")
        return row

    def get_all_appointments(self) -> list[dict]:
        return self._db.fetch_all("SELECT * FROM dbo.Appointment ORDER BY AppointmentID")

    def add_appointment(self, appointment_data: dict) -> int:
        return self.book_appointment(appointment_data)

    def book_appointment(self, appointment_data: dict) -> int:
        patient_id = int(appointment_data["patient_id"])
        doctor_id = int(appointment_data["doctor_id"])
        appt_date = appointment_data["appointment_date"]
        if isinstance(appt_date, str):
            appt_date = datetime.fromisoformat(appt_date)

        patient_row = self._db.fetch_one(
            "SELECT PatientID FROM dbo.Patient WHERE PatientID = ?", (patient_id,)
        )
        if not patient_row:
            raise PatientNotFoundError(f"Patient with ID {patient_id} not found.")

        doctor_slot = self._db.fetch_one(
            """
            SELECT AppointmentID FROM dbo.Appointment
            WHERE DoctorID = ? AND AppointmentDate = ? AND Status <> 'CANCELLED'
            """,
            (doctor_id, appt_date),
        )
        if doctor_slot:
            raise DoctorUnavailableError(
                f"Doctor {doctor_id} is unavailable at {appt_date.isoformat()}."
            )

        patient_conflict = self._db.fetch_one(
            """
            SELECT AppointmentID FROM dbo.Appointment
            WHERE PatientID = ? AND AppointmentDate = ? AND Status <> 'CANCELLED'
            """,
            (patient_id, appt_date),
        )
        if patient_conflict:
            raise AppointmentConflictError(
                f"Patient {patient_id} already has an appointment at {appt_date.isoformat()}."
            )

        try:
            appt_id = self._db.execute_and_get_id(
                """
                INSERT INTO dbo.Appointment (PatientID, DoctorID, AppointmentDate, Status, Reason)
                OUTPUT INSERTED.AppointmentID
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    patient_id,
                    doctor_id,
                    appt_date,
                    appointment_data.get("status", "SCHEDULED"),
                    appointment_data.get("reason", "Consultation"),
                ),
            )
            self._db.commit()
            return appt_id
        except pyodbc.IntegrityError as err:
            self._db.rollback()
            raise AppointmentConflictError(
                "The selected appointment slot is no longer available."
            ) from err
        except pyodbc.Error as err:
            self._db.rollback()
            raise SmartHospitalError("Failed to book appointment.") from err

    def update_appointment(self, appointment_data: dict) -> bool:
        updated = self._db.execute_non_query(
            """
            UPDATE dbo.Appointment
            SET PatientID = ?, DoctorID = ?, AppointmentDate = ?, Status = ?, Reason = ?
            WHERE AppointmentID = ?
            """,
            (
                int(appointment_data["patient_id"]),
                int(appointment_data["doctor_id"]),
                appointment_data["appointment_date"],
                appointment_data["status"],
                appointment_data.get("reason", ""),
                int(appointment_data["appointment_id"]),
            ),
        )
        self._db.commit()
        return updated > 0

    def delete_appointment(self, appointment_id: int) -> bool:
        deleted = self._db.execute_non_query(
            "DELETE FROM dbo.Appointment WHERE AppointmentID = ?", (appointment_id,)
        )
        self._db.commit()
        return deleted > 0

    def confirm_appointment(self, appointment_id: int) -> bool:
        appt = self.get_appointment_by_id(appointment_id)
        appt_dt = appt["AppointmentDate"]
        if isinstance(appt_dt, str):
            appt_dt = datetime.fromisoformat(appt_dt)
        if appt_dt < datetime.now():
            raise SmartHospitalError("Cannot confirm an appointment in the past.")
        return self._set_status(appointment_id, "CONFIRMED")

    def cancel_appointment(self, appointment_id: int) -> bool:
        appt = self.get_appointment_by_id(appointment_id)
        if str(appt["Status"]).upper() == "COMPLETED":
            raise SmartHospitalError("Cancelling an already-completed appointment is not allowed.")
        return self._set_status(appointment_id, "CANCELLED")

    def reschedule_appointment(self, appointment_id: int, new_slot: datetime) -> bool:
        appt = self.get_appointment_by_id(appointment_id)
        if str(appt["Status"]).upper() == "COMPLETED":
            raise SmartHospitalError("Cannot reschedule a completed appointment.")
        conflict = self._db.fetch_one(
            """
            SELECT AppointmentID FROM dbo.Appointment
            WHERE DoctorID = ? AND AppointmentDate = ? AND AppointmentID <> ? AND Status <> 'CANCELLED'
            """,
            (appt["DoctorID"], new_slot, appointment_id),
        )
        if conflict:
            raise AppointmentConflictError("New slot conflicts with another appointment.")
        updated = self._db.execute_non_query(
            "UPDATE dbo.Appointment SET AppointmentDate = ?, Status = 'RESCHEDULED' WHERE AppointmentID = ?",
            (new_slot, appointment_id),
        )
        self._db.commit()
        return updated > 0

    def _set_status(self, appointment_id: int, status: str) -> bool:
        updated = self._db.execute_non_query(
            "UPDATE dbo.Appointment SET Status = ? WHERE AppointmentID = ?",
            (status, appointment_id),
        )
        self._db.commit()
        return updated > 0


class PrescriptionService(IPrescriptionService):
    connection = None

    def __init__(self, db_context: DatabaseContext | None = None) -> None:
        PrescriptionService.connection = DBConnection.get_connection()
        self._db = db_context or DatabaseContext(PrescriptionService.connection)

    def get_prescription_by_id(self, prescription_id: int) -> dict:
        row = self._db.fetch_one(
            "SELECT * FROM dbo.Prescription WHERE PrescriptionID = ?", (prescription_id,)
        )
        if not row:
            raise SmartHospitalError(f"Prescription with ID {prescription_id} not found.")
        return row

    def get_all_prescriptions(self) -> list[dict]:
        return self._db.fetch_all("SELECT * FROM dbo.Prescription ORDER BY PrescriptionID")

    def add_prescription(self, prescription_data: dict) -> int:
        med = (prescription_data.get("medicine_name") or "").strip()
        dosage = (prescription_data.get("dosage") or "").strip()
        duration = int(prescription_data.get("duration_days", 0))

        if not med or not dosage or duration <= 0:
            raise PrescriptionValidationError(
                "Prescription requires medicine name, dosage, and duration_days > 0."
            )

        presc_id = self._db.execute_and_get_id(
            """
            INSERT INTO dbo.Prescription (AppointmentID, MedicineName, Dosage, DurationDays)
            OUTPUT INSERTED.PrescriptionID
            VALUES (?, ?, ?, ?)
            """,
            (int(prescription_data["appointment_id"]), med, dosage, duration),
        )
        self._db.commit()
        return presc_id

    def update_prescription(self, prescription_data: dict) -> bool:
        duration = int(prescription_data.get("duration_days", 0))
        if duration <= 0:
            raise PrescriptionValidationError("Duration days must be greater than zero.")
        updated = self._db.execute_non_query(
            """
            UPDATE dbo.Prescription
            SET AppointmentID = ?, MedicineName = ?, Dosage = ?, DurationDays = ?
            WHERE PrescriptionID = ?
            """,
            (
                int(prescription_data["appointment_id"]),
                prescription_data["medicine_name"].strip(),
                prescription_data["dosage"].strip(),
                duration,
                int(prescription_data["prescription_id"]),
            ),
        )
        self._db.commit()
        return updated > 0

    def delete_prescription(self, prescription_id: int) -> bool:
        deleted = self._db.execute_non_query(
            "DELETE FROM dbo.Prescription WHERE PrescriptionID = ?", (prescription_id,)
        )
        self._db.commit()
        return deleted > 0


class BillingService(IBillingService):
    connection = None

    def __init__(self, db_context: DatabaseContext | None = None) -> None:
        BillingService.connection = DBConnection.get_connection()
        self._db = db_context or DatabaseContext(BillingService.connection)

    def get_billing_by_id(self, billing_id: int) -> dict:
        row = self._db.fetch_one("SELECT * FROM dbo.Billing WHERE BillID = ?", (billing_id,))
        if not row:
            raise SmartHospitalError(f"Billing record with ID {billing_id} not found.")
        return row

    def get_all_billings(self) -> list[dict]:
        return self._db.fetch_all("SELECT * FROM dbo.Billing ORDER BY BillID")

    def add_billing(self, billing_data: dict) -> int:
        return self.generate_bill(
            appointment_id=int(billing_data["appointment_id"]),
            amount=float(billing_data["amount"]),
            payment_status=billing_data.get("payment_status", "PENDING"),
        )

    def generate_bill(
        self, appointment_id: int, amount: float, payment_status: str = "PENDING"
    ) -> int:
        amt = Decimal(str(amount))
        if amt < Decimal("0.00"):
            raise BillingError("Billing amount cannot be negative.")

        appt = self._db.fetch_one(
            "SELECT AppointmentID FROM dbo.Appointment WHERE AppointmentID = ?",
            (appointment_id,),
        )
        if not appt:
            raise BillingError(f"Cannot generate bill for non-existent appointment {appointment_id}.")

        try:
            bill_id = self._db.execute_and_get_id(
                """
                INSERT INTO dbo.Billing (AppointmentID, Amount, PaymentStatus, BillDate)
                OUTPUT INSERTED.BillID
                VALUES (?, ?, ?, ?)
                """,
                (appointment_id, amt, payment_status, date.today()),
            )
            self._db.commit()
            return bill_id
        except BillingError:
            self._db.rollback()
            raise
        except pyodbc.Error as err:
            self._db.rollback()
            raise BillingError("Failed to generate bill.") from err

    def update_billing(self, billing_data: dict) -> bool:
        amt = Decimal(str(billing_data["amount"]))
        if amt < Decimal("0.00"):
            raise BillingError("Billing amount cannot be negative.")
        updated = self._db.execute_non_query(
            """
            UPDATE dbo.Billing
            SET AppointmentID = ?, Amount = ?, PaymentStatus = ?
            WHERE BillID = ?
            """,
            (
                int(billing_data["appointment_id"]),
                amt,
                billing_data["payment_status"],
                int(billing_data["bill_id"]),
            ),
        )
        self._db.commit()
        return updated > 0

    def delete_billing(self, billing_id: int) -> bool:
        deleted = self._db.execute_non_query("DELETE FROM dbo.Billing WHERE BillID = ?", (billing_id,))
        self._db.commit()
        return deleted > 0
