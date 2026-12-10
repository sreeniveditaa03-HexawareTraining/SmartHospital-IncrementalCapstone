
class Prescription:
    def __init__(self, prescription_id, appointment_id, medicine_name,
                 dosage, duration_days):

        self.prescription_id = prescription_id
        self.appointment_id = appointment_id
        self.medicine_name = medicine_name
        self.dosage = dosage
        self.duration_days = duration_days

    def display_details(self):
        print("Prescription ID:", self.prescription_id)
        print("Appointment ID:", self.appointment_id)
        print("Medicine:", self.medicine_name)
        print("Dosage:", self.dosage)
        print("Duration:", self.duration_days, "days")
