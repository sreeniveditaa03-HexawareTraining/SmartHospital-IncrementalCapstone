"""Custom domain exceptions for SmartHospital."""


class SmartHospitalError(Exception):
    """Base exception for SmartHospital domain and data errors."""


class InvalidPatientDataError(SmartHospitalError):
    """Raised when patient data or contact details are invalid."""


class DoctorUnavailableError(SmartHospitalError):
    """Raised when a requested doctor slot is unavailable."""


class AppointmentConflictError(SmartHospitalError):
    """Raised when an appointment overlaps for the same doctor or patient."""


class PrescriptionValidationError(SmartHospitalError):
    """Raised when prescription dosage or duration is invalid."""


class BillingError(SmartHospitalError):
    """Raised when billing amount or referenced appointment is invalid."""


class PatientNotFoundError(SmartHospitalError):
    """Raised when a requested patient record does not exist."""


class ClinicCapacityError(SmartHospitalError):
    """Raised when a clinic exceeds its configured daily appointment capacity."""
