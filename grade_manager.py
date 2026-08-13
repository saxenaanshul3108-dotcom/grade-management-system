"""
grade_manager.py
Core business logic for the Grade Management System. All database
interaction and grade calculations are routed through the
GradeManager class so the CLI layer stays thin.
"""

import sqlite3

from database import get_connection
from models import score_to_grade, validate_score


class GradeManager:
    def __init__(self):
        self.conn = get_connection()

    def close(self):
        self.conn.close()

    # ---------- Students ----------

    def add_student(self, roll_no: str, name: str) -> None:
        roll_no = roll_no.strip()
        name = name.strip()
        if not roll_no or not name:
            raise ValueError("Roll number and name cannot be empty.")
        try:
            self.conn.execute(
                "INSERT INTO students (roll_no, name) VALUES (?, ?)",
                (roll_no, name),
            )
            self.conn.commit()
        except sqlite3.IntegrityError:
            raise ValueError(f"A student with roll number '{roll_no}' already exists.")

    def list_students(self):
        return self.conn.execute(
            "SELECT * FROM students ORDER BY name"
        ).fetchall()

    def get_student(self, roll_no: str):
        student = self.conn.execute(
            "SELECT * FROM students WHERE roll_no = ?", (roll_no,)
        ).fetchone()
        if not student:
            raise ValueError(f"No student found with roll number '{roll_no}'.")
        return student

    def delete_student(self, roll_no: str) -> None:
        student = self.get_student(roll_no)
        self.conn.execute("DELETE FROM students WHERE id = ?", (student["id"],))
        self.conn.commit()

    # ---------- Courses ----------

    def add_course(self, name: str, credits: int = 3) -> None:
        name = name.strip()
        if not name:
            raise ValueError("Course name cannot be empty.")
        try:
            credits = int(credits)
        except (TypeError, ValueError):
            raise ValueError("Credits must be a whole number.")
        if credits <= 0:
            raise ValueError("Credits must be a positive number.")
        try:
            self.conn.execute(
                "INSERT INTO courses (name, credits) VALUES (?, ?)",
                (name, credits),
            )
            self.conn.commit()
        except sqlite3.IntegrityError:
            raise ValueError(f"Course '{name}' already exists.")

    def list_courses(self):
        return self.conn.execute("SELECT * FROM courses ORDER BY name").fetchall()

    def get_course(self, name: str):
        course = self.conn.execute(
            "SELECT * FROM courses WHERE name = ?", (name,)
        ).fetchone()
        if not course:
            raise ValueError(f"No course found named '{name}'.")
        return course

    # ---------- Grades ----------

    def record_grade(self, roll_no: str, course_name: str, score, semester: str) -> None:
        student = self.get_student(roll_no)
        course = self.get_course(course_name)
        score = validate_score(score)
        semester = semester.strip()
        if not semester:
            raise ValueError("Semester cannot be empty.")

        self.conn.execute(
            """
            INSERT INTO grades (student_id, course_id, semester, score)
            VALUES (?, ?, ?, ?)
            ON CONFLICT (student_id, course_id, semester)
            DO UPDATE SET score = excluded.score
            """,
            (student["id"], course["id"], semester, score),
        )
        self.conn.commit()

    def get_report_card(self, roll_no: str, semester: str | None = None):
        """Return a list of grade rows (with course name, score, letter, points)
        for a student, optionally filtered to a single semester."""
        student = self.get_student(roll_no)
        query = """
            SELECT c.name AS course, c.credits AS credits,
                   g.score AS score, g.semester AS semester
            FROM grades g
            JOIN courses c ON c.id = g.course_id
            WHERE g.student_id = ?
        """
        params = [student["id"]]
        if semester:
            query += " AND g.semester = ?"
            params.append(semester)
        query += " ORDER BY g.semester, c.name"

        rows = self.conn.execute(query, params).fetchall()

        report = []
        for row in rows:
            letter, points = score_to_grade(row["score"])
            report.append(
                {
                    "course": row["course"],
                    "credits": row["credits"],
                    "score": row["score"],
                    "letter": letter,
                    "points": points,
                    "semester": row["semester"],
                }
            )
        return report

    def calculate_gpa(self, roll_no: str, semester: str | None = None) -> float:
        """Credit-weighted GPA on a 4.0 scale."""
        report = self.get_report_card(roll_no, semester)
        if not report:
            return 0.0
        total_points = sum(r["points"] * r["credits"] for r in report)
        total_credits = sum(r["credits"] for r in report)
        return round(total_points / total_credits, 2) if total_credits else 0.0

    # ---------- Class-wide statistics ----------

    def course_statistics(self, course_name: str, semester: str | None = None):
        course = self.get_course(course_name)
        query = "SELECT score FROM grades WHERE course_id = ?"
        params = [course["id"]]
        if semester:
            query += " AND semester = ?"
            params.append(semester)

        scores = [row["score"] for row in self.conn.execute(query, params).fetchall()]
        if not scores:
            return None

        return {
            "course": course_name,
            "count": len(scores),
            "average": round(sum(scores) / len(scores), 2),
            "highest": max(scores),
            "lowest": min(scores),
        }
