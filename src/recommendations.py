"""
Generates recommendations from job matching results.
"""

from src.matcher import (
    compare_skills,
    find_missing_skills,
    calculate_match_score,
)


def generate_match_results(user_skills, required_skills):
    """Generate a complete and explainable job match report."""

    comparison = compare_skills(user_skills, required_skills)

    matched_skills = comparison["matched_skills"]
    missing_skills = find_missing_skills(user_skills, required_skills)

    match_score = calculate_match_score(
        matched_skills,
        required_skills
    )

    return {
        "match_score": match_score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "total_required": len(matched_skills) + len(missing_skills),
    }

def get_match_label(match_score):
    """Assign a descriptive label to a match score."""

    if match_score >= 80:
        return "Strong Match"
    elif match_score >= 60:
        return "Good Match"
    elif match_score >= 40:
        return "Partial Match"
    else:
        return "Low Match"

def generate_learning_recommendations(missing_skills):
    """Prioritize missing skills for the user's learning plan."""

    if not missing_skills:
        return ["You already have all the listed required skills."]

    recommendations = []

    for skill in missing_skills:
        recommendations.append(
            f"Prioritize learning {skill} to improve your job match."
        )

    return recommendations

def generate_full_report(user_skills, required_skills):
    """Generate a complete job matching and recommendation report."""

    results = generate_match_results(user_skills, required_skills)

    return {
        **results,
        "match_label": get_match_label(results["match_score"]),
        "recommendations": generate_learning_recommendations(
            results["missing_skills"]
        ),
    }