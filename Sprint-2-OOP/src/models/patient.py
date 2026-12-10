
from .person import Person


class Patient(Person):
    def __init__(self, patient_id, first_name, last_name, phone, email,
                 date_of_birth, gender, blood_group, registered_date):

        super().__init__(first_name, last_name, phone, email)

        self.patient_id = patient_id
        self.date_of_birth = date_of_birth
        self.gender = gender
        self.blood_group = blood_group
        self.registered_date = registered_date

    def display_details(self):
        print("Patient ID:", self.patient_id)
        super().display_details()
        print("Date of Birth:", self.date_of_birth)
        print("Gender:", self.gender)
        print("Blood Group:", self.blood_group)
        print("Registered Date:", self.registered_date)
