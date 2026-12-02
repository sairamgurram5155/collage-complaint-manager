"""Human-readable analytics helpers."""
def make_text_report(summary, warnings):
    lines = [
        "COLLEGE COMPLAINT MANAGER - EXECUTIVE SUMMARY",
        "=" * 52, f"Generated: {__import__('datetime').datetime.now():%Y-%m-%d %H:%M:%S}",
        f"Total complaints: {summary['total']}",
        f"Open complaints: {summary['open']}",
        f"Resolution rate: {summary['resolution_rate']}%",
        f"Average resolution time: {summary['average_resolution_days']} day(s)",
        "", "STATUS BREAKDOWN"
    ]
    lines += [f"  {k:<14} {v}" for k, v in summary["status_counts"].items()]
    lines += ["", "CATEGORY BREAKDOWN"]
    lines += [f"  {k:<20} {v}" for k, v in summary["category_counts"].items()]
    lines += ["", "WARNING FLAGS"]
    lines += [f"  [{w['type']}] {w['message']}" for w in warnings] or ["  No active warnings."]
    return "\n".join(lines) + "\n"

def make_markdown_report(summary, warnings):
    lines = ["# College Complaint Manager — Executive Summary", "",
             f"- **Generated:** {__import__('datetime').datetime.now():%Y-%m-%d %H:%M:%S}",
             f"- **Total complaints:** {summary['total']}",
             f"- **Open complaints:** {summary['open']}",
             f"- **Resolution rate:** {summary['resolution_rate']}%",
             f"- **Average resolution time:** {summary['average_resolution_days']} day(s)", "",
             "## Status breakdown", "", "| Status | Count |", "|---|---:|"]
    lines += [f"| {k} | {v} |" for k, v in summary["status_counts"].items()]
    lines += ["", "## Category breakdown", "", "| Category | Count |", "|---|---:|"]
    lines += [f"| {k} | {v} |" for k, v in summary["category_counts"].items()]
    lines += ["", "## Active warning flags", ""]
    lines += [f"- **{w['type']}** — {w['message']}" for w in warnings] or ["- No active warnings."]
    return "\n".join(lines) + "\n"
