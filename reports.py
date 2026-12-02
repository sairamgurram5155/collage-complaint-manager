"""Export reports and append-only plain-text audit trail."""
from pathlib import Path
from datetime import datetime
from .analytics import make_text_report, make_markdown_report

class ReportService:
    def __init__(self, manager, report_dir=None):
        self.manager = manager
        self.report_dir = Path(report_dir) if report_dir else Path(__file__).resolve().parent.parent / "reports"
        self.report_dir.mkdir(parents=True, exist_ok=True)

    def export_all(self):
        summary = self.manager.summary()
        warnings = self.manager.warnings()
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        md = self.report_dir / f"executive_summary_{stamp}.md"
        txt = self.report_dir / f"audit_report_{stamp}.txt"
        csv = self.report_dir / f"complaints_{stamp}.csv"
        md.write_text(make_markdown_report(summary, warnings), encoding="utf-8")
        txt.write_text(make_text_report(summary, warnings), encoding="utf-8")
        self.manager.storage.export_csv(self.manager.records, csv)
        return [md, txt, csv]

    def audit(self, action, complaint_id, detail=""):
        path = self.report_dir / "audit.log"
        with path.open("a", encoding="utf-8") as f:
            f.write(f"{datetime.now().isoformat(timespec='seconds')} | {action} | {complaint_id} | {detail}\\n")
