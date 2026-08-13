"""
seed_data.py
Populates the database with sample students, courses, and grades so
you can explore the system (or take screenshots) without entering
data by hand. Run this once before main.py if you want demo data.
"""

from database import initialize_database
from grade_manager import GradeManager

SAMPLE_STUDENTS = [
    ("CS101", "Anshul Saxena"),
    ("CS102", "Riya Verma"),
    ("CS103", "Karan Mehta"),
    ("CS104", "Ishita Rao"),
]

SAMPLE_COURSES = [
    ("Data Structures", 4),
    ("Operating Systems", 3),
    ("Database Systems", 4),
    ("Computer Networks", 3),
]

SAMPLE_GRADES = [
    ("CS101", "Data Structures", "Sem-1", 92),
    ("CS101", "Operating Systems", "Sem-1", 78),
    ("CS101", "Database Systems", "Sem-1", 88),
    ("CS102", "Data Structures", "Sem-1", 65),
    ("CS102", "Operating Systems", "Sem-1", 88),
    ("CS102", "Computer Networks", "Sem-1", 74),
    ("CS103", "Data Structures", "Sem-1", 55),
    ("CS103", "Database Systems", "Sem-1", 61),
    ("CS104", "Operating Systems", "Sem-1", 95),
    ("CS104", "Computer Networks", "Sem-1", 90),
]


def seed():
    initialize_database()
    gm = GradeManager()

    for roll_no, name in SAMPLE_STUDENTS:
        try:
            gm.add_student(roll_no, name)
        except ValueError:
            pass  # already exists, skip

    for name, credits in SAMPLE_COURSES:
        try:
            gm.add_course(name, credits)
        except ValueError:
            pass

    for roll_no, course, semester, score in SAMPLE_GRADES:
        gm.record_grade(roll_no, course, score, semester)

    gm.close()
    print("✔ Sample data loaded. Run 'python main.py' to explore it.")


if __name__ == "__main__":
    seed()
