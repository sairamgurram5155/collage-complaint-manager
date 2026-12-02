"""Fault-tolerant local JSON and CSV persistence using the standard library."""
import csv, json, os, tempfile
from pathlib import Path
from .constants import FIELDS

class Storage:
    def __init__(self, data_dir=None):
        base = Path(data_dir) if data_dir else Path(__file__).resolve().parent.parent / "data"
        self.data_dir = base
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.json_path = self.data_dir / "complaints.json"
        self.csv_path = self.data_dir / "complaints.csv"
        if not self.json_path.exists():
            self.save([])

    def load(self):
        try:
            with self.json_path.open("r", encoding="utf-8") as f:
                records = json.load(f)
            if not isinstance(records, list):
                raise ValueError("Storage root must be a list.")
            valid = []
            for row in records:
                if isinstance(row, dict) and all(k in row for k in FIELDS):
                    valid.append({k: str(row.get(k, "")) for k in FIELDS})
            return valid
        except FileNotFoundError:
            self.save([])
            return []
        except (json.JSONDecodeError, UnicodeDecodeError, ValueError, OSError) as exc:
            backup = self.json_path.with_suffix(".corrupt.json")
            try:
                if self.json_path.exists():
                    backup.write_bytes(self.json_path.read_bytes())
            except OSError:
                pass
            self.save([])
            self.last_warning = f"Storage was unreadable and has been reset. Backup: {backup.name}. Details: {exc}"
            return []

    def save(self, records):
        payload = json.dumps(records, indent=2, ensure_ascii=False)
        fd, temp_name = tempfile.mkstemp(prefix="complaints_", suffix=".tmp", dir=self.data_dir)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(payload)
                f.flush()
                os.fsync(f.fileno())
            os.replace(temp_name, self.json_path)
        finally:
            if os.path.exists(temp_name):
                os.unlink(temp_name)
        self.export_csv(records)

    def export_csv(self, records, path=None):
        target = Path(path) if path else self.csv_path
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(records)

    def import_csv(self, path):
        rows, errors = [], []
        try:
            with open(path, "r", newline="", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                missing = set(FIELDS) - set(reader.fieldnames or [])
                if missing:
                    return [], [f"CSV is missing columns: {', '.join(sorted(missing))}"]
                for line_no, row in enumerate(reader, start=2):
                    try:
                        rows.append({k: str(row.get(k, "") or "").strip() for k in FIELDS})
                    except Exception as exc:
                        errors.append(f"Row {line_no}: {exc}")
        except (OSError, csv.Error, UnicodeDecodeError) as exc:
            errors.append(f"Could not read CSV: {exc}")
        return rows, errors
