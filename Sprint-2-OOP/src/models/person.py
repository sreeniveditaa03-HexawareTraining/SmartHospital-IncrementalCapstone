
class Person:
    def __init__(self, first_name, last_name, phone, email):
        self.first_name = first_name
        self.last_name = last_name
        self.phone = phone
        self.email = email

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    def display_details(self):
        print("Name:", self.get_full_name())
        print("Phone:", self.phone)
        print("Email:", self.email)
