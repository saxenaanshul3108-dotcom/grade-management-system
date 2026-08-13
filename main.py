"""
main.py
Command-line interface for the Grade Management System.
Run this file to launch the interactive menu.
"""

from database import initialize_database
from grade_manager import GradeManager
from reports import export_report_card_csv, plot_course_distribution

MENU = """
==================================================
        GRADE MANAGEMENT SYSTEM
==================================================
 1. Add Student
 2. Add Course
 3. Record / Update a Grade
 4. View Report Card (+ GPA)
 5. Export Report Card to CSV
 6. Course Statistics (class average, high/low)
 7. Plot Course Score Distribution
 8. List All Students
 9. List All Courses
 0. Exit
==================================================
"""


def prompt(label: str) -> str:
    return input(f"{label}: ").strip()


def add_student(manager: GradeManager):
    roll_no = prompt("Roll number")
    name = prompt("Student name")
    manager.add_student(roll_no, name)
    print(f"✔ Student '{name}' ({roll_no}) added.")


def add_course(manager: GradeManager):
    name = prompt("Course name")
    credits = prompt("Credits (default 3)") or 3
    manager.add_course(name, credits)
    print(f"✔ Course '{name}' added.")


def record_grade(manager: GradeManager):
    roll_no = prompt("Roll number")
    course = prompt("Course name")
    semester = prompt("Semester (e.g. Sem-1)")
    score = prompt("Score (0-100)")
    manager.record_grade(roll_no, course, score, semester)
    print("✔ Grade recorded.")


def view_report_card(manager: GradeManager):
    roll_no = prompt("Roll number")
    semester = prompt("Semester (leave blank for all)") or None
    student = manager.get_student(roll_no)
    report = manager.get_report_card(roll_no, semester)

    if not report:
        print("No grades found for this student.")
        return

    print(f"\nReport Card — {student['name']} ({roll_no})")
    print(f"{'Semester':<10}{'Course':<20}{'Score':<8}{'Letter':<8}{'Points':<8}")
    print("-" * 54)
    for row in report:
        print(
            f"{row['semester']:<10}{row['course']:<20}{row['score']:<8}{row['letter']:<8}{row['points']:<8}"
        )

    gpa = manager.calculate_gpa(roll_no, semester)
    print(f"\nGPA: {gpa} / 4.0")


def export_csv(manager: GradeManager):
    roll_no = prompt("Roll number")
    semester = prompt("Semester (leave blank for all)") or None
    student = manager.get_student(roll_no)
    report = manager.get_report_card(roll_no, semester)

    if not report:
        print("No grades found for this student.")
        return

    gpa = manager.calculate_gpa(roll_no, semester)
    filepath = export_report_card_csv(roll_no, student["name"], report, gpa)
    print(f"✔ Exported to {filepath}")


def course_statistics(manager: GradeManager):
    course = prompt("Course name")
    semester = prompt("Semester (leave blank for all)") or None
    stats = manager.course_statistics(course, semester)

    if not stats:
        print("No grades recorded for this course yet.")
        return

    print(f"\nStatistics — {stats['course']}")
    print(f"  Students graded : {stats['count']}")
    print(f"  Average score   : {stats['average']}")
    print(f"  Highest score   : {stats['highest']}")
    print(f"  Lowest score    : {stats['lowest']}")


def plot_distribution(manager: GradeManager):
    course_name = prompt("Course name")
    semester = prompt("Semester (leave blank for all)") or None
    course = manager.get_course(course_name)
    query_params = [course["id"]]
    query = "SELECT score FROM grades WHERE course_id = ?"
    if semester:
        query += " AND semester = ?"
        query_params.append(semester)

    scores = [row["score"] for row in manager.conn.execute(query, query_params).fetchall()]
    if not scores:
        print("No grades recorded for this course yet.")
        return

    filepath = plot_course_distribution(course_name, scores)
    print(f"✔ Chart saved to {filepath}")


def list_students(manager: GradeManager):
    students = manager.list_students()
    if not students:
        print("No students yet.")
        return
    print(f"\n{'Roll No':<12}{'Name':<25}")
    print("-" * 37)
    for s in students:
        print(f"{s['roll_no']:<12}{s['name']:<25}")


def list_courses(manager: GradeManager):
    courses = manager.list_courses()
    if not courses:
        print("No courses yet.")
        return
    print(f"\n{'Course':<25}{'Credits':<10}")
    print("-" * 35)
    for c in courses:
        print(f"{c['name']:<25}{c['credits']:<10}")


ACTIONS = {
    "1": add_student,
    "2": add_course,
    "3": record_grade,
    "4": view_report_card,
    "5": export_csv,
    "6": course_statistics,
    "7": plot_distribution,
    "8": list_students,
    "9": list_courses,
}


def main():
    initialize_database()
    manager = GradeManager()

    try:
        while True:
            print(MENU)
            choice = prompt("Choose an option")

            if choice == "0":
                print("Goodbye!")
                break

            action = ACTIONS.get(choice)
            if not action:
                print("Invalid option. Please try again.")
                continue

            try:
                action(manager)
            except ValueError as e:
                print(f"⚠ {e}")
    finally:
        manager.close()


if __name__ == "__main__":
    main()
