# backend/utils.py
import pandas as pd

def parse_students_excel(file_path):
    """
    Expects Excel with columns: Roll, Name, Branch, Subject (case-insensitive)
    Returns list of dicts.
    """
    df = pd.read_excel(file_path, engine="openpyxl")
    # normalize column names
    df.columns = [c.strip().lower() for c in df.columns]
    # required columns: roll, branch, subject (name optional)
    if "roll" not in df.columns or "branch" not in df.columns or "subject" not in df.columns:
        raise ValueError("Excel must contain columns: Roll, Branch, Subject (Name optional).")
    students = []
    for _, row in df.iterrows():
        students.append({
            "roll": str(row.get("roll")).strip(),
            "name": str(row.get("name")) if "name" in df.columns else "",
            "branch": str(row.get("branch")).strip(),
            "subject": str(row.get("subject")).strip()
        })
    return students

def matrix_to_excel(matrix, filepath):
    """
    Export seating matrix (list of lists of student dicts or None) to an Excel file.
    We'll write roll and name inside each cell like "ROLL - NAME"
    """
    import pandas as pd
    rows = []
    for r in matrix:
        row_vals = []
        for c in r:
            if c is None:
                row_vals.append("")
            else:
                roll = c.get("roll", "")
                name = c.get("name", "")
                row_vals.append(f"{roll} - {name}")
        rows.append(row_vals)
    df = pd.DataFrame(rows)
    df.to_excel(filepath, index=False, header=False)
    return filepath
