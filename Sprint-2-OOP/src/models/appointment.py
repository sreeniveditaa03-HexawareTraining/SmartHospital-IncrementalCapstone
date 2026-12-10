
class Appointment:
    def __init__(self, appointment_id, patient_id, doctor_id,
                 appointment_date, status, reason):

        self.appointment_id = appointment_id
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.appointment_date = appointment_date
        self.status = status
        self.reason = reason

    def display_details(self):
        print("Appointment ID:", self.appointment_id)
        print("Patient ID:", self.patient_id)
        print("Doctor ID:", self.doctor_id)
        print("Appointment Date:", self.appointment_date)
        print("Status:", self.status)
        print("Reason:", self.reason)

    def update_status(self, new_status):
        self.status = new_status
        print("Appointment status updated successfully!")
