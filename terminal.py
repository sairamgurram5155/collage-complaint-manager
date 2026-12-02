"""Menu-driven ANSI terminal interface with defensive prompts and pagination."""
import os, sys
from datetime import date, timedelta
from .constants import CATEGORIES, PRIORITIES, STATUSES
from .reports import ReportService

RESET = "\033[0m"; CYAN = "\033[96m"; GREEN = "\033[92m"; YELLOW = "\033[93m"; RED = "\033[91m"; BOLD = "\033[1m"

def ask(label, default=""):
    value = input(f"{CYAN}{label}{RESET}" + (f" [{default}]" if default else "") + ": ").strip()
    return value or default

def choose(label, choices):
    while True:
        print(label)
        for i, item in enumerate(choices, 1): print(f"  {i}. {item}")
        value = ask("Choose number")
        try:
            index = int(value)
            if 1 <= index <= len(choices): return choices[index-1]
        except ValueError: pass
        print(RED + "Please enter a valid menu number." + RESET)

def show(rows):
    if not rows:
        print("No matching complaints.")
        return
    headers = ["ID","Student","Category","Priority","Status","Deadline"]
    widths = [13,18,17,9,13,10]
    print(" | ".join(h.ljust(w) for h,w in zip(headers,widths)))
    print("-+-".join("-"*w for w in widths))
    for r in rows:
        vals = [r["complaint_id"],r["student_name"],r["category"],r["priority"],r["status"],r["deadline"]]
        print(" | ".join(v[:w].ljust(w) for v,w in zip(vals,widths)))
    print(f"\nShowing {len(rows)} record(s).")

def run_terminal(manager):
    reports = ReportService(manager)
    while True:
        print(f"\n{BOLD}{CYAN}COLLEGE COMPLAINT MANAGER{RESET}")
        print("1. Register complaint  2. View/search complaints  3. Update status")
        print("4. Delete complaint    5. Executive summary      6. Export reports")
        print("7. Import CSV          8. Warning indicators      9. Exit")
        choice = ask("Select option")
        try:
            if choice == "1":
                from .validation import validate_new_complaint
                data = {
                    "student_name": ask("Student name"), "roll_number": ask("Roll number"),
                    "department": ask("Department"), "category": choose("Category", CATEGORIES),
                    "description": ask("Description"), "priority": choose("Priority", PRIORITIES),
                    "deadline": ask("Deadline (YYYY-MM-DD)", (date.today()+timedelta(days=7)).isoformat())
                }
                row = manager.add(data); reports.audit("CREATE",row["complaint_id"])
                print(GREEN+f"Created {row['complaint_id']}"+RESET)
            elif choice == "2":
                rows = manager.search(ask("Keyword (blank for all)"), choose("Category filter",["All"]+CATEGORIES),
                                      choose("Status filter",["All"]+STATUSES), choose("Priority filter",["All"]+PRIORITIES))
                show(rows)
            elif choice == "3":
                cid = ask("Complaint ID"); status = choose("New status", STATUSES); notes = ask("Resolution/update notes")
                manager.update_status(cid,status,notes); reports.audit("STATUS",cid,status)
                print(GREEN+"Status updated."+RESET)
            elif choice == "4":
                cid = ask("Complaint ID")
                if ask(f"Delete {cid}? Type YES to confirm") == "YES":
                    manager.delete(cid); reports.audit("DELETE",cid); print("Deleted.")
            elif choice == "5":
                s=manager.summary()
                print(f"\nTotal: {s['total']} | Open: {s['open']} | Resolution rate: {s['resolution_rate']}%")
                print(f"Average resolution time: {s['average_resolution_days']} day(s)")
                for k,v in s["status_counts"].items(): print(f"  {k}: {v}")
                print("\nCategory trends:")
                for k,v in s["category_counts"].items(): print(f"  {k}: {v}")
            elif choice == "6":
                for path in reports.export_all(): print(GREEN+f"Exported: {path}"+RESET)
            elif choice == "7":
                path=ask("CSV file path")
                rows, read_errors=manager.storage.import_csv(path)
                accepted, errors=manager.import_records(rows)
                print(f"Imported {len(accepted)} row(s); {len(read_errors)+len(errors)} error(s).")
                for e in (read_errors+errors): print(RED+e+RESET)
            elif choice == "8":
                warnings=manager.warnings()
                for w in warnings: print(YELLOW+f"[{w['type']}] {w['message']}"+RESET)
                if not warnings: print(GREEN+"No active warnings."+RESET)
            elif choice == "9":
                print("Thank you for using College Complaint Manager."); break
            else:
                print(RED+"Invalid option. Enter 1-9."+RESET)
        except (ValueError, KeyError, OSError) as exc:
            print(RED+f"Could not complete action: {exc}"+RESET)
