"""College Complaint Manager - application entry point."""
import argparse
from modules.storage import Storage
from modules.complaint_manager import ComplaintManager
from modules.seed import seed_if_empty
from modules.terminal import run_terminal
from modules.gui import run_gui

def main():
    parser = argparse.ArgumentParser(description="College Complaint Manager")
    parser.add_argument("--terminal", action="store_true", help="Launch the terminal interface")
    parser.add_argument("--seed", action="store_true", help="Create the 40-record demo dataset if storage is empty")
    args = parser.parse_args()
    storage = Storage()
    manager = ComplaintManager(storage)
    if args.seed:
        seed_if_empty(manager)
    if args.terminal:
        run_terminal(manager)
    else:
        try:
            run_gui(manager)
        except Exception as exc:
            print(f"GUI could not start ({exc}). Starting terminal mode instead.")
            run_terminal(manager)

if __name__ == "__main__":
    main()
