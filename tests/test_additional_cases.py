from datetime import date, datetime, timedelta
import unittest

from smart_hospital.dao.services import PatientService
from smart_hospital.entity.models import (
    Appointment,
    Doctor,
    Patient,
    Prescription,
    Billing,
)
from smart_hospital.exception.errors import (
    InvalidPatientDataError,
    PrescriptionValidationError,
    SmartHospitalError,
    BillingError,
)


class AdditionalSmartHospitalTests(unittest.TestCase):
    def test_tc11_valid_patient_data_is_accepted(self):
        PatientService._validate_patient_data({
            "first_name": "Arun",
            "last_name": "Kumar",
            "email": "arun@example.com",
            "date_of_birth": date(1990, 1, 1),
        })

    def test_tc12_malformed_email_is_rejected(self):
        with self.assertRaises(InvalidPatientDataError):
            PatientService._validate_patient_data({
                "first_name": "Arun",
                "last_name": "Kumar",
                "email": "not-an-email",
                "date_of_birth": date(1990, 1, 1),
            })

    def test_tc13_future_date_of_birth_is_rejected(self):
        with self.assertRaises(InvalidPatientDataError):
            PatientService._validate_patient_data({
                "first_name": "Arun",
                "last_name": "Kumar",
                "email": "arun@example.com",
                "date_of_birth": date.today() + timedelta(days=1),
            })

    def test_tc14_missing_last_name_is_rejected(self):
        with self.assertRaises(InvalidPatientDataError):
            PatientService._validate_patient_data({
                "first_name": "Arun",
                "last_name": "",
                "email": "arun@example.com",
                "date_of_birth": date(1990, 1, 1),
            })

    def test_tc15_invalid_patient_phone_is_rejected(self):
        with self.assertRaises(InvalidPatientDataError):
            Patient(
                1, "Arun", "Kumar", date(1990, 1, 1),
                "Male", "abc", "arun@example.com", "O+"
            )

    def test_tc16_zero_day_prescription_is_rejected(self):
        with self.assertRaises(PrescriptionValidationError):
            Prescription(1, None, "Medicine", "500mg", 0)

    def test_tc17_valid_prescription_passes_validation(self):
        prescription = Prescription(
            1, None, "Medicine", "500mg once daily", 1
        )
        self.assertTrue(prescription.validate_dosage())

    def test_tc18_future_appointment_can_be_confirmed(self):
        patient = Patient(
            1, "Arun", "Kumar", date(1990, 1, 1),
            "Male", "9840111001", "arun@example.com", "O+"
        )
        doctor = Doctor(
            1, "Suresh", "Raman", "Cardiology",
            1, 800, 12, "9840222001"
        )
        appointment = Appointment(
            1, patient, doctor,
            datetime.now() + timedelta(days=1), "SCHEDULED"
        )
        appointment.confirm()
        self.assertEqual(appointment.status, "CONFIRMED")

    def test_tc19_scheduled_appointment_can_be_cancelled(self):
        patient = Patient(
            1, "Arun", "Kumar", date(1990, 1, 1),
            "Male", "9840111001", "arun@example.com", "O+"
        )
        doctor = Doctor(
            1, "Suresh", "Raman", "Cardiology",
            1, 800, 12, "9840222001"
        )
        appointment = Appointment(
            1, patient, doctor,
            datetime.now() + timedelta(days=1), "SCHEDULED"
        )
        appointment.cancel()
        self.assertEqual(appointment.status, "CANCELLED")

    def test_tc20_completed_appointment_cannot_be_rescheduled(self):
        patient = Patient(
            1, "Arun", "Kumar", date(1990, 1, 1),
            "Male", "9840111001", "arun@example.com", "O+"
        )
        doctor = Doctor(
            1, "Suresh", "Raman", "Cardiology",
            1, 800, 12, "9840222001"
        )
        appointment = Appointment(
            1, patient, doctor, datetime.now(), "COMPLETED"
        )
        with self.assertRaises(SmartHospitalError):
            appointment.reschedule(datetime.now() + timedelta(days=1))

    def test_tc21_negative_bill_amount_is_rejected(self):
        with self.assertRaises(BillingError):
            Billing(amount=-1)

    def test_tc22_bill_payment_is_processed_only_once(self):
        bill = Billing(amount=800)

        self.assertTrue(bill.process_payment())
        self.assertEqual(bill.payment_status, "PAID")
        self.assertFalse(bill.process_payment())

    def test_tc23_unknown_bill_status_is_rejected(self):
        with self.assertRaises(BillingError):
            Billing(payment_status="INVALID")


if __name__ == "__main__":
    unittest.main()