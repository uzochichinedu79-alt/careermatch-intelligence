
"""
Job matching engine.

Compares a user's existing skills against
the skills required by a job description.
"""


def normalize_skills(skills):
    """Normalize skill names for consistent comparison."""

    return {
        skill.strip().lower()
        for skill in skills
        if isinstance(skill, str) and skill.strip()
    }


def compare_skills(user_skills, required_skills):
    """Compare user skills with job requirements."""

    normalized_user_skills = normalize_skills(user_skills)
    normalized_required_skills = normalize_skills(required_skills)

    matched_skills = normalized_user_skills & normalized_required_skills
    missing_skills = normalized_required_skills - normalized_user_skills

    return {
        "matched_skills": sorted(matched_skills),
        "missing_skills": sorted(missing_skills),
    }


def compare_skills(user_skills, required_skills):
    """Compare user skills with job requirements."""

    user_lookup = {
        skill.strip().casefold(): skill.strip()
        for skill in user_skills
        if isinstance(skill, str) and skill.strip()
    }

    required_lookup = {
        skill.strip().casefold(): skill.strip()
        for skill in required_skills
        if isinstance(skill, str) and skill.strip()
    }

    matched_skills = [
        required_lookup[skill]
        for skill in required_lookup
        if skill in user_lookup
    ]

    missing_skills = [
        required_lookup[skill]
        for skill in required_lookup
        if skill not in user_lookup
    ]

    return {
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
    }

def find_missing_skills(user_skills, required_skills):
    """Return required skills that the user does not have."""

    user_skill_names = {
        skill.strip().casefold()
        for skill in user_skills
        if isinstance(skill, str) and skill.strip()
    }

    missing_skills = []
    seen = set()

    for skill in required_skills:
        if not isinstance(skill, str) or not skill.strip():
            continue

        skill_name = skill.strip()
        normalized_name = skill_name.casefold()

        if normalized_name not in user_skill_names and normalized_name not in seen:
            missing_skills.append(skill_name)
            seen.add(normalized_name)

    return missing_skills

def calculate_match_score(matched_skills, required_skills):
    """Calculate the percentage of required skills the user matches."""

    total_required = len({
        skill.strip().casefold()
        for skill in required_skills
        if isinstance(skill, str) and skill.strip()
    })

    if total_required == 0:
        return 0.0

    total_matched = len({
        skill.strip().casefold()
        for skill in matched_skills
        if isinstance(skill, str) and skill.strip()
    })

    score = (total_matched / total_required) * 100

    return round(score, 2)