
class Clinic:
    def __init__(self, clinic_id, clinic_name, city, contact_number):
        self.clinic_id = clinic_id
        self.clinic_name = clinic_name
        self.city = city
        self.contact_number = contact_number

    def display_details(self):
        print("Clinic ID:", self.clinic_id)
        print("Clinic Name:", self.clinic_name)
        print("City:", self.city)
        print("Contact Number:", self.contact_number)
