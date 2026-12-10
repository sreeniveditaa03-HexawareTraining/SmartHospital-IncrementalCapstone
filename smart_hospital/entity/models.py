"""Domain entity classes for SmartHospital (no direct DB access)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal
import re

from smart_hospital.exception.errors import (
    InvalidPatientDataError,
    PrescriptionValidationError,
    SmartHospitalError,
    BillingError,
)


@dataclass(frozen=True)
class Money:
    """Immutable value object representing a currency amount."""

    amount: Decimal
    currency: str = "INR"

    def __post_init__(self) -> None:
        val = Decimal(str(self.amount))
        if val < Decimal("0.00"):
            raise ValueError("Money amount cannot be negative.")
        object.__setattr__(self, "amount", val.quantize(Decimal("0.01")))


class Person(ABC):
    """Abstract base class for persons in SmartHospital."""

    _PHONE_PATTERN = re.compile(r"^\+?[0-9\-\s]{7,20}$")

    def __init__(
        self,
        person_id: int = 0,
        first_name: str = "Unknown",
        last_name: str = "User",
        phone: str = "0000000000",
    ) -> None:
        self._person_id = person_id
        self._first_name = ""
        self._last_name = ""
        self._phone = ""
        self.first_name = first_name
        self.last_name = last_name
        self.phone = phone

    @property
    def person_id(self) -> int:
        return self._person_id

    @person_id.setter
    def person_id(self, value: int) -> None:
        self._person_id = value

    @property
    def first_name(self) -> str:
        return self._first_name

    @first_name.setter
    def first_name(self, value: str) -> None:
        if not value or not value.strip():
            raise InvalidPatientDataError("First name cannot be blank.")
        self._first_name = value.strip()

    @property
    def last_name(self) -> str:
        return self._last_name

    @last_name.setter
    def last_name(self, value: str) -> None:
        if not value or not value.strip():
            raise InvalidPatientDataError("Last name cannot be blank.")
        self._last_name = value.strip()

    @property
    def phone(self) -> str:
        return self._phone

    @phone.setter
    def phone(self, value: str) -> None:
        cleaned = (value or "").strip()
        if not self._PHONE_PATTERN.match(cleaned):
            raise InvalidPatientDataError("Phone must contain valid numeric contact digits.")
        self._phone = cleaned

    def get_full_name(self) -> str:
        return f"{self._first_name} {self._last_name}".strip()

    def validate_contact_info(self) -> bool:
        return bool(self._first_name and self._last_name and self._PHONE_PATTERN.match(self._phone))

    @abstractmethod
    def describe_role(self) -> str:
        """Polymorphic role description."""


class Patient(Person):
    """Patient entity extending Person."""

    _EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(
        self,
        patient_id: int = 0,
        first_name: str = "Guest",
        last_name: str = "Patient",
        date_of_birth: date | None = None,
        gender: str = "Other",
        phone: str = "9000000000",
        email: str = "guest@example.com",
        blood_group: str = "O+",
        registered_date: date | None = None,
    ) -> None:
        super().__init__(patient_id, first_name, last_name, phone)
        self._patient_id = patient_id
        self._date_of_birth = date(2000, 1, 1)
        self._gender = gender
        self._email = ""
        self._blood_group = blood_group
        self._registered_date = registered_date or date.today()
        self._visit_history: list[Appointment] = []

        if date_of_birth is not None:
            self.date_of_birth = date_of_birth
        self.email = email

    @property
    def patient_id(self) -> int:
        return self._patient_id

    @patient_id.setter
    def patient_id(self, value: int) -> None:
        self._patient_id = value
        self._person_id = value

    @property
    def date_of_birth(self) -> date:
        return self._date_of_birth

    @date_of_birth.setter
    def date_of_birth(self, value: date) -> None:
        if not isinstance(value, date) or value > date.today():
            raise InvalidPatientDataError("Date of birth cannot be in the future.")
        self._date_of_birth = value

    @property
    def gender(self) -> str:
        return self._gender

    @gender.setter
    def gender(self, value: str) -> None:
        self._gender = value

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        cleaned = (value or "").strip()
        if not self._EMAIL_PATTERN.match(cleaned):
            raise InvalidPatientDataError("Malformed email address.")
        self._email = cleaned

    @property
    def blood_group(self) -> str:
        return self._blood_group

    @blood_group.setter
    def blood_group(self, value: str) -> None:
        self._blood_group = value

    @property
    def registered_date(self) -> date:
        return self._registered_date

    @property
    def visit_history(self) -> list[Appointment]:
        return list(self._visit_history)

    def register_patient(self, existing_emails: set[str] | None = None) -> dict:
        if not self.validate_contact_info():
            raise InvalidPatientDataError("Invalid patient contact information.")
        if existing_emails and self._email.lower() in {e.lower() for e in existing_emails}:
            raise InvalidPatientDataError(f"Patient email already registered: {self._email}")
        return {
            "first_name": self._first_name,
            "last_name": self._last_name,
            "date_of_birth": self._date_of_birth,
            "gender": self._gender,
            "phone": self._phone,
            "email": self._email,
            "blood_group": self._blood_group,
            "registered_date": self._registered_date,
        }

    def get_age(self) -> int:
        today = date.today()
        return (
            today.year
            - self._date_of_birth.year
            - ((today.month, today.day) < (self._date_of_birth.month, self._date_of_birth.day))
        )

    def add_visit(self, appointment: Appointment) -> None:
        self._visit_history.append(appointment)

    def describe_role(self) -> str:
        return f"Patient #{self._patient_id}: {self.get_full_name()} (Age {self.get_age()})"


class Doctor(Person):
    """Doctor entity extending Person."""

    def __init__(
        self,
        doctor_id: int = 0,
        first_name: str = "Dr.",
        last_name: str = "Specialist",
        specialization: str = "General Medicine",
        clinic_id: int = 1,
        consultation_fee: Decimal | float = Decimal("500.00"),
        years_of_experience: int = 1,
        phone: str = "9000000001",
    ) -> None:
        super().__init__(doctor_id, first_name, last_name, phone)
        self._doctor_id = doctor_id
        self._specialization = specialization
        self._clinic_id = clinic_id
        self._consultation_fee = Decimal("0.00")
        self._years_of_experience = years_of_experience
        self._schedule: list[Appointment] = []
        self.consultation_fee = consultation_fee

    @property
    def doctor_id(self) -> int:
        return self._doctor_id

    @doctor_id.setter
    def doctor_id(self, value: int) -> None:
        self._doctor_id = value
        self._person_id = value

    @property
    def specialization(self) -> str:
        return self._specialization

    @specialization.setter
    def specialization(self, value: str) -> None:
        self._specialization = value

    @property
    def clinic_id(self) -> int:
        return self._clinic_id

    @clinic_id.setter
    def clinic_id(self, value: int) -> None:
        self._clinic_id = value

    @property
    def consultation_fee(self) -> Decimal:
        return self._consultation_fee

    @consultation_fee.setter
    def consultation_fee(self, value: Decimal | float) -> None:
        fee = Decimal(str(value))
        if fee < Decimal("0.00"):
            raise ValueError("Consultation fee cannot be negative.")
        self._consultation_fee = fee.quantize(Decimal("0.01"))

    @property
    def years_of_experience(self) -> int:
        return self._years_of_experience

    @years_of_experience.setter
    def years_of_experience(self, value: int) -> None:
        self._years_of_experience = max(0, int(value))

    @property
    def schedule(self) -> list[Appointment]:
        return list(self._schedule)

    def is_available(self, slot: datetime) -> bool:
        for appt in self._schedule:
            if appt.status != "CANCELLED" and appt.appointment_date == slot:
                return False
        return True

    def add_to_schedule(self, appointment: Appointment) -> None:
        if not self.is_available(appointment.appointment_date):
            raise SmartHospitalError("Doctor already has an appointment at this slot.")
        self._schedule.append(appointment)

    def calculate_weekly_load(self) -> int:
        cutoff = datetime.now() - timedelta(days=7)
        return sum(
            1 for appt in self._schedule if appt.status != "CANCELLED" and appt.appointment_date >= cutoff
        )

    def describe_role(self) -> str:
        return f"Doctor #{self._doctor_id}: {self.get_full_name()} [{self._specialization}]"


class Clinic:
    """Clinic entity holding registered doctors."""

    def __init__(
        self,
        clinic_id: int = 0,
        clinic_name: str = "Meridian Clinic",
        city: str = "Chennai",
        contact_number: str = "044-00000000",
        daily_capacity: int = 50,
    ) -> None:
        self._clinic_id = clinic_id
        self._clinic_name = clinic_name
        self._city = city
        self._contact_number = contact_number
        self._daily_capacity = daily_capacity
        self._doctors: list[Doctor] = []

    @property
    def clinic_id(self) -> int:
        return self._clinic_id

    @clinic_id.setter
    def clinic_id(self, value: int) -> None:
        self._clinic_id = value

    @property
    def clinic_name(self) -> str:
        return self._clinic_name

    @clinic_name.setter
    def clinic_name(self, value: str) -> None:
        self._clinic_name = value

    @property
    def city(self) -> str:
        return self._city

    @city.setter
    def city(self, value: str) -> None:
        self._city = value

    @property
    def contact_number(self) -> str:
        return self._contact_number

    @contact_number.setter
    def contact_number(self, value: str) -> None:
        self._contact_number = value

    @property
    def daily_capacity(self) -> int:
        return self._daily_capacity

    @property
    def doctors(self) -> list[Doctor]:
        return list(self._doctors)

    def add_doctor(self, doctor: Doctor) -> None:
        doctor.clinic_id = self._clinic_id
        self._doctors.append(doctor)

    def find_doctors_by_specialization(self, specialization: str) -> list[Doctor]:
        return [
            d for d in self._doctors if d.specialization.lower() == specialization.strip().lower()
        ]

    def can_accept_appointments(self) -> bool:
        return len(self._doctors) >= 1


class Appointment:
    """Appointment entity linking Patient and Doctor."""

    def __init__(
        self,
        appointment_id: int = 0,
        patient: Patient | None = None,
        doctor: Doctor | None = None,
        appointment_date: datetime | None = None,
        status: str = "SCHEDULED",
        reason: str = "General Checkup",
    ) -> None:
        self._appointment_id = appointment_id
        self._patient = patient
        self._doctor = doctor
        self._appointment_date = appointment_date or datetime.now()
        self._status = status.upper()
        self._reason = reason

    @property
    def appointment_id(self) -> int:
        return self._appointment_id

    @appointment_id.setter
    def appointment_id(self, value: int) -> None:
        self._appointment_id = value

    @property
    def patient(self) -> Patient | None:
        return self._patient

    @patient.setter
    def patient(self, value: Patient | None) -> None:
        self._patient = value

    @property
    def doctor(self) -> Doctor | None:
        return self._doctor

    @doctor.setter
    def doctor(self, value: Doctor | None) -> None:
        self._doctor = value

    @property
    def appointment_date(self) -> datetime:
        return self._appointment_date

    @appointment_date.setter
    def appointment_date(self, value: datetime) -> None:
        self._appointment_date = value

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        self._status = value.upper()

    @property
    def reason(self) -> str:
        return self._reason

    @reason.setter
    def reason(self, value: str) -> None:
        self._reason = value

    def confirm(self) -> None:
        if self._appointment_date < datetime.now():
            raise SmartHospitalError("Cannot confirm an appointment in the past.")
        self._status = "CONFIRMED"

    def cancel(self) -> None:
        if self._status == "COMPLETED":
            raise SmartHospitalError("Cancelling an already-completed appointment is not allowed.")
        self._status = "CANCELLED"

    def reschedule(self, new_slot: datetime) -> None:
        if self._status == "COMPLETED":
            raise SmartHospitalError("Cannot reschedule a completed appointment.")
        self._appointment_date = new_slot
        self._status = "RESCHEDULED"


class Prescription:
    """Prescription entity linked to an Appointment."""

    def __init__(
        self,
        prescription_id: int = 0,
        appointment: Appointment | None = None,
        medicine_name: str = "",
        dosage: str = "",
        duration_days: int = 1,
    ) -> None:
        self._prescription_id = prescription_id
        self._appointment = appointment
        self._medicine_name = ""
        self._dosage = ""
        self._duration_days = 1
        self.medicine_name = medicine_name
        self.dosage = dosage
        self.duration_days = duration_days

    @property
    def prescription_id(self) -> int:
        return self._prescription_id

    @prescription_id.setter
    def prescription_id(self, value: int) -> None:
        self._prescription_id = value

    @property
    def appointment(self) -> Appointment | None:
        return self._appointment

    @appointment.setter
    def appointment(self, value: Appointment | None) -> None:
        self._appointment = value

    @property
    def medicine_name(self) -> str:
        return self._medicine_name

    @medicine_name.setter
    def medicine_name(self, value: str) -> None:
        self._medicine_name = (value or "").strip()

    @property
    def dosage(self) -> str:
        return self._dosage

    @dosage.setter
    def dosage(self, value: str) -> None:
        self._dosage = (value or "").strip()

    @property
    def duration_days(self) -> int:
        return self._duration_days

    @duration_days.setter
    def duration_days(self, value: int) -> None:
        if int(value) <= 0:
            raise PrescriptionValidationError("Duration days must be greater than zero.")
        self._duration_days = int(value)

    def validate_dosage(self) -> bool:
        if not self._medicine_name or not self._dosage or self._duration_days <= 0:
            raise PrescriptionValidationError("Invalid prescription medicine, dosage, or duration.")
        return True

    def check_interaction(self, active_prescriptions: list[Prescription]) -> list[str]:
        warnings: list[str] = []
        for item in active_prescriptions:
            if item.medicine_name.lower() == self._medicine_name.lower():
                warnings.append(f"Duplicate active medicine: {self._medicine_name}")
        return warnings

class Billing:
    """Billing entity linked to an appointment."""

    VALID_PAYMENT_STATUSES = {"PENDING", "PAID"}

    def __init__(
        self,
        billing_id: int = 0,
        appointment: Appointment | None = None,
        amount: Decimal | int | float = Decimal("0.00"),
        payment_status: str = "PENDING",
        bill_date: date | None = None,
    ) -> None:
        self._billing_id = billing_id
        self._appointment = appointment
        self._amount = Decimal("0.00")
        self._payment_status = "PENDING"
        self.amount = amount
        self.payment_status = payment_status
        self._bill_date = bill_date or date.today()

    @property
    def billing_id(self) -> int:
        return self._billing_id

    @property
    def appointment(self) -> Appointment | None:
        return self._appointment

    @property
    def amount(self) -> Decimal:
        return self._amount

    @amount.setter
    def amount(self, value: Decimal | int | float) -> None:
        amount = Decimal(str(value))
        if amount < Decimal("0.00"):
            raise BillingError("Billing amount cannot be negative.")
        self._amount = amount.quantize(Decimal("0.01"))

    @property
    def payment_status(self) -> str:
        return self._payment_status

    @payment_status.setter
    def payment_status(self, value: str) -> None:
        status = (value or "").strip().upper()
        if status not in self.VALID_PAYMENT_STATUSES:
            raise BillingError("Payment status must be PENDING or PAID.")
        self._payment_status = status

    @property
    def bill_date(self) -> date:
        return self._bill_date

    def calculate_total(self) -> Decimal:
        return self.amount

    def process_payment(self) -> bool:
        """Mark the bill paid; return False if it was already paid."""
        if self.payment_status == "PAID":
            return False
        self.payment_status = "PAID"
        return True


class MedicalRecord:
    """Medical record with 24-hour edit window and append-only audit trail."""

    def __init__(
        self,
        record_id: int = 0,
        patient: Patient | None = None,
        diagnosis: str = "",
        treatment_notes: str = "",
        created_at: datetime | None = None,
    ) -> None:
        self._record_id = record_id
        self._patient = patient
        self._diagnosis = diagnosis
        self._treatment_notes = treatment_notes
        self._created_at = created_at or datetime.now()
        self._audit_trail: list[str] = [f"[{self._created_at.isoformat()}] Initial: {treatment_notes}"]

    @property
    def record_id(self) -> int:
        return self._record_id

    @property
    def patient(self) -> Patient | None:
        return self._patient

    @property
    def diagnosis(self) -> str:
        return self._diagnosis

    @property
    def treatment_notes(self) -> str:
        return self._treatment_notes

    @treatment_notes.setter
    def treatment_notes(self, value: str) -> None:
        if datetime.now() - self._created_at > timedelta(hours=24):
            raise SmartHospitalError("Treatment notes cannot be edited after 24 hours; append instead.")
        self._treatment_notes = value
        self._audit_trail.append(f"[{datetime.now().isoformat()}] Edited: {value}")

    def add_entry(self, note: str) -> None:
        self._treatment_notes = f"{self._treatment_notes}\n[Appended] {note}".strip()
        self._audit_trail.append(f"[{datetime.now().isoformat()}] Appended: {note}")

    def audit_trail(self) -> list[str]:
        return list(self._audit_trail)
