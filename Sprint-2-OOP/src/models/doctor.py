
from .person import Person


class Doctor(Person):
    def __init__(self, doctor_id, first_name, last_name, phone, email,
                 specialization, clinic_id, consultation_fee,
                 years_of_experience):

        super().__init__(first_name, last_name, phone, email)

        self.doctor_id = doctor_id
        self.specialization = specialization
        self.clinic_id = clinic_id
        self.consultation_fee = consultation_fee
        self.years_of_experience = years_of_experience

    def display_details(self):
        print("Doctor ID:", self.doctor_id)
        super().display_details()
        print("Specialization:", self.specialization)
        print("Clinic ID:", self.clinic_id)
        print("Consultation Fee:", self.consultation_fee)
        print("Experience:", self.years_of_experience, "years")
