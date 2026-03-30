from __future__ import annotations

from datetime import datetime


def hours_between(check_in: str, check_out: str) -> float:
    in_dt = datetime.strptime(check_in, "%H:%M")
    out_dt = datetime.strptime(check_out, "%H:%M")
    return round((out_dt - in_dt).total_seconds() / 3600, 2)
