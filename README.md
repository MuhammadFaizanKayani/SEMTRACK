# SemTrack - Semester Attendance & GPA Tracker
#### Video Demo: https://youtu.be/QQuqACuLPJw
#### Description:

**SemTrack** is a Python command-line application built to help university students track their semester attendance (in credit hours), log and manage every subject score, and calculate live Semester GPA (SGPA). At many universities, students struggle to keep track of how many lecture credit hours they can safely miss before falling below mandatory attendance requirements (such as 75%, 80% or 85%), or what average score they need on remaining assessments of that subject to achieve a target GPA. SemTrack solves both problems in one terminal dashboard.


### Features

1. **Custom Attendance Rules:**
    Students can set up their specific institution's minimum required attendance percentage (75%, 80% or any custom value between 1% and 100%).
2. **Add Subjects & Each Subject Assessment Grading Distribution:**
    Students can add subjects with specific semester credit hours only specific for that subject and also define each subject's grading distribution across six assessment categories: **Quizzes**, **Assignments**, **Semester Project**, **Semester Attendance**, **Midterm Exam**, and **Final Exam**.
3. **Credit Hour Attendance & Safe Margin Calculator:**
    Students can update attendance of each specific subject either through quick daily increments ( `+1 Credit Hour Attended` or `+1 Credit Hour Leave / Missed` ) or by entering cumulative total held so far out of the subject's total semester credit hours. **SemTrack** immediately computes student live attendance across each subject, leaves taken, remaining semester hours of that specific subject and the exact safe margin of credit hours they can still miss or the exact number of consecutive credit hours they must attend to attain their attendance marks.
4. **Mark Manager(Add, Edit and Delete Marks):**
    Within each subject, students can log multiple entries per assessment category, edit existing scores if a mistake was made, or delete entries. After every change, SemTrack recalculates the course percentage and corresponding 4.0 - scale GPA points while keeping the user inside the category menu so multiple assessments can be added and updated.
5. **Live Semester GPA (SGPA) Dashboard:**
    Display a clean, formatted terminal table summarizing every subject's credit hours, attendance ratio, leaves taken, safe margin status, current grade percentage and GPA, and overall SGPA.
6. **Target GPA Planner:**
    Allow students to enter any target SGPA between `0.00` and `4.00` and calculate the exact average percentage required across the remaining assessment share in each subject or notify the student when a target is met or it is  mathematically impossible.

### Project Files

* **`project.py`**: The main script contains the complete application logic, structured into clean, modular functions. It contains both user interface functions( `main`, `add_course`, `select_course`, `update_attendance`, `log_marks`, `view_dashboard`, `target_gpa_planner_ui`, `set_attendance_rule`, `load_data`, `save_data`, `get_valid_float`, `get_valid_int`) and attendance and grading functions(`calculate_attendance_stats`, `percentage_to_gpa`, `gpa_to_min_percentage`, `calculate_course_grade`, `calculate_sgpa, plan_target_gpa`).
* **`test_project.py`**: Unit tests written with `pytest` to verify that attendance margin calculation, GPA threshold conversions and grade calculations, SGPA averages, and target GPA scores work accurately on normal inputs.
* **`requirements.txt`**: Lists `pytest` so anyone running the project can install the test runner easily.
* **`semtrack_data.json`**: Created automatically when the program runs to store user settings, subjects, attendance counts, and logged marks across terminal sessions.
