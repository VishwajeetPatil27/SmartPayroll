from __future__ import annotations

CANONICAL_ALIASES = {
    "EmployeeID": ["EmployeeID", "Employee ID", "Emp ID"],
    "EmployeeName": ["EmployeeName", "Employee Name", "Name"],
    "Date": ["Date"],
    "CheckIn": ["CheckIn", "Check In", "In Time", "InTime"],
    "CheckOut": ["CheckOut", "Check Out", "Out Time", "OutTime"],
}
REQUIRED_COLS = {"EmployeeID", "Date", "CheckIn", "CheckOut"}


def _norm(text: str) -> str:
    return "".join(ch.lower() for ch in text if ch.isalnum())


def _parse_time_column(series):
    import pandas as pd
    parsed = pd.to_datetime(series.astype(str), format="%H:%M", errors="coerce")
    if parsed.isna().any():
        parsed_alt = pd.to_datetime(series.astype(str), format="%H:%M:%S", errors="coerce")
        parsed = parsed.fillna(parsed_alt)
    if parsed.isna().any():
        parsed_fallback = pd.to_datetime(series.astype(str), errors="coerce")
        parsed = parsed.fillna(parsed_fallback)
    if parsed.isna().any():
        raise ValueError("Invalid time values found in CheckIn/CheckOut columns.")
    return parsed.dt.strftime("%H:%M")


def read_biometric_excel(path: str):
    import pandas as pd
    df = pd.read_excel(path, engine="openpyxl")
    normalized_to_actual = {_norm(col): col for col in df.columns}
    rename_map: dict[str, str] = {}

    for canonical, aliases in CANONICAL_ALIASES.items():
        found_col = None
        for alias in aliases:
            current = normalized_to_actual.get(_norm(alias))
            if current:
                found_col = current
                break
        if found_col:
            rename_map[found_col] = canonical

    if rename_map:
        df = df.rename(columns=rename_map)

    missing = REQUIRED_COLS - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")

    df["Date"] = pd.to_datetime(df["Date"], errors="coerce").dt.date
    if df["Date"].isna().any():
        raise ValueError("Invalid date values found in Date column.")

    df["CheckIn"] = _parse_time_column(df["CheckIn"])
    df["CheckOut"] = _parse_time_column(df["CheckOut"])
    return df
