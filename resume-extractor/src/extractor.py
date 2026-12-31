import re
from datetime import date

SKILLS = [
    "Python", "SQL", "AWS", "Java", "Spring Boot", "Docker",
    "JavaScript", "React", "Node.js", "Machine Learning",
    "TensorFlow", "C++", "Git", "PostgreSQL", "Django",
    "Redis", "HTML", "CSS", "C#", ".NET", "Azure", "Flask",
    "SQLite", "Kubernetes", "Excel", "Power BI", "Go",
    "Figma", "PyTorch", "NLP", "TypeScript", "Angular",
    "Ruby", "Rails", "Tableau", "C", "Linux", "FastAPI",
    "Terraform", "R", "Statistics", "Scikit-learn",
    "Pandas", "PHP", "Laravel", "MySQL", "MongoDB"
]

EMAIL_RE = re.compile(
    r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"
)

EXPLICIT_YEARS_RE = re.compile(
    r"(?i)\b(?:total\s+)?(?:experience|work experience)"
    r"\s*[:\-]?\s*(\d+(?:\.\d+)?)\s*\+?\s*years?\b"
)

YEARS_PHRASE_RE = re.compile(
    r"(?i)\b(\d+(?:\.\d+)?)\s*\+?\s*years?\s+(?:of\s+)?experience\b"
)

DATE_RANGE_RE = re.compile(
    r"(?i)\b((?:19|20)\d{2})\s*(?:-|–|to)\s*"
    r"(present|current|(?:19|20)\d{2})\b"
)


def extract_name(lines):
    """
    Extract candidate name from the first few lines.
    """

    # First priority: explicitly labelled name.
    for line in lines[:8]:
        match = re.match(
            r"(?i)^\s*name\s*[:\-]\s*(.+?)\s*$",
            line
        )

        if match:
            return match.group(1).strip()

    # Second priority: plausible name in document header.
    for line in lines[:6]:

        candidate = re.sub(r"\s*\|.*$", "", line).strip()

        if (
            2 <= len(candidate.split()) <= 4
            and re.fullmatch(
                r"[A-Za-z][A-Za-z.'-]*"
                r"(?:\s+[A-Za-z][A-Za-z.'-]*){1,3}",
                candidate
            )
            and not re.search(
                r"(?i)\b(resume|curriculum vitae|engineer|developer|analyst)\b",
                candidate
            )
        ):
            return candidate

    return None


def extract_email(text):
    """
    Return the first email address found.
    """

    matches = EMAIL_RE.findall(text)

    return matches[0] if matches else None


def extract_experience(text):
    """
    Extract total experience.

    Priority:
    1. Explicit experience statement.
    2. Experience phrase.
    3. Employment date ranges.
    """

    for pattern in [EXPLICIT_YEARS_RE, YEARS_PHRASE_RE]:

        match = pattern.search(text)

        if match:
            return round(float(match.group(1)), 1)

    spans = []

    current_year = date.today().year

    for start, end in DATE_RANGE_RE.findall(text):

        start = int(start)

        if end.lower() in ["present", "current"]:
            finish = current_year
        else:
            finish = int(end)

        if finish >= start:
            spans.append((start, finish))

    if not spans:
        return None

    # Merge overlapping date ranges.
    spans.sort()

    merged = []

    for start, finish in spans:

        if not merged or start > merged[-1][1]:
            merged.append([start, finish])

        else:
            merged[-1][1] = max(
                merged[-1][1],
                finish
            )

    total = sum(
        finish - start
        for start, finish in merged
    )

    return round(total, 1)


def extract_skills(text):
    """
    Match known skills using token boundaries.
    """

    found = []

    for skill in SKILLS:

        pattern = (
            r"(?<![\w.+#])"
            + re.escape(skill)
            + r"(?![\w.+#])"
        )

        if re.search(pattern, text, re.IGNORECASE):
            found.append(skill)

    return found


def extract_resume(text):
    """
    Main extraction function.
    """

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    return {
        "name": extract_name(lines),
        "email": extract_email(text),
        "total_years_experience": extract_experience(text),
        "skills": extract_skills(text)
    }