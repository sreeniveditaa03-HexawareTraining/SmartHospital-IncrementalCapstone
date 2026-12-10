"""Unit tests for SmartHospital entities, services, exceptions, and reports."""

from __future__ import annotations

from datetime import date, datetime, timedelta
import unittest
from unittest.mock import MagicMock, patch

from smart_hospital.dao.reports import ReportGenerator
from smart_hospital.dao.services import (
    AppointmentService,
    BillingService,
    ClinicService,
    DatabaseContext,
    PatientService,
    PrescriptionService,
)
from smart_hospital.entity.models import Appointment, Doctor, Patient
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


class SmartHospitalTestSuite(unittest.TestCase):
    def setUp(self) -> None:
        self.mock_db = MagicMock(spec=DatabaseContext)
        self.conn_patcher = patch("smart_hospital.util.db_util.DBConnection.get_connection", return_value=MagicMock())
        self.conn_patcher.start()

    def tearDown(self) -> None:
        self.conn_patcher.stop()

    def test_tc01_invalid_patient_data(self) -> None:
        service = PatientService(self.mock_db)
        with self.assertRaises(InvalidPatientDataError):
            service.add_patient(
                {
                    "first_name": "",
                    "last_name": "Doe",
                    "date_of_birth": date.today() + timedelta(days=1),
                    "email": "not-an-email",
                }
            )

    def test_tc02_doctor_unavailable_raises(self) -> None:
        slot = datetime(2026, 12, 20, 11, 0)
        self.mock_db.fetch_one.side_effect = [
            {"PatientID": 1},
            {"AppointmentID": 99},
        ]
        service = AppointmentService(self.mock_db)
        with self.assertRaises(DoctorUnavailableError):
            service.book_appointment({"patient_id": 1, "doctor_id": 2, "appointment_date": slot})

    def test_tc03_appointment_conflict_raises(self) -> None:
        slot = datetime(2026, 12, 20, 12, 0)
        self.mock_db.fetch_one.side_effect = [
            {"PatientID": 1},
            None,
            {"AppointmentID": 55},
        ]
        service = AppointmentService(self.mock_db)
        with self.assertRaises(AppointmentConflictError):
            service.book_appointment({"patient_id": 1, "doctor_id": 2, "appointment_date": slot})

    def test_tc04_prescription_duration_subtests(self) -> None:
        service = PrescriptionService(self.mock_db)
        for bad_days in [-1, 0]:
            with self.subTest(duration_days=bad_days):
                with self.assertRaises(PrescriptionValidationError):
                    service.add_prescription(
                        {
                            "appointment_id": 1,
                            "medicine_name": "Amoxicillin",
                            "dosage": "500mg",
                            "duration_days": bad_days,
                        }
                    )

        self.mock_db.execute_and_get_id.return_value = 10
        created_id = service.add_prescription(
            {
                "appointment_id": 1,
                "medicine_name": "Amoxicillin",
                "dosage": "500mg",
                "duration_days": 1,
            }
        )
        self.assertEqual(created_id, 10)

    def test_tc05_billing_validation(self) -> None:
        service = BillingService(self.mock_db)
        with self.assertRaises(BillingError):
            service.generate_bill(appointment_id=1, amount=-50.0)

        self.mock_db.fetch_one.return_value = None
        with self.assertRaises(BillingError):
            service.generate_bill(appointment_id=999, amount=250.0)

    def test_tc06_patient_not_found_message(self) -> None:
        self.mock_db.fetch_one.return_value = None
        service = PatientService(self.mock_db)
        with self.assertRaises(PatientNotFoundError) as ctx:
            service.get_patient_by_id(404)
        self.assertIn("404", str(ctx.exception))

    def test_tc07_clinic_capacity_exceeded(self) -> None:
        self.mock_db.fetch_one.side_effect = [
            {"ClinicID": 1, "ClinicName": "Central"},
            {"cnt": 20},
        ]
        service = ClinicService(self.mock_db)
        with self.assertRaises(ClinicCapacityError):
            service.assign_appointment(
                1,
                {
                    "patient_id": 1,
                    "doctor_id": 1,
                    "appointment_date": datetime(2026, 12, 20, 9, 30),
                },
            )

    def test_tc08_past_confirm_and_completed_cancel_rejected(self) -> None:
        p = Patient(1, "Aarav", "Kumar", date(1992, 4, 12), "Male", "9840111001", "a@b.com", "O+")
        d = Doctor(1, "Arjun", "Rao", "Cardiology", 1, 500, 5, "9840111002")
        past_appt = Appointment(1, p, d, datetime.now() - timedelta(days=2), "SCHEDULED")
        with self.assertRaises(SmartHospitalError):
            past_appt.confirm()

        completed_appt = Appointment(2, p, d, datetime.now() - timedelta(days=1), "COMPLETED")
        with self.assertRaises(SmartHospitalError):
            completed_appt.cancel()

    def test_tc09_reports_empty_and_populated(self) -> None:
        self.assertEqual(ReportGenerator.find_most_booked_doctors([], 3), [])
        self.assertEqual(ReportGenerator.get_cancelled_appointment_rate([]), 0.0)
        self.assertEqual(ReportGenerator.get_average_fee_by_specialization([]), {})

        appts = [
            {"DoctorID": 1, "Status": "CANCELLED"},
            {"DoctorID": 1, "Status": "COMPLETED"},
            {"DoctorID": 2, "Status": "SCHEDULED"},
        ]
        self.assertEqual(ReportGenerator.find_most_booked_doctors(appts, 1), [(1, 2)])
        self.assertAlmostEqual(ReportGenerator.get_cancelled_appointment_rate(appts), 33.33, places=2)

    def test_tc10_book_appointment_saves_once(self) -> None:
        slot = datetime(2026, 12, 20, 14, 0)
        self.mock_db.fetch_one.side_effect = [{"PatientID": 1}, None, None]
        self.mock_db.execute_and_get_id.return_value = 77

        service = AppointmentService(self.mock_db)
        new_id = service.book_appointment({"patient_id": 1, "doctor_id": 2, "appointment_date": slot})

        self.assertEqual(new_id, 77)
        self.assertEqual(self.mock_db.execute_and_get_id.call_count, 1)
        self.mock_db.commit.assert_called_once()


if __name__ == "__main__":
    unittest.main()
