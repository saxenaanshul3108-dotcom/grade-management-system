"""
reports.py
Handles turning report-card data into CSV files and grade-distribution
charts (via matplotlib) that get saved to disk.
"""

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # non-interactive backend, safe for headless use
import matplotlib.pyplot as plt

OUTPUT_DIR = Path(__file__).parent / "exports"
OUTPUT_DIR.mkdir(exist_ok=True)


def export_report_card_csv(roll_no: str, name: str, report: list, gpa: float) -> Path:
    """Write a student's report card to a CSV file and return its path."""
    filepath = OUTPUT_DIR / f"{roll_no}_report_card.csv"

    with open(filepath, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Student", name])
        writer.writerow(["Roll No", roll_no])
        writer.writerow([])
        writer.writerow(["Semester", "Course", "Credits", "Score", "Letter", "Grade Points"])
        for row in report:
            writer.writerow(
                [row["semester"], row["course"], row["credits"], row["score"], row["letter"], row["points"]]
            )
        writer.writerow([])
        writer.writerow(["GPA", gpa])

    return filepath


def plot_course_distribution(course_name: str, scores: list) -> Path:
    """Save a histogram of scores for a course and return the image path."""
    filepath = OUTPUT_DIR / f"{course_name.replace(' ', '_')}_distribution.png"

    fig, ax = plt.subplots(figsize=(7, 4.5))
    bins = list(range(0, 110, 10))
    ax.hist(scores, bins=bins, color="#4C72B0", edgecolor="white")
    ax.set_title(f"Score Distribution — {course_name}")
    ax.set_xlabel("Score")
    ax.set_ylabel("Number of Students")
    ax.set_xticks(bins)
    fig.tight_layout()
    fig.savefig(filepath)
    plt.close(fig)

    return filepath
