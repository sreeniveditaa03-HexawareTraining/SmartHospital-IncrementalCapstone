
from models.patient import Patient
from models.doctor import Doctor
from models.clinic import Clinic
from models.appointment import Appointment
from models.prescription import Prescription
from models.billing import Billing


# Create Patient
patient = Patient(
    1, "Arun", "Kumar", "9876543210",
    "arun@email.com", "1990-04-12",
    "Male", "O+", "2026-01-01"
)

# Create Doctor
doctor = Doctor(
    1, "Suresh", "Raman", "9876543211",
    "doctor@email.com", "Cardiology",
    2, 800, 15
)

# Create Clinic
clinic = Clinic(
    1, "Meridian Central Hospital",
    "Chennai", "044-40010001"
)

# Create Appointment
appointment = Appointment(
    1, 1, 1, "2026-01-01 09:00",
    "Scheduled", "Regular checkup"
)

# Create Prescription
prescription = Prescription(
    1, 1, "Paracetamol",
    "500mg twice daily", 5
)

# Create Billing
billing = Billing(
    1, 1, 800, "Pending", "2026-01-01"
)


# Display all details
print("\n========== PATIENT DETAILS ==========")
patient.display_details()

print("\n========== DOCTOR DETAILS ==========")
doctor.display_details()

print("\n========== CLINIC DETAILS ==========")
clinic.display_details()

print("\n========== APPOINTMENT DETAILS ==========")
appointment.display_details()

print("\n========== PRESCRIPTION DETAILS ==========")
prescription.display_details()

print("\n========== BILLING DETAILS ==========")
billing.display_details()


# Update appointment
print("\n========== UPDATE APPOINTMENT ==========")
appointment.update_status("Completed")
appointment.display_details()


# Process payment
print("\n========== PROCESS PAYMENT ==========")
billing.process_payment()
billing.display_details()


# Demonstrate polymorphism
print("\n========== POLYMORPHISM ==========")

entities = [
    patient, doctor, clinic,
    appointment, prescription, billing
]

for entity in entities:
    print("\n", type(entity).__name__)
    entity.display_details()


print("\nSmartHospital OOP execution completed successfully!")
