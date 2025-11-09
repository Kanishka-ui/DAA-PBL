from flask import Flask, request, jsonify
from flask_cors import CORS
from models import SessionLocal, Student, init_db
import pandas as pd
import random

app = Flask(__name__)
CORS(app)
init_db()  # create tables if not exist

# ---------- ROUTE 1: Home ----------
@app.route("/")
def home():
    return jsonify({"message": "✅ Backend connected to MySQL!"})


# ---------- ROUTE 2: Upload Students ----------
@app.route("/api/upload_students", methods=["POST"])
def upload_students():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]

    try:
        df = pd.read_excel(file)
        df.columns = df.columns.str.strip()
        print("✅ Columns found:", list(df.columns))

        required = ["Roll", "Name", "Branch", "Subject"]
        for col in required:
            if col not in df.columns:
                raise Exception(f"Missing column: {col}")

        db = SessionLocal()
        for _, row in df.iterrows():
            student = Student(
                roll=str(row["Roll"]),
                name=row["Name"],
                branch=row["Branch"],
                subject=row["Subject"]
            )
            db.merge(student)
        db.commit()
        db.close()

        return jsonify({
            "message": "✅ File uploaded successfully!",
            "imported": len(df)
        }), 200

    except Exception as e:
        print("❌ Excel Error:", e)
        return jsonify({"error": str(e)}), 400


# ---------- ROUTE 3: View Students ----------
@app.route("/api/students", methods=["GET"])
def get_students():
    db = SessionLocal()
    students = db.query(Student).all()
    db.close()
    return jsonify([s.to_dict() for s in students])


# ---------- ROUTE 4: Generate Smart Seating ----------
@app.route("/api/generate_seating", methods=["POST"])
def generate_seating():
    try:
        data = request.get_json()
        rows = int(data.get("rows", 3))
        cols = int(data.get("cols", 3))
        mode = data.get("mode", "strict")

        db = SessionLocal()
        students = db.query(Student).all()
        db.close()

        if not students:
            return jsonify({"success": False, "message": "No student data found."}), 400

        student_list = [s.to_dict() for s in students]
        random.shuffle(student_list)
        matrix = [[None for _ in range(cols)] for _ in range(rows)]

        def has_conflict(r, c, stu):
            directions = [
                (-1, 0), (1, 0), (0, -1), (0, 1),
                (-1, -1), (-1, 1), (1, -1), (1, 1)
            ]
            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and matrix[nr][nc]:
                    neighbor = matrix[nr][nc]
                    if mode == "strict":
                        if neighbor["branch"] == stu["branch"] or neighbor["subject"] == stu["subject"]:
                            return True
                    elif mode == "balanced":
                        if neighbor["subject"] == stu["subject"]:
                            return True
            return False

        def place_students(index=0):
            if index >= len(student_list):
                return True
            stu = student_list[index]
            for r in range(rows):
                for c in range(cols):
                    if matrix[r][c] is None and not has_conflict(r, c, stu):
                        matrix[r][c] = stu
                        if place_students(index + 1):
                            return True
                        matrix[r][c] = None
            return False

        success = place_students()

        return jsonify({
            "success": success,
            "matrix": matrix if success else [],
            "message": "Seating generated successfully!" if success else "⚠️ Could not place all students."
        }), 200

    except Exception as e:
        print("❌ Error:", e)
        return jsonify({"success": False, "error": str(e)}), 500


# ---------- MAIN ----------
if __name__ == "__main__":
    print("🚀 Running Flask backend with MySQL...")
    app.run(debug=True, port=5000)
