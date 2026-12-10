"""Menu-driven console application for SmartHospital."""

from __future__ import annotations

from datetime import date, datetime

from smart_hospital.dao.concurrency import ConcurrencyRunner
from smart_hospital.dao.reports import ReportGenerator
from smart_hospital.dao.services import (
    AppointmentService,
    BillingService,
    ClinicService,
    DoctorService,
    PatientService,
    PrescriptionService,
)
from smart_hospital.entity.models import Appointment, Clinic, Doctor, MedicalRecord, Money, Patient, Prescription
from smart_hospital.exception.errors import SmartHospitalError
from smart_hospital.util.db_util import DBConnection


class MainModule:
    """Console entry point for SmartHospital."""

    def __init__(self) -> None:
        self.patient_service = PatientService()
        self.doctor_service = DoctorService()
        self.clinic_service = ClinicService()
        self.appointment_service = AppointmentService()
        self.prescription_service = PrescriptionService()
        self.billing_service = BillingService()
        self.concurrency = ConcurrencyRunner()

    def _patient_menu(self) -> None:
        print("1. Get by ID | 2. Get All | 3. Add | 4. Update | 5. Delete")
        choice = input("Choice: ").strip()
        if choice == "1":
            pid = int(input("Patient ID: "))
            print(self.patient_service.get_patient_by_id(pid))
        elif choice == "2":
            for p in self.patient_service.get_all_patients():
                print(p)
        elif choice == "3":
            new_id = self.patient_service.add_patient(
                {
                    "first_name": input("First name: "),
                    "last_name": input("Last name: "),
                    "date_of_birth": date.fromisoformat(input("DOB (YYYY-MM-DD): ")),
                    "gender": input("Gender: "),
                    "phone": input("Phone: "),
                    "email": input("Email: "),
                    "blood_group": input("Blood group: "),
                }
            )
            print(f"Created Patient ID: {new_id}")
        elif choice == "4":
            ok = self.patient_service.update_patient(
                {
                    "patient_id": int(input("Patient ID: ")),
                    "first_name": input("First name: "),
                    "last_name": input("Last name: "),
                    "date_of_birth": date.fromisoformat(input("DOB (YYYY-MM-DD): ")),
                    "gender": input("Gender: "),
                    "phone": input("Phone: "),
                    "email": input("Email: "),
                    "blood_group": input("Blood group: "),
                }
            )
            print("Updated:", ok)
        elif choice == "5":
            pid = int(input("Patient ID to delete: "))
            print("Deleted:", self.patient_service.delete_patient(pid))

    def _doctor_menu(self) -> None:
        print("1. Get by ID | 2. Get All | 3. Add | 4. Update | 5. Delete")
        choice = input("Choice: ").strip()
        if choice == "1":
            print(self.doctor_service.get_doctor_by_id(int(input("Doctor ID: "))))
        elif choice == "2":
            for d in self.doctor_service.get_all_doctors():
                print(d)
        elif choice == "3":
            new_id = self.doctor_service.add_doctor(
                {
                    "first_name": input("First name: "),
                    "last_name": input("Last name: "),
                    "specialization": input("Specialization: "),
                    "clinic_id": int(input("Clinic ID: ")),
                    "consultation_fee": float(input("Consultation fee: ")),
                    "years_of_experience": int(input("Years of experience: ")),
                }
            )
            print(f"Created Doctor ID: {new_id}")
        elif choice == "4":
            ok = self.doctor_service.update_doctor(
                {
                    "doctor_id": int(input("Doctor ID: ")),
                    "first_name": input("First name: "),
                    "last_name": input("Last name: "),
                    "specialization": input("Specialization: "),
                    "clinic_id": int(input("Clinic ID: ")),
                    "consultation_fee": float(input("Consultation fee: ")),
                    "years_of_experience": int(input("Years of experience: ")),
                }
            )
            print("Updated:", ok)
        elif choice == "5":
            print("Deleted:", self.doctor_service.delete_doctor(int(input("Doctor ID: "))))

    def _clinic_menu(self) -> None:
        print("1. Get by ID | 2. Get All | 3. Add | 4. Update | 5. Delete | 6. Assign Appointment")
        choice = input("Choice: ").strip()
        if choice == "1":
            print(self.clinic_service.get_clinic_by_id(int(input("Clinic ID: "))))
        elif choice == "2":
            for c in self.clinic_service.get_all_clinics():
                print(c)
        elif choice == "3":
            new_id = self.clinic_service.add_clinic(
                {
                    "clinic_name": input("Clinic name: "),
                    "city": input("City: "),
                    "contact_number": input("Contact number: "),
                }
            )
            print(f"Created Clinic ID: {new_id}")
        elif choice == "4":
            ok = self.clinic_service.update_clinic(
                {
                    "clinic_id": int(input("Clinic ID: ")),
                    "clinic_name": input("Clinic name: "),
                    "city": input("City: "),
                    "contact_number": input("Contact number: "),
                }
            )
            print("Updated:", ok)
        elif choice == "5":
            print("Deleted:", self.clinic_service.delete_clinic(int(input("Clinic ID: "))))
        elif choice == "6":
            appt_id = self.clinic_service.assign_appointment(
                int(input("Clinic ID: ")),
                {
                    "patient_id": int(input("Patient ID: ")),
                    "doctor_id": int(input("Doctor ID: ")),
                    "appointment_date": datetime.fromisoformat(input("Date/Time (YYYY-MM-DDTHH:MM): ")),
                    "reason": input("Reason: "),
                },
            )
            print(f"Assigned Appointment ID: {appt_id}")

    def _appointment_menu(self) -> None:
        print("1. Get by ID | 2. Get All | 3. Book | 4. Update | 5. Delete | 6. Confirm | 7. Cancel | 8. Reschedule")
        choice = input("Choice: ").strip()
        if choice == "1":
            print(self.appointment_service.get_appointment_by_id(int(input("Appointment ID: "))))
        elif choice == "2":
            for a in self.appointment_service.get_all_appointments():
                print(a)
        elif choice == "3":
            appt_id = self.appointment_service.book_appointment(
                {
                    "patient_id": int(input("Patient ID: ")),
                    "doctor_id": int(input("Doctor ID: ")),
                    "appointment_date": datetime.fromisoformat(input("Date/Time (YYYY-MM-DDTHH:MM): ")),
                    "reason": input("Reason: "),
                }
            )
            print(f"Booked Appointment ID: {appt_id}")
        elif choice == "4":
            ok = self.appointment_service.update_appointment(
                {
                    "appointment_id": int(input("Appointment ID: ")),
                    "patient_id": int(input("Patient ID: ")),
                    "doctor_id": int(input("Doctor ID: ")),
                    "appointment_date": datetime.fromisoformat(input("Date/Time (YYYY-MM-DDTHH:MM): ")),
                    "status": input("Status: "),
                    "reason": input("Reason: "),
                }
            )
            print("Updated:", ok)
        elif choice == "5":
            print("Deleted:", self.appointment_service.delete_appointment(int(input("Appointment ID: "))))
        elif choice == "6":
            print("Confirmed:", self.appointment_service.confirm_appointment(int(input("Appointment ID: "))))
        elif choice == "7":
            print("Cancelled:", self.appointment_service.cancel_appointment(int(input("Appointment ID: "))))
        elif choice == "8":
            appt_id = int(input("Appointment ID: "))
            slot = datetime.fromisoformat(input("New Date/Time (YYYY-MM-DDTHH:MM): "))
            print("Rescheduled:", self.appointment_service.reschedule_appointment(appt_id, slot))

    def _prescription_menu(self) -> None:
        print("1. Get by ID | 2. Get All | 3. Add | 4. Update | 5. Delete")
        choice = input("Choice: ").strip()
        if choice == "1":
            print(self.prescription_service.get_prescription_by_id(int(input("Prescription ID: "))))
        elif choice == "2":
            for rx in self.prescription_service.get_all_prescriptions():
                print(rx)
        elif choice == "3":
            rx_id = self.prescription_service.add_prescription(
                {
                    "appointment_id": int(input("Appointment ID: ")),
                    "medicine_name": input("Medicine name: "),
                    "dosage": input("Dosage: "),
                    "duration_days": int(input("Duration days: ")),
                }
            )
            print(f"Added Prescription ID: {rx_id}")
        elif choice == "4":
            ok = self.prescription_service.update_prescription(
                {
                    "prescription_id": int(input("Prescription ID: ")),
                    "appointment_id": int(input("Appointment ID: ")),
                    "medicine_name": input("Medicine name: "),
                    "dosage": input("Dosage: "),
                    "duration_days": int(input("Duration days: ")),
                }
            )
            print("Updated:", ok)
        elif choice == "5":
            print("Deleted:", self.prescription_service.delete_prescription(int(input("Prescription ID: "))))

    def _billing_menu(self) -> None:
        print("1. Get by ID | 2. Get All | 3. Generate Bill | 4. Update | 5. Delete")
        choice = input("Choice: ").strip()
        if choice == "1":
            print(self.billing_service.get_billing_by_id(int(input("Bill ID: "))))
        elif choice == "2":
            for b in self.billing_service.get_all_billings():
                print(b)
        elif choice == "3":
            bill_id = self.billing_service.generate_bill(
                appointment_id=int(input("Appointment ID: ")),
                amount=float(input("Amount: ")),
                payment_status=input("Payment status (PENDING/PAID): ") or "PENDING",
            )
            print(f"Generated Bill ID: {bill_id}")
        elif choice == "4":
            ok = self.billing_service.update_billing(
                {
                    "bill_id": int(input("Bill ID: ")),
                    "appointment_id": int(input("Appointment ID: ")),
                    "amount": float(input("Amount: ")),
                    "payment_status": input("Payment status: "),
                }
            )
            print("Updated:", ok)
        elif choice == "5":
            print("Deleted:", self.billing_service.delete_billing(int(input("Bill ID: "))))

    def _domain_demo(self) -> None:
        p = Patient(1, "Aarav", "Kumar", date(1992, 4, 12), "Male", "9840111001", "aarav@example.com", "O+")
        d = Doctor(1, "Arjun", "Rao", "Cardiology", 1, 800.00, 12, "9840222001")
        c = Clinic(1, "Meridian Central Clinic", "Chennai", "044-28110001")
        c.add_doctor(d)
        appt = Appointment(10, p, d, datetime(2026, 12, 20, 10, 0), "SCHEDULED", "Chest check")
        d.add_to_schedule(appt)
        p.add_visit(appt)
        rx = Prescription(1, appt, "Aspirin 75mg", "1 once daily", 7)
        rx.validate_dosage()
        rec = MedicalRecord(1, p, "Routine check", "Vitals normal")
        rec.add_entry("Follow-up in 2 weeks")
        fee = Money(800, "INR")

        people: list[Patient | Doctor] = [p, d]
        for person in people:
            print(person.describe_role())
        print("Clinic doctors:", [doc.get_full_name() for doc in c.find_doctors_by_specialization("Cardiology")])
        print("Money value:", fee)
        print("Audit trail:", rec.audit_trail())

    def _reports_menu(self) -> None:
        appts = self.appointment_service.get_all_appointments()
        bills = self.billing_service.get_all_billings()
        patients = self.patient_service.get_all_patients()
        prescriptions = self.prescription_service.get_all_prescriptions()
        doctors = self.doctor_service.get_all_doctors()

        print("Most Booked Doctors:", ReportGenerator.find_most_booked_doctors(appts, 5))
        print("Monthly Revenue:", ReportGenerator.get_monthly_revenue_report(bills))
        print("No Recent Visit (6m):", len(ReportGenerator.get_patients_with_no_recent_visit(patients, appts, 6)))
        print("Prescription Frequency:", ReportGenerator.get_prescription_frequency(prescriptions))
        print("Avg Fee by Specialization:", ReportGenerator.get_average_fee_by_specialization(doctors))
        print("Cancelled Rate (%):", ReportGenerator.get_cancelled_appointment_rate(appts))

    def _concurrency_menu(self) -> None:
        self.concurrency.parallel_daily_schedule_build([1, 2, 3, 4])
        self.concurrency.bulk_sms_appointment_reminders([1, 2, 3, 4, 5])
        self.concurrency.nightly_billing_reconciliation([1, 2, 3, 4, 5])
        print("Dashboard:", self.concurrency.dashboard_load())

    def run(self) -> None:
        while True:
            print("\n=== SmartHospital Console Menu ===")
            print("1. Patient operations")
            print("2. Doctor operations")
            print("3. Clinic operations")
            print("4. Appointment operations")
            print("5. Prescription operations")
            print("6. Billing operations")
            print("7. Domain operations demo")
            print("8. Reports")
            print("9. Concurrency demo")
            print("0. Exit")

            choice = input("Enter option: ").strip()
            try:
                if choice == "1":
                    self._patient_menu()
                elif choice == "2":
                    self._doctor_menu()
                elif choice == "3":
                    self._clinic_menu()
                elif choice == "4":
                    self._appointment_menu()
                elif choice == "5":
                    self._prescription_menu()
                elif choice == "6":
                    self._billing_menu()
                elif choice == "7":
                    self._domain_demo()
                elif choice == "8":
                    self._reports_menu()
                elif choice == "9":
                    self._concurrency_menu()
                elif choice == "0":
                    print("Exiting SmartHospital...")
                    break
                else:
                    print("Invalid option.")
            except SmartHospitalError as err:
                print(f"[Domain Error] {err}")
            except ValueError as err:
                print(f"[Input Error] {err}")
            except Exception as err:
                print(f"[Unexpected Error] {err}")


def main() -> None:
    try:
        app = MainModule()
        app.run()
    finally:
        DBConnection.close_connection()


if __name__ == "__main__":
    main()
