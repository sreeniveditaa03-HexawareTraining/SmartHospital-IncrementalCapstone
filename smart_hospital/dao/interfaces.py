"""Service abstract base classes (contracts) for SmartHospital."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime


class IPatientService(ABC):
    @abstractmethod
    def get_patient_by_id(self, patient_id: int) -> dict: ...

    @abstractmethod
    def get_all_patients(self) -> list[dict]: ...

    @abstractmethod
    def add_patient(self, patient_data: dict) -> int: ...

    @abstractmethod
    def update_patient(self, patient_data: dict) -> bool: ...

    @abstractmethod
    def delete_patient(self, patient_id: int) -> bool: ...


class IDoctorService(ABC):
    @abstractmethod
    def get_doctor_by_id(self, doctor_id: int) -> dict: ...

    @abstractmethod
    def get_all_doctors(self) -> list[dict]: ...

    @abstractmethod
    def add_doctor(self, doctor_data: dict) -> int: ...

    @abstractmethod
    def update_doctor(self, doctor_data: dict) -> bool: ...

    @abstractmethod
    def delete_doctor(self, doctor_id: int) -> bool: ...


class IClinicService(ABC):
    @abstractmethod
    def get_clinic_by_id(self, clinic_id: int) -> dict: ...

    @abstractmethod
    def get_all_clinics(self) -> list[dict]: ...

    @abstractmethod
    def add_clinic(self, clinic_data: dict) -> int: ...

    @abstractmethod
    def update_clinic(self, clinic_data: dict) -> bool: ...

    @abstractmethod
    def delete_clinic(self, clinic_id: int) -> bool: ...

    @abstractmethod
    def assign_appointment(self, clinic_id: int, appointment_data: dict) -> int: ...


class IAppointmentService(ABC):
    @abstractmethod
    def get_appointment_by_id(self, appointment_id: int) -> dict: ...

    @abstractmethod
    def get_all_appointments(self) -> list[dict]: ...

    @abstractmethod
    def add_appointment(self, appointment_data: dict) -> int: ...

    @abstractmethod
    def update_appointment(self, appointment_data: dict) -> bool: ...

    @abstractmethod
    def delete_appointment(self, appointment_id: int) -> bool: ...

    @abstractmethod
    def book_appointment(self, appointment_data: dict) -> int: ...

    @abstractmethod
    def confirm_appointment(self, appointment_id: int) -> bool: ...

    @abstractmethod
    def cancel_appointment(self, appointment_id: int) -> bool: ...

    @abstractmethod
    def reschedule_appointment(self, appointment_id: int, new_slot: datetime) -> bool: ...


class IPrescriptionService(ABC):
    @abstractmethod
    def get_prescription_by_id(self, prescription_id: int) -> dict: ...

    @abstractmethod
    def get_all_prescriptions(self) -> list[dict]: ...

    @abstractmethod
    def add_prescription(self, prescription_data: dict) -> int: ...

    @abstractmethod
    def update_prescription(self, prescription_data: dict) -> bool: ...

    @abstractmethod
    def delete_prescription(self, prescription_id: int) -> bool: ...


class IBillingService(ABC):
    @abstractmethod
    def get_billing_by_id(self, billing_id: int) -> dict: ...

    @abstractmethod
    def get_all_billings(self) -> list[dict]: ...

    @abstractmethod
    def add_billing(self, billing_data: dict) -> int: ...

    @abstractmethod
    def update_billing(self, billing_data: dict) -> bool: ...

    @abstractmethod
    def delete_billing(self, billing_id: int) -> bool: ...

    @abstractmethod
    def generate_bill(self, appointment_id: int, amount: float, payment_status: str = "PENDING") -> int: ...
