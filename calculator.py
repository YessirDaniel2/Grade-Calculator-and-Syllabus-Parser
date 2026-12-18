
def percentage_to_gpa(grade : float):
    if grade >= 90: return 4.3
    elif grade >= 85: return 4.0
    elif grade >= 80: return 3.7
    elif grade >= 77: return 3.3
    elif grade >= 73: return 3.0
    elif grade >= 70: return 2.7
    elif grade >= 67: return 2.3
    elif grade >= 63: return 2.0
    elif grade >= 60: return 1.7
    elif grade >= 57: return 1.3
    elif grade >= 53: return 1.0
    elif grade >= 50: return 0.7
    else: return 0.0

        


def grade_calculator(course_data: dict):
    current_grade = 0.0
    graded_weight = 0.0
    for name, details in course_data["assignments"].items():
        weight = details["weight"]
        grade = details["grade"]
        if grade is not None:
            current_grade += weight * grade
            graded_weight += weight
    if graded_weight == 0:
        return None
    return current_grade / graded_weight 

def gpa_calculator(grades: dict):
    raw_gpa = 0.0
    total_units = 0.0
    
    for course_name, course_data in grades.items():
        units = course_data["course_info"]["course_units"]
        grade = course_data["course_info"]["grade"]
        if grade is not None:
            raw_gpa += percentage_to_gpa(round(grade)) * units
            total_units += units
    if total_units == 0:
            return None
    return raw_gpa / total_units
    





grades = {
    "Math": {
        "course_info": {"course_units": 1.0, "grade": 85.0},
        "assignments": {
            "Midterm": {"weight": 0.30, "grade": 82.0},
            "Final": {"weight": 0.70, "grade": 88.0}
        }
    }
}