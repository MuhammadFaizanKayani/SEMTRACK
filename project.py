import json
import math
import os
import sys
DATA_FILE = "semtrack_data.json"

def calculate_attendance_stats(attended: int, total: int, min_pct: float) -> dict:
    if total <= 0:
        return {"percentage": 0.0, "leaves": 0, "status": "NO CLASSES", "margin": 0}
    pct = (attended/ total) * 100
    leaves = total - attended
    req_ratio = min_pct / 100.0
    if pct >= min_pct:
        safe_skips = 999 if req_ratio == 0 else math.floor((attended/ req_ratio) - total)
        return {"percentage": round(pct, 2), "leaves": leaves, "status": "SAFE", "margin": max(0, safe_skips)}
    needed = float("inf") if (req_ratio >= 1.0 and attended < total) else (0 if req_ratio >= 1.0 else math.ceil(((req_ratio * total) - attended) / (1.0 - req_ratio)))
    return {"percentage": round(pct, 2), "leaves": leaves, "status": "SHORT", "margin": max(0, needed)}

def percentage_to_gpa(pct: float) -> float:
    thresholds = [(85, 4.00), (80, 3.70), (75, 3.30), (70, 3.00), (65, 2.70), (60, 2.30), (55,2.00), (50, 1.70)]
    for min_p, gpa in thresholds:
        if pct >= min_p:
            return gpa
    return 0.00

def gpa_to_min_percentage(target_gpa: float) -> float:
    thresholds = [(4.00, 85.0), (3.70, 80.0), (3.30, 75.0), (3.00, 70.0), (2.70, 65.0), (2.30, 60.0), (2.00, 55.0), (1.70, 50.0)]
    for gpa, pct in thresholds:
        if target_gpa >= gpa - 1e-9:
            return pct
    return 0.0

def calculate_course_grade(course: dict) -> dict:
    earned_weighted = 0.0
    completed_weight = 0.0
    for category, weight in course["weights"].items():
        entries = course["marks"].get(category, [])
        if entries and weight > 0:
            total_scored = sum(item["scored"] for item in entries)
            total_max = sum(item["max"] for item in entries)
            if total_max > 0:
                earned_weighted += ((total_scored / total_max) * weight)
                completed_weight += weight
    current_pct = (earned_weighted / completed_weight * 100) if completed_weight > 0 else 0.0
    return {
        "earned_weighted": round(earned_weighted, 2),
        "completed_weight": round(completed_weight, 2),
        "current_pct": round(current_pct, 2),
        "gpa_points": percentage_to_gpa(current_pct),
    }

def calculate_sgpa(courses: list) -> float:
    total_qp = 0.0
    total_credits = 0.0
    for course in courses:
        stats = calculate_course_grade(course)
        if stats["completed_weight"] > 0:
            total_qp += stats["gpa_points"] * course["credits"]
            total_credits += course["credits"]
    return round(total_qp / total_credits, 2) if total_credits > 0 else 0.00

def plan_target_gpa(courses:list, target_sgpa: float) -> list:
    results = []
    req_pct = gpa_to_min_percentage(target_sgpa)
    for course in courses:
        stats = calculate_course_grade(course)
        rem_weight = 100.0 - stats["completed_weight"]
        if rem_weight <=0:
            results.append({
                "name": course["name"],
                "status": "COMPLETED",
                "needed_pct": 0.0,
                "possible": stats["earned_weighted"] >= req_pct,
                "current_pct": stats["current_pct"]
            })
        else:
            needed = ((req_pct - stats["earned_weighted"])/ rem_weight) * 100
            results.append({
                "name": course["name"],
                "status": "IN_PROGRESS",
                "needed_pct": round(max(0.0, needed), 2),
                "possible": needed <= 100.0,
                "rem_weight": rem_weight,
            })
    return results

def load_data(filepath: str = DATA_FILE) -> dict:
    if os.path.exists(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
    return {"min_attendance": 75.0, "courses": []}

def save_data(data: dict, filepath: str = DATA_FILE) -> None:
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

def get_valid_float(prompt: str, min_val: float = 0.0, max_val: float = 100.0) -> float:
    while True:
        try:
            val = float(input(prompt).strip())
            if min_val <= val <= max_val:
                return val
            print(f" [!] Enter a number between {min_val} and {max_val}.")
        except ValueError:
            print(" [!] Invalid input. Enter a numeric value.")

def get_valid_int(prompt: str, min_val: int = 0, max_val: int = 1000) -> int:
    while True:
        try:
            val = int(input(prompt).strip())
            if min_val <= val <= max_val:
                return val
            print(f" [!] Enter a whole number between {min_val} and {max_val}.")
        except ValueError:
            print("  [!] Invalid input. Enter an integer.")

def set_attendance_rule(data: dict) ->  None:
    print("\n--- Set Maximum Attendance Requirement ---")
    print(" 1. 75%\n 2. 80%\n 3. Custom %")
    choice = input("Choose an option (1-3): ").strip()
    if choice == "1":
        data["min_attendance"] = 75.0
    elif choice == "2":
        data["min_attendance"] = 80.0
    elif choice == "3":
        data["min_attendance"] = get_valid_float("Enter custom minimum attendance % (1-100): ", 1.0, 100.0)
    else:
        print(" [!] Invalid choice.")
        return
    save_data(data)
    print(f" [✓] Minimum attendance saved as {data['min_attendance']}%.")

def add_course(data: dict) -> None:
    print("\n--- Add New Subject ---")
    name = input("Subject Name (e.g.., CS101 - Introduction to Cybersecurity): ").strip()
    if not name:
        print(" [!] Subject name cannot be empty.")
        return
    credits = get_valid_float("Total Subject Credit Hours (e.g.., 10, 20, or 40 up to 100): ", 0.5, 100.0)
    print("For The Semester Total Score in this subject, enter each assessment's percentage (must add up to 100%):")
    while True:
        w_quiz = get_valid_float(" Quizzes Marks %: ",0, 100)
        w_assign = get_valid_float(" Assignments Marks %: ",0, 100)
        w_proj = get_valid_float(" Semester Project Marks %: ", 0, 100)
        w_att = get_valid_float(" Semester Attendance Marks %: ", 0, 100)
        w_mid = get_valid_float(" Semester Midterm Exam Marks %: ",0, 100)
        w_final = get_valid_float(" Final Exam Marks %: ",0, 100)
        if abs(round(w_quiz + w_assign + w_proj + w_att + w_mid + w_final, 2) - 100.0) < 1e-6:
            break
        print(" [!] Percentages must sum to 100%. Please try again.\n")
    data["courses"].append({
        "name": name,
        "credits": credits,
        "attended": 0,
        "total_classes": 0,
        "weights": {"Quizzes": w_quiz, "Assignments": w_assign, "Semester Project": w_proj, "Semester Attendance": w_att, "Midterm Exam": w_mid, "Final Exam": w_final},
        "marks": {"Quizzes": [], "Assignments": [], "Semester Project": [], "Semester Attendance": [], "Midterm Exam": [], "Final Exam": []},
    })
    save_data(data)
    print(f"  [✓] Added '{name}' ({credits} credits) and saved automatically.")

def select_course(data: dict) -> dict | None:
    if not data["courses"]:
        print("\n   [!] No subject found. Add a subject first.")
        return None
    print("\nSelect a Subject:")
    for idx, c in enumerate(data["courses"], start=1):
        print(f"  {idx}. {c['name']}")
        print("  0. Go Back to Main Menu")
    choice = get_valid_int(f"Enter subject number (0-{len(data['courses'])}): ", 0, len(data["courses"]))
    if choice == 0:
        return None
    return data["courses"][choice - 1]

def update_attendance(data: dict) -> None:
    course = select_course(data)
    if not course:
        return
    max_hrs = int(course["credits"])
    print(f"\n--- Attendance for {course['name']} ({course['attended']}/{course['total_classes']} held out of {max_hrs} credit hour(s)) ---")
    print(f"\n--- Attendance for {course['name']} ({course['attended']}/{course['total_classes']} credit hour(s)) ---")
    print("  1. Quick Daily Update (+1 Credit Hour Attended)\n  2. Quick Daily Update (+1 Credit Hour Leave / Missed)\n  3. Enter Full Total Classes Attended in Credit Hours(e.g., 28/30 or 45/50)")
    choice = input("Choose update mode(1-3): ").strip()
    if choice == "1":
        if course["total_classes"] >= max_hrs:
            print(f"  [!] All {max_hrs} semester credit hour(s) for this subject are already completed.")
            return
        course["attended"] += 1
        course["total_classes"] += 1
    elif choice == "2":
        if course["total_classes"] >=max_hrs:
            print(f"  [!] All {max_hrs} semester credit hour(s) for this subject are already completed.")
            return
        course["total_classes"] += 1
    elif choice == "3":
        total = get_valid_int(f"Total classes held so far(0 to {max_hrs} credit hours): ", 0, max_hrs)
        attended = get_valid_int(f"Total classes attended(0 to {total} credit hours): ", 0, total)
        course["total_classes"] = total
        course["attended"] = attended
    else:
        print("  [!] Invalid option.")
        return
    save_data(data)
    stats = calculate_attendance_stats(course["attended"], course["total_classes"], data["min_attendance"])
    rem_hrs = max(0, max_hrs - course["total_classes"])
    print(f"  [✓] Live Attendance: {stats['percentage']}% | Leaves: {stats['leaves']} credit hour(s)")
    print(f"      Semester Progress: {course['total_classes']}/{max_hrs} held ({rem_hrs} credit hour(s) remaining).")
    if stats["status"] == "SAFE":
        print(f"      Safe Margin: {stats['margin']} credit hour(s) of leave available.")
    elif stats["status"] == "SHORT":
        print(f"      Alert: Attend next {stats['margin']} consecutive credit hour(s) to reach {data['min_attendance']}%.")

def log_marks(data: dict) -> None:
    course = select_course(data)
    if not course:
        return
    while True:
        print(f"\n--- Log Marks for {course['name']}---")
        categories = ["Quizzes", "Assignments", "Semester Project", "Semester Attendance", "Midterm Exam", "Final Exam"]
        for idx, cat in enumerate(categories, start=1):
            print(f"  {idx}. {cat} (Weight: {course['weights'][cat]}% of total) - {len(course['marks'][cat])} entry(s)")
        print("  0. Go Back to Main Menu")
        choice = get_valid_int("Select assessment category (0-6): ", 0, 6)
        if choice == 0:
            return
        category = categories[choice - 1]
        print(f"\n  1. Add New {category} Score")
        print(f"  2. Edit Existing {category} Score")
        print(f"  3. Delete a {category} Score")
        print(f"  0. Cancel/ Back to Categories")
        action = input("Choose action(1-3):").strip()

        if action == "0":
            continue

        elif action == "1":
            if  course["weights"][category] == 0:
                print(f"  [!] Warning: {category} has 0% weight.")
            max_score = get_valid_float(f"Total/Max marks for this {category}: ", 0.1, 1000.0)
            scored = get_valid_float(f"Marks obtained (0 to {max_score}): ", 0.0, max_score)
            course["marks"][category].append({"scored": scored, "max": max_score})
            save_data(data)
            grade_info = calculate_course_grade(course)
            print(f"  [✓] Saved {scored}/{max_score} in {category} | Current Standing: {grade_info['current_pct']}% (GPA: {grade_info['gpa_points']:.2f})")
        elif action in ("2", "3"):
            entries = course["marks"][category]
            if not entries:
                print (f"  [!] No logged marks found in {category}.")
                continue
            print(f"\nLogged {category} Scores:")
            for idx, item in enumerate(entries, start=1):
                print(f"  {idx}. {item['scored']} / {item['max']}")
            entry_idx = get_valid_int(f"Select entry number (1-{len(entries)}): ", 1, len(entries)) - 1

            if action == "2":
                new_max = get_valid_float("Enter New Total Marks:", 0.1, 1000.0)
                new_scored = get_valid_float(f"Enter New Marks Obtained (0 to {new_max}): ", 0.0, new_max)
                entries[entry_idx] = {"scored": new_scored, "max": new_max}
                save_data(data)
                grade_info = calculate_course_grade(course)
                print(f"  [✓] Updated to {new_scored}/{new_max} | Current Standing: {grade_info['current_pct']}% (GPA: {grade_info['gpa_points']:.2f})")
            else:
                removed = entries.pop(entry_idx)
                save_data(data)
                grade_info = calculate_course_grade(course)
                print(f"  [✓] Deleted {removed['scored']}/{removed['max']} | Current Standing: {grade_info['current_pct']}% (GPA: {grade_info['gpa_points']:.2f})")
        else:
            print ("  [!] Invalid action.")

def view_dashboard(data: dict) -> None:
    print("\n" + "=" * 88)
    print(f" SEMTRACK DASHBOARD | Minimum Attendance Rule: {data['min_attendance']}%")
    print("=" * 88)
    if not data["courses"]:
        print("  No subjects added yet.\n" + "=" * 88)
        return
    print(f"{'Subject':<22} | {'Cr':<4} | {'Attend':<12} | {'Leaves':<6} | {'Status':<18} | {'Grade %':<8} | {'GPA':<4}")
    print("-" * 88)
    for c in data["courses"]:
        att = calculate_attendance_stats(c["attended"], c["total_classes"], data["min_attendance"])
        grd = calculate_course_grade(c)
        att_str = f"{c['attended']}/{c['total_classes']} ({att['percentage']:.0f}%)"
        status_str = f"Safe ({att['margin']} hour(s))" if att["status"] == "SAFE" else (f"Need +{att['margin']} hour(s)" if att["status"] == "SHORT" else "No classes")
        grade_str = f"{grd['current_pct']}%" if grd["completed_weight"] > 0 else "N/A"
        gpa_str = f"{grd['gpa_points']:.2f}" if grd["completed_weight"] > 0 else "-"
        print(f"{c['name'][:21]:<22} | {c['credits']:<4} | {att_str:<12} | {att['leaves']:<6} | {status_str:<18} | {grade_str:<8} | {gpa_str:<4}")
    print("-" * 88)
    print(f"  LIVE SEMESTER GPA(SGPA): {calculate_sgpa(data['courses']):.2f} / 4.00\n" + "=" * 88)
    input("\nPress Enter to return to main menu...")

def target_gpa_planner_ui(data: dict) -> None:
    if not data["courses"]:
        print("\n [!] Add subjects first to use the Target GPA Planner.")
        return
    target = get_valid_float("\nEnter target Semester GPA (0.00 - 4.00, e.g., 3.50): ", 0.0, 4.0)
    plan = plan_target_gpa(data["courses"], target)
    print(f"\nTo achieve {target:.2f} SGPA (approx. {gpa_to_min_percentage(target)}% per subject):")
    print("-" * 68)
    for item in plan:
        if item["status"] == "COMPLETED":
            verdict = "Target Met" if item["possible"] else f"IMPOSSIBLE (Locked at {item['current_pct']}%)"
            print(f"  •  {item['name']:<22}: {verdict}")
        elif item["possible"]:
            print(f"  •  {item['name']:<22}: Need {item['needed_pct']}% avg across remaining {item['rem_weight']}% marks")
        else:
            print(f"  •  {item['name']:<22}: MATHEMATICALLY IMPOSSIBLE (Needs {item['needed_pct']}%)")
    print("-" * 68)

def main() -> None:
    data = load_data()
    while True:
        print("\n<--- SemTrack: Semester Attendance & GPA Tracker --->")
        print(f"  [Minimum Attendance: {data['min_attendance']}% | Subjects: {len(data['courses'])}]")
        print("  1. View Live Dashboard\n  2. Add Custom Subject\n  3. Track Attendance/ Daily Attendance Update\n  4. Log Marks\n  5. Target GPA Planner\n  6. Set Custom Attendance Rules\n  7. Exit")
        choice = input("\nSelect an option (1-7): ").strip()
        if choice == "1":
            view_dashboard(data)
        elif choice == "2":
            add_course(data)
        elif choice == "3":
            update_attendance(data)
        elif choice == "4":
            log_marks(data)
        elif choice == "5":
            target_gpa_planner_ui(data)
        elif choice == "6":
            set_attendance_rule(data)
        elif choice == "7":
            save_data(data)
            print("All progress saved to semtrack_data.json.")
            sys.exit(0)
        else:
            print("  [!] Invalid choice. Enter 1-7.")

if  __name__ == "__main__":
    main()




