import unittest
from modules.validation import validate_new_complaint, validate_roll
from datetime import date, timedelta

class ValidationTests(unittest.TestCase):
    def valid(self):
        return {"student_name":"Test Student","roll_number":"26MVADSR0001","department":"AIDS",
                "category":"Academic","description":"A sufficiently detailed complaint.","priority":"Medium",
                "deadline":(date.today()+timedelta(days=5)).isoformat()}
    def test_valid_record(self): self.assertEqual(validate_new_complaint(self.valid())["category"],"Academic")
    def test_blank_name_rejected(self):
        d=self.valid(); d["student_name"]=" "
        with self.assertRaises(ValueError): validate_new_complaint(d)
    def test_bad_roll_rejected(self):
        with self.assertRaises(ValueError): validate_roll("!")
    def test_bad_date_rejected(self):
        d=self.valid(); d["deadline"]="31-12-2026"
        with self.assertRaises(ValueError): validate_new_complaint(d)
    def test_description_limit(self):
        d=self.valid(); d["description"]="x"*1001
        with self.assertRaises(ValueError): validate_new_complaint(d)

if __name__ == "__main__": unittest.main()
