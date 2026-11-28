from src.recommendations import (
    generate_match_results,
    get_match_label,
    generate_learning_recommendations,
    generate_full_report,
)


def test_generate_match_results():
    result = generate_match_results(
        ["Python", "SQL"],
        ["Python", "SQL", "AWS"]
    )

    assert result["match_score"] == 66.67
    assert result["missing_skills"] == ["AWS"]


def test_get_match_label():
    assert get_match_label(85) == "Strong Match"
    assert get_match_label(65) == "Good Match"
    assert get_match_label(45) == "Partial Match"
    assert get_match_label(25) == "Low Match"


def test_generate_learning_recommendations():
    result = generate_learning_recommendations(["AWS", "Docker"])

    assert len(result) == 2
    assert "AWS" in result[0]


def test_generate_full_report():
    result = generate_full_report(
        ["Python", "SQL"],
        ["Python", "SQL", "AWS"]
    )

    assert result["match_label"] == "Good Match"
    assert result["missing_skills"] == ["AWS"]
    assert len(result["recommendations"]) == 1