"""Forty valid demo records covering categories, statuses and edge-friendly values."""
from datetime import date, timedelta, datetime
from .constants import CATEGORIES, PRIORITIES, STATUSES

NAMES = ["Aarav Sharma","Diya Reddy","Arjun Kumar","Meera Patel","Ishaan Rao","Ananya Das","Rohan Verma","Sana Khan","Kiran Naidu","Priya Singh"]
DEPTS = ["CSE","AIDS","ECE","EEE","Mechanical","Civil"]
ISSUES = [
    "Projector is not working in the assigned classroom.",
    "Laboratory computers need maintenance before the next practical session.",
    "Hostel washroom cleaning schedule is not being followed.",
    "Canteen drinking water facility requires attention.",
    "College bus route timing is inconsistent during morning hours.",
    "Classroom fans and lights need repair.",
    "Request for clarification about an academic timetable entry.",
    "Campus walkway requires maintenance for safe access.",
    "Library seating area needs additional lighting.",
    "Laboratory equipment calibration is overdue."
]

def seed_if_empty(manager):
    if manager.records:
        return 0
    now = datetime.now()
    for i in range(40):
        created = now - timedelta(days=(i % 24) + 1, hours=i % 8)
        status = STATUSES[i % len(STATUSES)]
        priority = PRIORITIES[i % len(PRIORITIES)]
        deadline = date.today() + timedelta(days=((i % 15) - 7))
        row = {
            "complaint_id": f"CMP-{i+1:06d}",
            "student_name": NAMES[i % len(NAMES)],
            "roll_number": f"26MVADSR{i+1:04d}",
            "department": DEPTS[i % len(DEPTS)],
            "category": CATEGORIES[i % len(CATEGORIES)],
            "description": ISSUES[i % len(ISSUES)],
            "priority": priority,
            "status": status,
            "created_at": created.isoformat(timespec="seconds"),
            "deadline": deadline.isoformat(),
            "updated_at": (created + timedelta(days=1 if status == "Resolved" else 0)).isoformat(timespec="seconds"),
            "resolution_notes": "Issue addressed by the concerned team." if status == "Resolved" else ""
        }
        manager.records.append(row)
    manager._persist()
    return 40
