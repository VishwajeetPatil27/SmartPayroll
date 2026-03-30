from __future__ import annotations

import re
from dataclasses import dataclass
import calendar
from pathlib import Path

from pypdf import PdfReader


@dataclass(frozen=True)
class BiometricMonthlySummary:
    employee_code: str
    employee_name: str
    month: str  # YYYY-MM
    present_days: float
    absent_days: float
    total_work_duration_hours: float
    overtime_hours: float
    total_duration_plus_ot_hours: float
    average_working_hours: float
    late_days: int
    late_hours: float
    early_by_hours: float
    early_by_days: int
    early_going_hours: float
    early_going_days: int
    weekly_off: float
    holidays: float
    leaves_taken: float
    source_file: str


_MONTH_ABBR = {
    "jan": 1,
    "feb": 2,
    "mar": 3,
    "apr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "aug": 8,
    "sep": 9,
    "oct": 10,
    "nov": 11,
    "dec": 12,
}


def _hm_to_hours(token: str) -> float:
    token = token.strip()
    if not token or token == "00:00":
        return 0.0
    h_str, m_str = token.split(":")
    return float(int(h_str)) + float(int(m_str)) / 60.0


def _num(token: str) -> float:
    try:
        return float(token)
    except Exception:
        return 0.0


def _parse_month_anywhere(text: str) -> str | None:
    # Example: "Jan 01 2026  To  Jan 31 2026"
    m = re.search(r"\b([A-Za-z]{3})\s+\d{1,2}\s+(\d{4})\s+To\s+[A-Za-z]{3}\s+\d{1,2}\s+\d{4}\b", text)
    if not m:
        return None
    abbr = m.group(1).lower()
    year = int(m.group(2))
    month_num = _MONTH_ABBR.get(abbr)
    if not month_num:
        return None
    return f"{year:04d}-{month_num:02d}"


def _days_in_month(month: str) -> int:
    year_s, mon_s = month.split("-", 1)
    year = int(year_s)
    mon = int(mon_s)
    return int(calendar.monthrange(year, mon)[1])


def _norm_status(token: str) -> str:
    t = token.strip()
    if not t:
        return ""
    if t in {"P", "A", "WO", "WOP"}:
        return t
    # Some PDFs extract "P" as a non-ASCII glyph (example: "瞑"). Treat unknown single glyph as present.
    if len(t) == 1 and not t.isascii():
        return "P"
    return t


def _extract_text(path: str) -> str:
    reader = PdfReader(path, strict=False)
    parts: list[str] = []
    for page in reader.pages:
        parts.append(page.extract_text() or "")
    full = "\n".join(parts)
    # If this is a scanned/image PDF, pypdf won't extract text; fail fast with a clear message.
    if len(full.strip()) < 40:
        raise ValueError("This PDF looks scanned (no extractable text). Export a text PDF from the biometric software.")
    return full


def _parse_detailed_or_four_punch(full_text: str, month: str, source_file: str) -> list[BiometricMonthlySummary]:
    out: list[BiometricMonthlySummary] = []
    # Employee blocks look like:
    #   Employee:
    #   2 : Jyoti Bavane
    #   Total Work Duration: ... Total OT: 67:46 Hrs. Present: 25 Absent: 6 ...
    #   Late By Hrs: 19:37 Late By Days: 17 ...
    block_re = re.compile(
        r"Employee:\s*\n\s*(?P<code>\d+)\s*:\s*(?P<name>[^\n]+)\n(?P<body>.*?)(?=\n\s*Employee:|\Z)",
        re.IGNORECASE | re.DOTALL,
    )
    for m in block_re.finditer(full_text):
        code = m.group("code").strip()
        name = m.group("name").strip()
        body = m.group("body")

        # Make matching robust across line breaks/spaces.
        body_compact = re.sub(r"\s+", " ", body)

        totals = re.search(
            r"Total Work Duration:\s*(?P<work>\d{1,3}:\d{2})\s*Hrs\.\s*Total OT:\s*(?P<ot>\d{1,3}:\d{2})\s*Hrs\.\s*Present:\s*(?P<present>\d+(?:\.\d+)?)\s*Absent:\s*(?P<absent>\d+(?:\.\d+)?)\s*WeeklyOff:\s*(?P<wop>\d+(?:\.\d+)?)\s*Holidays:\s*(?P<hol>\d+(?:\.\d+)?)\s*Leaves Taken:\s*(?P<leave>\d+(?:\.\d+)?)",
            body_compact,
            re.IGNORECASE,
        )
        late = re.search(
            r"Late\s+By\s+Hrs:\s*(?P<late_h>\d{1,3}:\d{2})\s*Late\s+By\s+Days:\s*(?P<late_d>\d+)",
            body_compact,
            re.IGNORECASE,
        )
        early = re.search(
            r"Early\s+By\s+Hrs:\s*(?P<early_h>\d{1,3}:\d{2})\s*Early\s+going\s+By\s+Days:\s*(?P<early_d>\d+)",
            body_compact,
            re.IGNORECASE,
        )
        duration_plus = re.search(
            r"Total\s+Duration\(\+OT\):\s*(?P<tot>\d{1,3}:\d{2})\s*Average\s+Working\s+Hrs:\s*(?P<avg>\d{1,3}:\d{2})",
            body_compact,
            re.IGNORECASE,
        )

        present_days = float(totals.group("present")) if totals else 0.0
        absent_days = float(totals.group("absent")) if totals else 0.0
        weekly_off = float(totals.group("wop")) if totals else 0.0
        holidays = float(totals.group("hol")) if totals else 0.0
        leaves_taken = float(totals.group("leave")) if totals else 0.0

        work_hours = _hm_to_hours(totals.group("work")) if totals else 0.0
        overtime_hours = _hm_to_hours(totals.group("ot")) if totals else 0.0

        late_hours = _hm_to_hours(late.group("late_h")) if late else 0.0
        late_days = int(late.group("late_d")) if late else 0

        early_by_hours = _hm_to_hours(early.group("early_h")) if early else 0.0
        early_going_days = int(early.group("early_d")) if early else 0
        # PDF doesn't always provide early going hours separately; keep 0 unless present elsewhere.
        early_going_hours = 0.0
        early_by_days = 0

        total_plus_ot = _hm_to_hours(duration_plus.group("tot")) if duration_plus else 0.0
        avg_work = _hm_to_hours(duration_plus.group("avg")) if duration_plus else 0.0

        out.append(
            BiometricMonthlySummary(
                employee_code=code,
                employee_name=name,
                month=month,
                present_days=present_days,
                absent_days=absent_days,
                total_work_duration_hours=round(work_hours, 2),
                overtime_hours=round(overtime_hours, 2),
                total_duration_plus_ot_hours=round(total_plus_ot, 2),
                average_working_hours=round(avg_work, 2),
                late_days=late_days,
                late_hours=round(late_hours, 2),
                early_by_hours=round(early_by_hours, 2),
                early_by_days=early_by_days,
                early_going_hours=round(early_going_hours, 2),
                early_going_days=early_going_days,
                weekly_off=weekly_off,
                holidays=holidays,
                leaves_taken=leaves_taken,
                source_file=source_file,
            )
        )
    return out


def _parse_basic(full_text: str, month: str, source_file: str, standard_work_hours: float) -> list[BiometricMonthlySummary]:
    lines = [ln.strip() for ln in full_text.replace("\r", "").split("\n") if ln.strip()]
    out: list[BiometricMonthlySummary] = []
    day_count = _days_in_month(month)

    i = 0
    while i < len(lines):
        if lines[i] != "Emp. Code:":
            i += 1
            continue

        if i + 3 >= len(lines):
            break

        code = lines[i + 1].strip()
        # Expect:
        # Emp. Name:
        # <name>
        name = ""
        if lines[i + 2] == "Emp. Name:":
            name = lines[i + 3].strip()
            i += 4
        else:
            i += 2
            continue

        # Consume until next employee start.
        block_start = i
        while i < len(lines) and lines[i] != "Emp. Code:":
            i += 1
        block = lines[block_start:i]

        statuses: list[str] = []
        if "Status" in block:
            sidx = block.index("Status") + 1
            while sidx < len(block) and block[sidx] not in {"Emp. Code:", "Emp. Name:", "Total", "InTime", "OutTime", "Days", "Department:"}:
                token = _norm_status(block[sidx])
                if token in {"P", "A", "WO", "WOP"}:
                    statuses.append(token)
                sidx += 1
        if len(statuses) > day_count:
            statuses = statuses[:day_count]

        total_lists: list[list[str]] = []
        for j, tok in enumerate(block):
            if tok != "Total":
                continue
            k = j + 1
            times: list[str] = []
            while k < len(block) and block[k] not in {"InTime", "OutTime", "Emp. Code:", "Emp. Name:", "Days", "Department:", "Status"}:
                if re.fullmatch(r"\d{1,2}:\d{2}", block[k]):
                    times.append(block[k])
                k += 1
            if times:
                total_lists.append(times)

        totals: list[str] = []
        if total_lists and statuses:
            totals = max(total_lists, key=lambda lst: (-(abs(len(lst) - len(statuses))), len(lst)))
        elif total_lists:
            totals = max(total_lists, key=len)
        if len(totals) > day_count:
            totals = totals[:day_count]

        present_days = float(sum(1 for s in statuses if s in {"P", "WOP"}))
        absent_days = float(sum(1 for s in statuses if s in {"A", "WO"}))

        overtime_hours = 0.0
        if totals and statuses:
            # Align by index; if PDFs drop blanks, we still get best-effort.
            for idx in range(min(len(totals), len(statuses))):
                if statuses[idx] not in {"P", "WOP"}:
                    continue
                dur = _hm_to_hours(totals[idx])
                overtime_hours += max(0.0, dur - float(standard_work_hours))

        out.append(
            BiometricMonthlySummary(
                employee_code=code,
                employee_name=name,
                month=month,
                present_days=present_days,
                absent_days=absent_days,
                total_work_duration_hours=0.0,
                overtime_hours=round(overtime_hours, 2),
                total_duration_plus_ot_hours=0.0,
                average_working_hours=0.0,
                late_days=0,
                late_hours=0.0,
                early_by_hours=0.0,
                early_by_days=0,
                early_going_hours=0.0,
                early_going_days=0,
                weekly_off=0.0,
                holidays=0.0,
                leaves_taken=0.0,
                source_file=source_file,
            )
        )

    return out


def parse_biometric_monthly_pdf(path: str, standard_work_hours: float = 9.0) -> list[BiometricMonthlySummary]:
    source_file = str(Path(path))
    full_text = _extract_text(path)
    month = _parse_month_anywhere(full_text)
    if not month:
        raise ValueError("Could not find month/date range in the PDF (expected 'Jan 01 2026 To Jan 31 2026' style header).")

    if "Total Work Duration:" in full_text and "Total OT:" in full_text and "Employee:" in full_text:
        rows = _parse_detailed_or_four_punch(full_text, month, source_file)
    elif "Monthly Status Report (Basic Work Duration)" in full_text and "Emp. Code:" in full_text:
        rows = _parse_basic(full_text, month, source_file, standard_work_hours=standard_work_hours)
    else:
        # Try detailed parsing as a fallback; if it returns empty, surface a clear error.
        rows = _parse_detailed_or_four_punch(full_text, month, source_file)
        if not rows:
            raise ValueError("Unsupported PDF format. Try exporting 'Monthly Status Report (Detailed Work Duration)' or 'Basic Work Duration'.")

    if not rows:
        raise ValueError("No employees found in the PDF.")
    return rows
