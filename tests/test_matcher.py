from src.matcher import (
    compare_skills,
    find_missing_skills,
    calculate_match_score,
)


def test_compare_skills():
    result = compare_skills(
        ["Python", "SQL", "Git"],
        ["Python", "SQL", "AWS"]
    )

    assert result["matched_skills"] == ["Python", "SQL"]
    assert result["missing_skills"] == ["AWS"]


def test_find_missing_skills():
    result = find_missing_skills(
        ["Python", "SQL"],
        ["Python", "SQL", "AWS"]
    )

    assert result == ["AWS"]


def test_calculate_match_score():
    result = calculate_match_score(
        ["Python", "SQL"],
        ["Python", "SQL", "AWS", "Docker"]
    )

    assert result == 50.0

def test_calculate_match_score_with_no_requirements():
    result = calculate_match_score(
        ["Python", "SQL"],
        []
    )

    assert result == 0.0