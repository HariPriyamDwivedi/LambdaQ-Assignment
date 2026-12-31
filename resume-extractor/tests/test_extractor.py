import json

from pathlib import Path

import pytest

from src import cli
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

def test_missing_name_but_email_present():
    result = extract_resume(
        "Email: alex@example.com\nExperience: 3 years\nSkills: Python"
    )

    assert result["name"] is None
    assert result["email"] == "alex@example.com"
    assert result["total_years_experience"] == 3
    assert result["skills"] == ["Python"]


def test_missing_email_but_name_present():
    result = extract_resume(
        "Alex Smith\nExperience: 3 years\nSkills: Python"
    )

    assert result["name"] == "Alex Smith"
    assert result["email"] is None
    assert result["total_years_experience"] == 3
    assert result["skills"] == ["Python"]


def test_missing_skills():
    result = extract_resume(
        "Alex Smith\nEmail: alex@example.com\nExperience: 3 years"
    )

    assert result["name"] == "Alex Smith"
    assert result["email"] == "alex@example.com"
    assert result["total_years_experience"] == 3
    assert result["skills"] == []


def test_missing_experience():
    result = extract_resume(
        "Alex Smith\nEmail: alex@example.com\nSkills: Python, Django"
    )

    assert result["name"] == "Alex Smith"
    assert result["email"] == "alex@example.com"
    assert result["total_years_experience"] is None
    assert set(result["skills"]) == {"Python", "Django"}  
    
    
def test_very_short_resume():
    result = extract_resume("Alex")

    assert result["name"] == "Alex"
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
    
def test_overlapping_month_level_experience():

    text = """
    Alex Smith

    Software Engineer
    Jan 2020 - Dec 2022

    Senior Software Engineer
    Jan 2022 - Dec 2024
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


@pytest.mark.parametrize("text, expected", [
    ("I know Python.", {"Python"}),
    ("I use Node.js. I also use C++.", {"Node.js", "C++"}),
    ("Ready to go. I go to work", set()),
    ("Vitamin C, R & D", set()),
    ("Go-getter", set()),
    ("Skills: Python, Go and R.", {"Python", "Go", "R"}),
    ("- C\n- Go", {"C", "Go"}),
    ("C/C++", {"C", "C++"}),
    ("Built services in Go", {"Go"}),
])
def test_skill_boundaries(text, expected):

    assert set(extract_resume(text)["skills"]) == expected


@pytest.mark.parametrize("header", [
    "Product Manager",
    "Summary of skills",
    "Work Experience",
    "Data Scientist",
])
def test_titles_and_headings_are_not_names(header):

    result = extract_resume(f"{header}\nJohn Smith")

    assert result["name"] == "John Smith"


@pytest.mark.parametrize("text, expected", [
    ("BSc 2014 - 2018\nDeveloper 2020 - 2023", 3),
    ("Education\nState University\n2014 - 2018\n"
     "Experience\nDeveloper\n2020 - 2023", 3),
    ("Experience\n2020 - 2023\nEducation:\n2014 - 2018", 3),
    ("Education: State University 2014 - 2018\n"
     "Developer 2020 - 2023", 3),
    ("Education\n2014 - 2018", None),
    ("Scrum Master 2020 - 2023", 3),
    ("University Lecturer 2020 - 2023", 3),
    ("Education Officer\n2020 - 2023", 3),
    ("Education\n2014 - 2018\nCareer History\n2020 - 2023", 3),
])
def test_education_years_are_not_experience(text, expected):

    assert extract_resume(text)["total_years_experience"] == expected


@pytest.mark.parametrize("text, expected", [
    ("10+ years of professional experience", 10),
    ("4 years relevant work experience", 4),

    # Year-only dates
    ("2020 - 2023", 3),
    ("2020 \u2014 2023", 3),
    ("2020 \u2013 2023", 3),

    # Month name formats
    ("Jan 2021 - Mar 2024", 3.2),
    ("January 2021 to March 2024", 3.2),
    ("March 2020 to December 2022", 2.8),

    # Numeric month/year formats
    ("01/2021 - 08/2023", 2.7),

    # Present/current formats
    ("Jan 2021 - Present", None),
])
def test_experience_formats(text, expected):

    if expected is None:
        from src.extractor import parse_date

        start = parse_date("Jan 2021")
        end = parse_date("Present")

        assert start is not None
        assert end is not None
    else:
        assert extract_resume(text)["total_years_experience"] == expected



def test_cli_rejects_folder(tmp_path, monkeypatch, capsys):

    monkeypatch.setattr("sys.argv", ["cli", str(tmp_path)])

    with pytest.raises(SystemExit) as error:
        cli.main()

    assert error.value.code == 2

    assert "not a file" in capsys.readouterr().err