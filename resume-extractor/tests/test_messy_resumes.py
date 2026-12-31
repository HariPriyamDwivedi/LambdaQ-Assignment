
import pytest

from src.extractor import extract_resume


@pytest.mark.parametrize(
    "resume, expected_name, expected_email, expected_experience, expected_skills",
    [
        (
            """
            Aarav Mehta
            Email :   aarav.mehta@example.com
            Experience: 3 years
            Skills: Python, SQL, AWS
            """,
            "Aarav Mehta",
            "aarav.mehta@example.com",
            3.0,
            {"Python", "SQL", "AWS"},
        ),
        (
            """
            PRIYA SHARMA
            PRIYA.SHARMA@EXAMPLE.COM

            PROFESSIONAL EXPERIENCE
            2021 - 2024
            Software Engineer

            TECHNICAL SKILLS
            Python, Django, PostgreSQL
            """,
            "Priya Sharma",
            "priya.sharma@example.com",
            3.0,
            {"Python", "Django", "PostgreSQL"},
        ),
        (
            """
            Rahul Verma | rahul@example.com | +91 9876543210
            Experience: 5 years
            Skills: Java, Spring Boot, Docker
            """,
            "Rahul Verma",
            "rahul@example.com",
            5.0,
            {"Java", "Spring Boot", "Docker"},
        ),
        (
            """
            Neha Singh
            neha@example.com

            Experience: 2 years

            Technical Skills:
            • Python
            • Machine Learning
            - SQL
            - AWS
            """,
            "Neha Singh",
            "neha@example.com",
            2.0,
            {"Python", "Machine Learning", "SQL", "AWS"},
        ),
        (
            """
            Vikram Patel
            vikram@example.com

            Work History:
            2020 - 2023
            Backend Developer

            Core Competencies:
            Python, FastAPI, Redis
            """,
            "Vikram Patel",
            "vikram@example.com",
            3.0,
            {"Python", "FastAPI", "Redis"},
        ),
    ],
)
def test_messy_resume_extraction(
    resume,
    expected_name,
    expected_email,
    expected_experience,
    expected_skills,
):
    result = extract_resume(resume)

    assert result["name"].casefold() == expected_name.casefold()
    assert result["email"].casefold() == expected_email.casefold()
    assert result["total_years_experience"] == expected_experience
    assert set(result["skills"]) == expected_skills




@pytest.mark.parametrize(
    "resume, expected_name, expected_email, expected_skills",
    [
        # Contact details appear after the experience section
        (
            """
            PROFESSIONAL SUMMARY

            Software engineer with 4 years of experience.

            TECHNICAL SKILLS
            Python, Django, PostgreSQL

            CONTACT INFORMATION
            Name: Ananya Rao
            Email: ananya.rao@example.com
            """,
            "Ananya Rao",
            "ananya.rao@example.com",
            {"Python", "Django", "PostgreSQL"},
        ),

        # Phone number and address mixed with contact details
        (
            """
            Karan Malhotra
            +91 9876543210
            Address: Mumbai, India
            Email: karan@example.com

            Experience: 3 years
            Skills: Python, AWS, Docker
            """,
            "Karan Malhotra",
            "karan@example.com",
            {"Python", "AWS", "Docker"},
        ),

        # Skills spread across multiple lines
        (
            """
            Meera Joshi
            meera@example.com

            Experience: 2 years

            TECHNICAL SKILLS

            Programming:
            Python, Java

            Frameworks:
            Django, FastAPI

            Databases:
            PostgreSQL, Redis
            """,
            "Meera Joshi",
            "meera@example.com",
            {"Python", "Java", "Django", "FastAPI", "PostgreSQL", "Redis"},
        ),

        # Different separators and spacing
        (
            """
            Rohan Gupta
            Email - rohan.gupta@example.com

            Experience : 4 years

            Skills | Python | SQL | Docker | AWS
            """,
            "Rohan Gupta",
            "rohan.gupta@example.com",
            {"Python", "SQL", "Docker", "AWS"},
        ),

        # Resume with summary, projects and education
        (
            """
            Simran Kaur
            simran@example.com

            PROFILE
            AI Engineer with 3 years of experience.

            PROJECTS
            Built applications using Python and FastAPI.

            EDUCATION
            B.Tech, 2020

            SKILLS
            Python, FastAPI, Machine Learning
            """,
            "Simran Kaur",
            "simran@example.com",
            {"Python", "FastAPI", "Machine Learning"},
        ),
    ],
)
def test_harder_messy_resume_extraction(
    resume,
    expected_name,
    expected_email,
    expected_skills,
):
    result = extract_resume(resume)

    assert result["name"].casefold() == expected_name.casefold()
    assert result["email"].casefold() == expected_email.casefold()
    assert set(result["skills"]) == expected_skills



@pytest.mark.parametrize(
    "resume, expected_email, expected_skills",
    [
        (
            """
            PROFESSIONAL SUMMARY
            Backend developer with 3 years of experience.

            SKILLS
            Python, Django, PostgreSQL

            CONTACT
            Name: Arjun Nair
            Email: arjun@example.com
            """,
            "arjun@example.com",
            {"Python", "Django", "PostgreSQL"},
        ),
        (
            """
            Kavya Reddy
            kavya.personal@example.com
            kavya@company.com

            Experience: 4 years
            Skills: Python, AWS, Docker
            """,
            "kavya.personal@example.com",
            {"Python", "AWS", "Docker"},
        ),
        (
            """
            Aditya Rao
            aditya@example.com

            SUMMARY
            Interested in Machine Learning and Data Science.

            EXPERIENCE
            Experience: 2 years

            SKILLS
            Python, SQL, Git

            EDUCATION
            Studied Computer Science.
            """,
            "aditya@example.com",
            {"Python", "SQL", "Git"},
        ),
    ],
)
def test_complex_resume_extraction(
    resume,
    expected_email,
    expected_skills,
):
    result = extract_resume(resume)

    assert result["email"].casefold() == expected_email.casefold()
    assert set(result["skills"]) == expected_skills



@pytest.mark.parametrize(
    "text, expected",
    [
        ("Skills\nJS, Python", ["Python", "JavaScript"]),
        ("Skills\nPostgres, sklearn", ["PostgreSQL", "Scikit-learn"]),
        ("Skills\nReact.js, Node JS", ["React", "Node.js"]),
        ("Skills\nC++, JavaScript, Java", ["Java", "C++", "JavaScript"]),
        ("Skills\nGitHub, AWS", ["AWS", "Git"]),
        ("Skills\nPython, tf, TensorFlow", ["Python", "TensorFlow"]),
        ("Skills\ntf", ["TensorFlow"]),
        ("Skills\nGift, rafting, software", []),
        ("Skills\nJavaScript, Node.js", ["Node.js", "JavaScript"]),
        ("Skills\nTensorFlow", ["TensorFlow"]),
    ],
)
def test_skill_aliases(text, expected):
    result = extract_resume(text)
    assert result["skills"] == expected
    
@pytest.mark.parametrize(
    "name",
    [
        "José García",
        "François Müller",
        "Søren Nielsen",
        "李 小龍",
        "محمد علي",
        "Māori Tāmati",
        "Madonna",
        "Élodie Durand",
        "İpek Yılmaz",
        "Łukasz Kowalski",
    ],
)
def test_multilingual_names(name):
    result = extract_resume(f"{name}\nemail: test@example.com")
    assert result["name"] == name