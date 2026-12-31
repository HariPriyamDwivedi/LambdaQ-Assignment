import json

from pathlib import Path

from src.extractor import extract_resume


ROOT = Path(__file__).resolve().parents[1]


def test_dataset_extraction():

    truth = json.loads(
        (ROOT / "data" / "ground_truth.json").read_text()
    )

    assert len(truth) >= 20

    for case in truth:

        path = ROOT / "data" / "resumes" / case["file"]

        text = path.read_text(encoding="utf-8")

        result = extract_resume(text)

        assert result["name"] == case["name"]

        assert result["email"] == case["email"]

        assert (
            result["total_years_experience"]
            == case["total_years_experience"]
        )

        assert set(result["skills"]) == set(case["skills"])


def test_missing_fields():

    result = extract_resume(
        "This resume contains no contact information."
    )

    assert result["name"] is None

    assert result["email"] is None

    assert result["total_years_experience"] is None

    assert result["skills"] == []


def test_email_extraction():

    text = """
    Morgan Lee
    Email: morgan@example.com
    """

    result = extract_resume(text)

    assert result["email"] == "morgan@example.com"


def test_experience_extraction():

    text = """
    Alex Smith
    Experience: 5 years
    """

    result = extract_resume(text)

    assert result["total_years_experience"] == 5


def test_overlapping_experience():

    text = """
    Alex Smith
    2019 - 2022
    2021 - 2024
    """

    result = extract_resume(text)

    assert result["total_years_experience"] == 5


def test_skill_extraction():

    text = """
    Skills:
    Python, JavaScript, React, AWS
    """

    result = extract_resume(text)

    assert set(result["skills"]) == {
        "Python",
        "JavaScript",
        "React",
        "AWS"
    }


def test_java_does_not_match_javascript():

    result = extract_resume(
        "John Smith\nSkills: JavaScript"
    )

    assert "JavaScript" in result["skills"]

    assert "Java" not in result["skills"]


def test_output_schema():

    result = extract_resume(
        "John Smith\njohn@example.com"
    )

    assert set(result.keys()) == {
        "name",
        "email",
        "total_years_experience",
        "skills"
    }