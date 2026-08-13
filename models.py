"""
models.py
Simple data classes and the grading-scale logic used across the
Grade Management System.
"""

from dataclasses import dataclass


@dataclass
class Student:
    id: int
    roll_no: str
    name: str


@dataclass
class Course:
    id: int
    name: str
    credits: int


# score range (inclusive lower bound) -> (letter grade, grade points on a 4.0 scale)
GRADE_SCALE = [
    (90, "A+", 4.0),
    (80, "A", 4.0),
    (70, "B+", 3.5),
    (60, "B", 3.0),
    (50, "C+", 2.5),
    (40, "C", 2.0),
    (33, "D", 1.0),
    (0, "F", 0.0),
]


def score_to_grade(score: float):
    """Convert a numeric score (0-100) to a (letter, grade_points) tuple."""
    for lower_bound, letter, points in GRADE_SCALE:
        if score >= lower_bound:
            return letter, points
    return "F", 0.0


def validate_score(score) -> float:
    """Validate and normalize a raw score input, raising ValueError if invalid."""
    try:
        value = float(score)
    except (TypeError, ValueError):
        raise ValueError("Score must be a number.")
    if not 0 <= value <= 100:
        raise ValueError("Score must be between 0 and 100.")
    return value
