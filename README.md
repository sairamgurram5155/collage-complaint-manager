# College Complaint Manager — GreenFuture Hack Project #23

A beginner-friendly, offline Python application for registering, categorizing, tracking, searching, and reporting college complaints. It includes a modern Tkinter desktop GUI and a menu-driven ANSI terminal interface.

## Requirements
- Python 3.10 or newer
- Tkinter (included with most standard Python Windows installers)
- No third-party packages required

## Run in VS Code
1. Extract `College-Complaint-Manager.zip`.
2. Open the extracted `College-Complaint-Manager` folder in VS Code.
3. Open Terminal → New Terminal.
4. Check Python: `python --version`
5. Launch the desktop GUI: `python main.py`
6. Launch terminal mode: `python main.py --terminal`
7. Seed the 40-record demo dataset (only if JSON storage is empty): `python main.py --seed`

Windows virtual environment (optional):
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe main.py
```
Using the interpreter directly avoids PowerShell activation-policy issues.

## Features
- Complaint registration with strict field, roll-number, category, priority, and ISO date validation.
- Automatically generated IDs (`CMP-000001`).
- Status lifecycle: Pending, In Progress, Resolved, Rejected.
- JSON persistence with atomic writes and automatic CSV mirror.
- Recovery from missing/corrupt JSON (corrupt file is backed up as `.corrupt.json`).
- Keyword search and category/status/priority filters.
- Executive summary: totals, averages, resolution rate, status counts and category trends.
- Overdue, due-soon, critical and anomalous-deadline warning flags.
- Markdown executive summary, plain-text audit report, CSV report, and append-only audit log.
- Bulk CSV import with schema checks, duplicate detection and row-level error reporting.
- Tests for validation, business logic and storage recovery.

## CSV schema
`complaint_id, student_name, roll_number, department, category, description, priority, status, created_at, deadline, updated_at, resolution_notes`

## Test
```powershell
python -m unittest discover -s tests -v
```

## Data and privacy
All records are stored locally in `data/complaints.json` and `data/complaints.csv`. No network service or external account is used. Sample records are fictional demo data.
