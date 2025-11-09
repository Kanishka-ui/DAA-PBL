# backend/ai_engine.py
"""
AI seating engine:
- supports modes:
    - 'strict': no same-branch and no same-subject in any of 8 neighbors
    - 'balanced': no same-subject in any of 8 neighbors (branch may repeat)
Returns seating matrix of same size (rows x cols) where each cell is either student dict or None.
"""

from collections import Counter
import random
import copy

# helper to check neighbors (8 directions)
NEIGHBORS = [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1)]

def can_place(matrix, r, c, student, rows, cols, mode):
    for dr, dc in NEIGHBORS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols:
            neighbor = matrix[nr][nc]
            if neighbor is None:
                continue
            # both subject and branch checks depending on mode
            if mode == "strict":
                if neighbor["subject"] == student["subject"] or neighbor["branch"] == student["branch"]:
                    return False
            elif mode == "balanced":
                # Balanced avoids same-subject in any direction; branch can repeat
                if neighbor["subject"] == student["subject"]:
                    return False
            else:
                # default to strict for safety
                if neighbor["subject"] == student["subject"] or neighbor["branch"] == student["branch"]:
                    return False
    return True

def generate_seating(students, rows, cols, mode="strict", seed=None):
    """
    students: list of dicts: {"roll","name","branch","subject"}
    rows, cols: hall dims
    mode: 'strict' or 'balanced'
    returns matrix (rows x cols) with placed student dicts or None
    """
    if seed is not None:
        random.seed(seed)

    total_seats = rows * cols
    students_copy = copy.deepcopy(students)

    # If students > seats, truncate or handle separately (for now: truncate)
    if len(students_copy) > total_seats:
        # simple strategy: truncate after sorting by branch freq (can be improved)
        students_copy = students_copy[:total_seats]

    # ordering heuristic: place students from most frequent subject/branch first
    # compute subject frequency
    subj_counts = Counter([s["subject"] for s in students_copy])
    branch_counts = Counter([s["branch"] for s in students_copy])

    # score each student to prioritize 'difficult-to-place' ones
    for s in students_copy:
        s["_score"] = subj_counts[s["subject"]] + branch_counts[s["branch"]]

    # sort descending by score
    students_copy.sort(key=lambda x: (-x["_score"], x["roll"]))

    # we'll try backtracking to assign to seats in row-major order
    matrix = [[None for _ in range(cols)] for _ in range(rows)]
    placed = [False] * len(students_copy)

    def backtrack(pos):
        if pos == rows * cols:
            return True
        r = pos // cols
        c = pos % cols

        # If still more seats than students, allow empty seats
        # We'll attempt to place any unplaced student or skip to leave empty
        # Try students in order (with randomization possible)
        for idx, student in enumerate(students_copy):
            if placed[idx]:
                continue
            if can_place(matrix, r, c, student, rows, cols, mode):
                matrix[r][c] = student
                placed[idx] = True
                if backtrack(pos + 1):
                    return True
                # undo
                placed[idx] = False
                matrix[r][c] = None

        # Optionally allow leaving seat empty (only if students fewer than seats)
        if sum(1 for p in placed if p) < len(students_copy):
            # not all students placed yet - don't leave empty
            return False
        else:
            # all students placed -> the rest seats can stay empty
            return True

    success = backtrack(0)
    if not success:
        # if failed, attempt randomized retries to escape local constraints
        for attempt in range(3):
            random.shuffle(students_copy)
            placed = [False] * len(students_copy)
            matrix = [[None for _ in range(cols)] for _ in range(rows)]
            if backtrack(0):
                success = True
                break

    # final matrix: convert placed student objects to output-friendly dicts (no _score)
    out_matrix = []
    for r in range(rows):
        row_out = []
        for c in range(cols):
            s = matrix[r][c]
            if s is None:
                row_out.append(None)
            else:
                row_out.append({k: v for k, v in s.items() if k != "_score"})
        out_matrix.append(row_out)

    return {"success": success, "matrix": out_matrix}
