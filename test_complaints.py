import tempfile, unittest
from datetime import date, timedelta
from modules.storage import Storage
from modules.complaint_manager import ComplaintManager

class ComplaintTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.manager=ComplaintManager(Storage(self.tmp.name))
        self.data={"student_name":"Test Student","roll_number":"26MVADSR0001","department":"AIDS",
                   "category":"Academic","description":"A sufficiently detailed complaint.","priority":"High",
                   "deadline":(date.today()+timedelta(days=3)).isoformat()}
    def tearDown(self): self.tmp.cleanup()
    def test_add_and_persist(self):
        row=self.manager.add(self.data)
        self.assertEqual(row["complaint_id"],"CMP-000001")
        self.assertEqual(len(ComplaintManager(Storage(self.tmp.name)).records),1)
    def test_status_update(self):
        row=self.manager.add(self.data); self.manager.update_status(row["complaint_id"],"Resolved","Fixed")
        self.assertEqual(self.manager.get(row["complaint_id"])["status"],"Resolved")
    def test_search(self):
        self.manager.add(self.data)
        self.assertEqual(len(self.manager.search(keyword="test")),1)
    def test_delete(self):
        row=self.manager.add(self.data); self.manager.delete(row["complaint_id"])
        self.assertEqual(len(self.manager.records),0)

if __name__ == "__main__": unittest.main()
