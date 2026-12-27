
from tools.gpa import calculate_gpa


courses = [
    {"grade_points": 3.7, "credits": 3},
    {"grade_points": 3.0, "credits": 3},
]

result = calculate_gpa(courses)

print("Calculated GPA:", result)

assert result == 3.35

print("GPA calculation test passed!")
