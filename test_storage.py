import tempfile, unittest
from pathlib import Path
from modules.storage import Storage

class StorageTests(unittest.TestCase):
    def test_missing_file_initializes(self):
        with tempfile.TemporaryDirectory() as d:
            s=Storage(d); self.assertEqual(s.load(),[]); self.assertTrue(Path(d,"complaints.json").exists())
    def test_corrupt_json_recovers(self):
        with tempfile.TemporaryDirectory() as d:
            s=Storage(d); s.json_path.write_text("{broken",encoding="utf-8")
            self.assertEqual(s.load(),[])
            self.assertTrue(s.json_path.with_suffix(".corrupt.json").exists())

if __name__ == "__main__": unittest.main()
