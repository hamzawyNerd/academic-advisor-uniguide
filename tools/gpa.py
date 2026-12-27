
import math


def calculate_gpa(courses: list[dict]) -> float:
    if not courses:
        raise ValueError("Courses list cannot be empty.")

    total_quality_points = 0.0
    total_credits = 0.0

    for course in courses:
        if not isinstance(course, dict):
            raise ValueError("Each course must be a dictionary.")

        grade_points = course.get("grade_points")
        credits = course.get("credits")

        if (
            isinstance(grade_points, bool)
            or not isinstance(grade_points, (int, float))
            or not math.isfinite(grade_points)
            or grade_points < 0
        ):
            raise ValueError("Invalid grade points.")

        if (
            isinstance(credits, bool)
            or not isinstance(credits, (int, float))
            or not math.isfinite(credits)
            or credits <= 0
        ):
            raise ValueError("Invalid course credits.")

        total_quality_points += grade_points * credits
        total_credits += credits

    return total_quality_points / total_credits
