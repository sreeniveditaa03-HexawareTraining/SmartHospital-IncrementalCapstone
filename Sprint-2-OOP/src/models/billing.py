
class Billing:
    def __init__(self, bill_id, appointment_id, amount,
                 payment_status, bill_date):

        self.bill_id = bill_id
        self.appointment_id = appointment_id
        self.amount = amount
        self.payment_status = payment_status
        self.bill_date = bill_date

    def calculate_total(self):
        return self.amount

    def process_payment(self):
        if self.payment_status == "Paid":
            print("Payment already completed.")
        else:
            self.payment_status = "Paid"
            print("Payment successful!")

    def display_details(self):
        print("Bill ID:", self.bill_id)
        print("Appointment ID:", self.appointment_id)
        print("Amount:", self.amount)
        print("Payment Status:", self.payment_status)
        print("Bill Date:", self.bill_date)
