# 🎓 Grade Management System

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![SQLite](https://img.shields.io/badge/Database-SQLite-lightgrey)
![Status](https://img.shields.io/badge/status-complete-brightgreen)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

A command-line **Grade Management System** built with Python and SQLite. It manages students, courses, and grades; calculates GPA on a 4.0 scale; generates class statistics; and exports report cards to CSV and grade-distribution charts to PNG.

Built with a clean, modular architecture (database layer / business logic / CLI) so it's easy to read, extend, or plug a different front-end (web, GUI) onto later.

## Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [Grading Scale](#grading-scale)
- [Sample Output](#sample-output)
- [How It Works](#how-it-works)
- [Possible Improvements](#possible-improvements)
- [License](#license)

## Features

- **Student & Course Management** — add students and courses, each with unique roll numbers / names
- **Grade Recording** — record or update scores per student, per course, per semester (re-recording a grade safely updates it instead of erroring)
- **Automatic Grading** — scores are converted to letter grades and grade points on a 4.0 scale
- **GPA Calculation** — credit-weighted GPA, computable per semester or cumulatively
- **Report Cards** — clean tabular view of a student's grades and GPA
- **CSV Export** — export any student's report card to a `.csv` file
- **Class Statistics** — average, highest, and lowest score for any course
- **Grade Distribution Charts** — histogram of scores per course, rendered with `matplotlib` and saved as `.png`
- **Data Validation** — guards against invalid scores, duplicate students/courses, and missing records with clear error messages
- **Persistent Storage** — all data lives in a local SQLite database (`grades.db`), no external server needed

## Project Structure

```
grade_management_system/
├── main.py            # CLI entry point (interactive menu)
├── database.py         # SQLite connection + schema setup
├── models.py            # Data classes and grading-scale logic
├── grade_manager.py     # Core business logic (students, courses, grades, GPA)
├── reports.py            # CSV export and matplotlib chart generation
├── seed_data.py          # Optional script to populate sample demo data
├── requirements.txt
├── .gitignore
└── README.md
```

## Requirements

- Python 3.10+
- `matplotlib` (for chart generation)

## Installation

```bash
git clone https://github.com/saxenaanshul3108-dotcom/grade-management-system.git
cd grade-management-system
pip install -r requirements.txt
```

## Usage

Run the interactive CLI:

```bash
python main.py
```

You'll see a menu-driven interface:

```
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
```

**Want to explore without entering data by hand?** Run the seed script first to load sample students, courses, and grades:

```bash
python seed_data.py
python main.py
```

## Grading Scale

| Score Range | Letter Grade | Grade Points |
|-------------|:------------:|:-------------:|
| 90 – 100    | A+           | 4.0           |
| 80 – 89     | A            | 4.0           |
| 70 – 79     | B+           | 3.5           |
| 60 – 69     | B            | 3.0           |
| 50 – 59     | C+           | 2.5           |
| 40 – 49     | C            | 2.0           |
| 33 – 39     | D            | 1.0           |
| 0 – 32      | F            | 0.0           |

GPA is calculated as a **credit-weighted average**: `sum(grade_points × credits) / sum(credits)`.

## Sample Output

**Report Card:**
```
Report Card — Anshul Saxena (CS101)
Semester  Course              Score   Letter  Points
------------------------------------------------------
Sem-1     Data Structures     92.0    A+      4.0
Sem-1     Operating Systems   78.0    B+      3.5
Sem-1     Database Systems    88.0    A       4.0

GPA: 3.83 / 4.0
```

**Course Statistics:**
```
Statistics — Data Structures
  Students graded : 3
  Average score   : 70.67
  Highest score   : 92.0
  Lowest score    : 55.0
```

## How It Works

- **`database.py`** owns the SQLite schema — three tables (`students`, `courses`, `grades`) with a composite unique constraint on `(student_id, course_id, semester)` so re-recording a grade updates it via `ON CONFLICT ... DO UPDATE` rather than creating a duplicate row.
- **`models.py`** defines the grading scale as a simple ordered list of `(threshold, letter, points)` tuples, so adjusting grade boundaries is a one-line change.
- **`grade_manager.py`** is the only layer that talks to the database. It exposes a clean method-based API (`add_student`, `record_grade`, `calculate_gpa`, etc.) so the CLI — or any future UI — never writes raw SQL.
- **`reports.py`** keeps all matplotlib/CSV logic isolated, using the non-interactive `Agg` backend so it runs headless (no display needed) and saves output to an `exports/` folder.
- **`main.py`** is a thin CLI wrapper: it just prompts for input, calls `GradeManager` methods, and catches `ValueError`s to show friendly error messages instead of crashing.

## Possible Improvements

- Web interface (Flask/FastAPI) or GUI (Tkinter) on top of the same `GradeManager` layer
- Support for multiple grading scales (percentage, 10-point, letter-only)
- PDF report cards (via a templating library) instead of CSV
- Authentication for teacher vs. student views
- Bulk import of grades from a CSV/Excel sheet
- Unit test suite with `pytest`

## License

MIT
