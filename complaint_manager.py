"""Business logic for complaint lifecycle, queries and warning indicators."""
from datetime import date, datetime
from .constants import FIELDS, STATUSES
from .validation import validate_new_complaint, validate_status, clean_text

class ComplaintManager:
    def __init__(self, storage):
        self.storage = storage
        self.records = storage.load()
        self.last_warning = getattr(storage, "last_warning", "")

    def _persist(self):
        self.storage.save(self.records)

    def next_id(self):
        nums = []
        for row in self.records:
            try:
                nums.append(int(row["complaint_id"].split("-")[1]))
            except (ValueError, IndexError, KeyError):
                continue
        return f"CMP-{max(nums, default=0)+1:06d}"

    def add(self, data):
        values = validate_new_complaint(data)
        now = datetime.now().isoformat(timespec="seconds")
        row = {key: "" for key in FIELDS}
        row.update(values)
        row.update({
            "complaint_id": self.next_id(), "status": "Pending",
            "created_at": now, "updated_at": now, "resolution_notes": ""
        })
        self.records.append(row)
        self._persist()
        return row

    def update_status(self, complaint_id, status, notes=""):
        status = validate_status(status)
        row = self.get(complaint_id)
        row["status"] = status
        row["updated_at"] = datetime.now().isoformat(timespec="seconds")
        row["resolution_notes"] = clean_text(notes, "Resolution notes", 0, 500) if notes.strip() else ""
        self._persist()
        return row

    def update(self, complaint_id, changes):
        row = self.get(complaint_id)
        allowed = {"student_name", "roll_number", "department", "category", "description", "priority", "deadline"}
        candidate = {k: row[k] for k in allowed}
        candidate.update({k: v for k, v in changes.items() if k in allowed and v not in (None, "")})
        validated = validate_new_complaint(candidate)
        row.update(validated)
        row["updated_at"] = datetime.now().isoformat(timespec="seconds")
        self._persist()
        return row

    def delete(self, complaint_id):
        row = self.get(complaint_id)
        self.records.remove(row)
        self._persist()

    def get(self, complaint_id):
        key = str(complaint_id).strip().upper()
        for row in self.records:
            if row["complaint_id"].upper() == key:
                return row
        raise KeyError(f"No complaint found with ID {key}.")

    def search(self, keyword="", category="All", status="All", priority="All"):
        keyword = str(keyword).strip().casefold()
        result = []
        for row in self.records:
            haystack = " ".join(row.values()).casefold()
            if keyword and keyword not in haystack:
                continue
            if category != "All" and row["category"] != category:
                continue
            if status != "All" and row["status"] != status:
                continue
            if priority != "All" and row["priority"] != priority:
                continue
            result.append(row)
        return sorted(result, key=lambda r: r["created_at"], reverse=True)

    def warnings(self, today=None):
        today = today or date.today()
        output = []
        for row in self.records:
            if row["status"] not in ("Resolved", "Rejected"):
                try:
                    due = date.fromisoformat(row["deadline"])
                    days = (due - today).days
                    if days < 0:
                        output.append({"type": "Overdue", "complaint_id": row["complaint_id"], "message": f"{row['complaint_id']} is {-days} day(s) overdue."})
                    elif days <= 2:
                        output.append({"type": "Due soon", "complaint_id": row["complaint_id"], "message": f"{row['complaint_id']} is due in {days} day(s)."})
                except ValueError:
                    output.append({"type": "Anomaly", "complaint_id": row["complaint_id"], "message": f"{row['complaint_id']} has an invalid deadline."})
            if row["priority"] == "Critical" and row["status"] not in ("Resolved", "Rejected"):
                output.append({"type": "Critical", "complaint_id": row["complaint_id"], "message": f"{row['complaint_id']} is a critical open complaint."})
        return output

    def summary(self):
        total = len(self.records)
        counts = {s: sum(r["status"] == s for r in self.records) for s in STATUSES}
        resolved_days = []
        for row in self.records:
            if row["status"] == "Resolved":
                try:
                    start = datetime.fromisoformat(row["created_at"])
                    end = datetime.fromisoformat(row["updated_at"])
                    resolved_days.append(max(0, (end-start).total_seconds()/86400))
                except ValueError:
                    pass
        categories = {}
        for row in self.records:
            categories[row["category"]] = categories.get(row["category"], 0) + 1
        return {
            "total": total, "status_counts": counts,
            "resolution_rate": round(counts["Resolved"] / total * 100, 1) if total else 0.0,
            "average_resolution_days": round(sum(resolved_days)/len(resolved_days), 2) if resolved_days else 0.0,
            "category_counts": dict(sorted(categories.items(), key=lambda x: (-x[1], x[0]))),
            "open": counts["Pending"] + counts["In Progress"],
            "warnings": len(self.warnings())
        }

    def import_records(self, rows, replace=False):
        accepted, errors = [], []
        existing = {r["complaint_id"] for r in self.records}
        for index, row in enumerate(rows, start=2):
            try:
                cid = str(row.get("complaint_id", "")).strip().upper()
                if not cid or cid in existing:
                    raise ValueError("Missing or duplicate complaint ID.")
                # Validate domain fields and required dates.
                data = validate_new_complaint({
                    "student_name": row.get("student_name", ""),
                    "roll_number": row.get("roll_number", ""),
                    "department": row.get("department", ""),
                    "category": row.get("category", ""),
                    "description": row.get("description", ""),
                    "priority": row.get("priority", "Medium"),
                    "deadline": row.get("deadline", "")
                })
                status = validate_status(row.get("status", "Pending"))
                from datetime import datetime
                created = str(row.get("created_at") or datetime.now().isoformat(timespec="seconds"))
                updated = str(row.get("updated_at") or created)
                record = {k: str(row.get(k, "")) for k in FIELDS}
                record.update(data)
                record.update({"complaint_id": cid, "status": status, "created_at": created,
                               "updated_at": updated, "resolution_notes": str(row.get("resolution_notes", ""))[:500]})
                accepted.append(record)
                existing.add(cid)
            except Exception as exc:
                errors.append(f"Row {index}: {exc}")
        self.records = ([] if replace else self.records) + accepted
        self._persist()
        return accepted, errors
