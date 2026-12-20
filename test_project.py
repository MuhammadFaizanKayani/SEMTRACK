import pytest
from project import (
    calculate_attendance_stats,
    calculate_course_grade,
    calculate_sgpa,
    percentage_to_gpa,
    plan_target_gpa
 )

def test_calculate_attendance_stats():
    res_safe = calculate_attendance_stats(24, 30, 75.0)
    assert res_safe["percentage"] == 80.0
    assert res_safe["leaves"] == 6
    assert res_safe["status"] == "SAFE"
    assert res_safe["margin"] == 2

    res_short = calculate_attendance_stats(14, 20, 75.0)
    assert res_short["percentage"] == 70.0
    assert res_short["leaves"] == 6
    assert res_short["status"] == "SHORT"
    assert res_short["margin"] == 4

    res_empty = calculate_attendance_stats(0, 0, 80.0)
    assert res_empty["status"] == "NO CLASSES"
    assert res_empty["margin"] == 0

def test_percentage_to_gpa():
    assert percentage_to_gpa(92.0) == 4.00
    assert percentage_to_gpa(85.0) == 4.00
    assert percentage_to_gpa(76.5) == 3.30
    assert percentage_to_gpa(61.0) == 2.30
    assert percentage_to_gpa(45.0) == 0.00

def test_calculate_course_grade_and_sgpa():
    course1 = {
        "name": "CS110",
        "credits": 4.0,
        "attended": 10,
        "total_classes": 10,
        "weights": {"Quizzes": 20.0, "Assignments": 20.0, "Midterm": 25.0, "Final": 35.0},
        "marks": {
            "Quizzes": [{"scored": 18, "max": 20}, {"scored": 9, "max": 10}],
            "Assignments": [{"scored": 17, "max": 20}],
            "Midterm": [],
            "Final": [],
        },
    }
    grade1 = calculate_course_grade(course1)
    assert grade1["completed_weight"] == 40.0
    assert grade1["current_pct"] == 87.5
    assert grade1["gpa_points"] == 4.00

    course2 = {
        "name": "MATH101",
        "credits": 3.0,
        "attended": 10,
        "total_classes": 10,
        "weights": {"Quizzes": 0.0, "Assignments": 0.0, "Midterm":50.0, "Final":50.0},
        "marks": {
            "Quizzes": [],
            "Assignments": [],
            "Midterm": [{"scored": 35, "max": 50}],
            "Final": [],
        },
    }
    assert calculate_sgpa([course1, course2]) == 3.57

def test_plan_target_gpa():
    course = {
        "name": "PHYSICS101",
        "credits": 3.0,
        "total_classes": 10,
        "weights": {"Quizzes": 0.0, "Assignments": 0.0,  "Midterm": 50.0, "Final": 50.0},
        "marks": {
            "Quizzes": [],
            "Assignments": [],
            "Midterm": [{"scored": 10, "max": 50}],
            "Final": [],
        },
    }

    plan_impossible = plan_target_gpa([course], 4.00)
    assert plan_impossible[0]["possible"] is False
    assert plan_impossible[0]["needed_pct"] == 150.0

    plan_possible = plan_target_gpa([course], 2.00)
    assert plan_possible[0]["possible"] is True
    assert plan_possible[0]["needed_pct"] == 90.0
