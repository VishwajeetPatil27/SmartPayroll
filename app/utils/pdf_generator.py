from __future__ import annotations

from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def generate_salary_slip(output_dir: Path, payload: dict) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    filename = f"slip_{payload['employee_id']}_{payload['month']}.pdf"
    filepath = output_dir / filename

    c = canvas.Canvas(str(filepath), pagesize=A4)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(60, 800, "Salary Slip")

    c.setFont("Helvetica", 11)
    y = 760
    for key in ["employee_name", "month", "present_days", "leave_days", "overtime_hours", "total_salary"]:
        c.drawString(60, y, f"{key.replace('_', ' ').title()}: {payload.get(key, '')}")
        y -= 22

    c.save()
    return filepath
