
import re
import unicodedata
from datetime import date


# ---------------------------------------------------------
# SKILLS AND ALIASES
# ---------------------------------------------------------

SKILL_ALIASES = {
    "Python": ["python"],
    "SQL": ["sql", "structured query language"],
    "AWS": ["aws", "amazon web services"],
    "Java": ["java"],
    "Spring Boot": ["spring boot"],
    "Docker": ["docker"],
    "React": ["react", "reactjs", "react.js"],
    "Node.js": ["node.js", "nodejs", "node js"],
    "Machine Learning": ["machine learning"],
    "TensorFlow": ["tensorflow", "tf"],
    "C++": ["c++"],
    "Git": ["git", "github"],
    "PostgreSQL": ["postgresql", "postgres", "psql"],
    "Django": ["django"],
    "Redis": ["redis"],
    "HTML": ["html", "html5"],
    "CSS": ["css", "css3"],
    "C#": ["c#", "c sharp"],
    ".NET": [".net", "dotnet", "dot net"],
    "Azure": ["azure", "microsoft azure"],
    "Flask": ["flask"],
    "SQLite": ["sqlite"],
    "Kubernetes": ["kubernetes", "k8s"],
    "Excel": ["excel", "microsoft excel"],
    "Power BI": ["power bi", "powerbi"],
    "Go": ["golang"],
    "Figma": ["figma"],
    "PyTorch": ["pytorch"],
    "NLP": ["nlp", "natural language processing"],
    "TypeScript": ["typescript", "ts"],
    "Angular": ["angular"],
    "Ruby": ["ruby"],
    "Rails": ["rails", "ruby on rails"],
    "Tableau": ["tableau"],
    "C": ["c language"],
    "Linux": ["linux"],
    "FastAPI": ["fastapi"],
    "Terraform": ["terraform"],
    "R": ["r language"],
    "Statistics": ["statistics"],
    "Scikit-learn": ["scikit-learn", "sklearn"],
    "Pandas": ["pandas"],
    "PHP": ["php"],
    "Laravel": ["laravel"],
    "MySQL": ["mysql"],
    "MongoDB": ["mongodb", "mongo db"],
    "JavaScript": ["javascript", "java script", "js"],

}

# Month names and abbreviations.
MONTHS = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12,
}

EMAIL_RE = re.compile(
    r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"
)

EXPLICIT_YEARS_RE = re.compile(
    r"(?i)\b(?:total\s+)?(?:experience|work experience)"
    r"\s*[:\-]?\s*(\d+(?:\.\d+)?)\s*\+?\s*years?\b"
)

YEARS_PHRASE_RE = re.compile(
    r"(?i)\b(\d+(?:\.\d+)?)\s*\+?\s*years?\s+(?:of\s+)?"
    r"(?:(?:total|overall|professional|relevant|industry|work|working)\s+)*"
    r"experience\b"
)

# Supports:
# Jan 2021 - Mar 2024
# January 2021 to March 2024
# 01/2021 - 03/2024
# 2021 - 2024
MONTH_OR_YEAR = (
    r"(?:"
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|"
    r"Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|"
    r"Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
    r"\.?\s+\d{4}"
    r"|\d{1,2}/\d{4}"
    r"|\d{4}"
    r")"
)

DATE_RANGE_RE = re.compile(
    rf"(?i)\b({MONTH_OR_YEAR})\s*"
    rf"(?:-|–|—|to|until)\s*"
    rf"(present|current|now|{MONTH_OR_YEAR})\b"
)

NOT_A_NAME_WORDS = {
    "resume", "curriculum", "vitae", "engineer", "developer",
    "analyst", "manager", "designer", "scientist", "consultant",
    "architect", "administrator", "specialist", "assistant",
    "director", "intern", "summary", "objective", "profile",
    "skills", "experience", "education", "employment",
    "projects", "certifications", "contact", "professional",
    "technical", "background", "references",
}

EDUCATION_HEADING_RE = re.compile(
    r"(?i)^\s*(?:education|academic background|qualifications)\s*(?::|$)"
)

OTHER_HEADING_RE = re.compile(
    r"(?i)^\s*(?:(?:work|professional|career|employment)\s+)?"
    r"(?:experience|employment|history|skills|technical skills|"
    r"projects|certifications|summary)\s*:?\s*$"
)

DEGREE_RE = re.compile(
    r"(?i)\b(?:b\.?sc|m\.?sc|b\.?tech|m\.?tech|b\.?a|m\.?b\.?a|"
    r"ph\.?d|bachelor(?:'?s)?|master'?s|master of|diploma|degree)\b"
)


# ---------------------------------------------------------
# TEXT NORMALIZATION
# ---------------------------------------------------------

def normalize_text(text):
    """Normalize Unicode and common formatting differences."""

    text = unicodedata.normalize("NFC", text)

    # Normalize unusual spaces.
    text = text.replace("\u00a0", " ")
    text = text.replace("\u200b", "")

    return text


# ---------------------------------------------------------
# NAME EXTRACTION
# ---------------------------------------------------------

def is_name_candidate(candidate, allow_single=False):
    """Check whether a line could represent a person's name."""

    candidate = unicodedata.normalize("NFC", candidate.strip())
    words = candidate.split()

    min_words = 1 if allow_single else 2

    if not min_words <= len(words) <= 4:
        return False

    for word in words:
        cleaned = word.replace("'", "").replace("’", "")
        cleaned = cleaned.replace("-", "").replace(".", "")

        if not cleaned or not cleaned.isalpha():
            return False

    if any(word.casefold() in NOT_A_NAME_WORDS for word in words):
        return False

    return True


def extract_name(lines):
    """Extract names from explicit labels or document headers."""
        # A resume containing only one word may be a single-word name.
    if len(lines) == 1 and is_name_candidate(lines[0], allow_single=True):
        return lines[0].strip()

    # Explicit name labels have priority.
    for line in lines[:12]:
        match = re.match(
            r"(?i)^\s*(?:full\s+)?name\s*[:\-]\s*(.+?)\s*$",
            line
        )
        if match:
            candidate = match.group(1).strip()
            if is_name_candidate(candidate, allow_single=True):
                return candidate

    # Try plausible names in the document header.
    for index, line in enumerate(lines[:10]):
        candidate = re.sub(r"\s*\|.*$", "", line).strip()

        candidate = re.sub(
            r"(?i)^(?:mr|mrs|ms|dr)\.?\s+",
            "",
            candidate
        )

        # Allow a single-word name only on the first non-empty line
        # when contact information follows shortly afterwards.
        has_contact = any(
            "@" in contact_line
            for contact_line in lines[index + 1:index + 4]
        )

        allow_single = index == 0 and has_contact

        if is_name_candidate(candidate, allow_single=allow_single):
            return candidate

    return None


# ---------------------------------------------------------
# EMAIL EXTRACTION
# ---------------------------------------------------------

def extract_email(text):
    """Return the first email address found."""

    match = EMAIL_RE.search(text)

    return match.group(0) if match else None


# ---------------------------------------------------------
# EXPERIENCE EXTRACTION
# ---------------------------------------------------------

def remove_education(text):
    """Remove education sections to avoid counting study periods."""

    kept = []
    in_education = False

    for line in text.splitlines():

        if EDUCATION_HEADING_RE.match(line):
            in_education = not bool(re.search(r"\d", line))
            continue

        if OTHER_HEADING_RE.match(line):
            in_education = False

        if not in_education and not DEGREE_RE.search(line):
            kept.append(line)

    return "\n".join(kept)


def parse_date(value):
    """
    Convert a date string to (year, month).

    Year-only dates are interpreted as January.
    """

    value = value.strip().lower()

    if value in {"present", "current", "now"}:
        today = date.today()
        return today.year, today.month

    # Month name + year.
    match = re.fullmatch(
        r"([a-z]+)\.?\s+(\d{4})",
        value
    )

    if match:
        month_name, year = match.groups()
        month = MONTHS.get(month_name)

        if month:
            return int(year), month

    # Numeric month/year.
    match = re.fullmatch(r"(\d{1,2})/(\d{4})", value)

    if match:
        month, year = map(int, match.groups())

        if 1 <= month <= 12:
            return year, month

    # Year only.
    if re.fullmatch(r"\d{4}", value):
        return int(value), 1

    return None


def extract_date_ranges(text):
    """Extract employment date intervals as half-open month ranges."""

    spans = []

    for start_text, end_text in DATE_RANGE_RE.findall(text):

        start = parse_date(start_text)
        end = parse_date(end_text)

        if not start or not end:
            continue

        start_index = start[0] * 12 + start[1]
        end_index = end[0] * 12 + end[1]

        # Include the ending month for month-specific dates.
        # Year-only dates retain the existing year-difference behavior.
        if not re.fullmatch(r"\d{4}", end_text.strip()):
            end_index += 1

        if end_index > start_index:
            spans.append((start_index, end_index))

    return spans


def merge_date_ranges(spans):
    """Merge overlapping or adjacent employment intervals."""

    if not spans:
        return []

    spans.sort()

    merged = []

    for start, end in spans:

        if not merged or start > merged[-1][1]:
            merged.append([start, end])
        else:
            merged[-1][1] = max(merged[-1][1], end)

    return merged


def extract_experience(text):
    """
    Experience extraction priority:
    1. Explicit years of experience.
    2. Experience phrase.
    3. Month-level employment dates.
    """

    text = normalize_text(text)

    for pattern in [EXPLICIT_YEARS_RE, YEARS_PHRASE_RE]:

        match = pattern.search(text)

        if match:
            return round(float(match.group(1)), 1)

    employment_text = remove_education(text)
    spans = extract_date_ranges(employment_text)

    if not spans:
        return None

    merged = merge_date_ranges(spans)

    total_months = sum(
        end - start
        for start, end in merged
    )

    return round(total_months / 12, 1)


# ---------------------------------------------------------
# SKILL EXTRACTION
# ---------------------------------------------------------
def skill_pattern(skill):
    """Build a safe pattern for matching a skill."""

    if skill in {"C", "R", "Go"}:
        return re.compile(
            r"(?m)(?:^[ \t]*(?:[-*•][ \t]+)?|[,;:|/(•][ \t]*"
            r"|\b(?:and|or|in|with|using)[ \t]+)"
            + re.escape(skill)
            + r"(?=[ \t]*(?:$|[,;|/()•]|\.(?!\w)|(?:and|or)\b))",
            re.IGNORECASE
        )

    escaped = re.escape(skill)
    escaped = escaped.replace(r"\ ", r"\s+")

    return re.compile(
        r"(?<![\w+#])" + escaped + r"(?![\w+#]|\.\w)",
        re.IGNORECASE
    )


def build_alias_pattern(alias):
    """Build a regex for an individual skill alias."""

    # Match JS only as a standalone abbreviation.
    # Avoid matching the JS inside Node.js or Node JS.
    if alias.lower() == "js":
        return re.compile(
            r"(?i)(?<![\w.+#])(?<!node )(?<!node\.)"
            r"js(?![\w+#]|\.\w)"
        )

    return skill_pattern(alias)



def extract_skills(text):
    """Extract skills using section-aware matching."""

    text = normalize_text(text)

    skill_headers = {
        "skills",
        "technical skills",
        "core skills",
        "core competencies",
        "technical competencies",
        "key skills",
        "technologies",
        "technology stack",
        "tools and technologies",
        "programming skills",
    }

    non_skill_headers = {
        "summary",
        "professional summary",
        "profile",
        "professional profile",
        "objective",
        "career objective",
        "experience",
        "work experience",
        "professional experience",
        "employment history",
        "education",
        "academic background",
        "projects",
        "personal projects",
        "certifications",
        "achievements",
        "contact",
        "contact information",
        "personal details",
    }

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    skill_lines = []
    in_skill_section = False
    found_skill_section = False

    for line in lines:

        header = line.lower().strip(" :|-•\t")

        if header in skill_headers:
            in_skill_section = True
            found_skill_section = True
            continue

        if header in non_skill_headers:
            in_skill_section = False
            continue

        if in_skill_section:
            skill_lines.append(line)

    # If no dedicated skill section exists, use the original
    # whole-resume extraction strategy as a fallback.
        # If no dedicated skill section exists, scan only content
    # outside recognized non-skill sections.
    if found_skill_section:
        search_text = "\n".join(skill_lines)
    else:
        # Scan the resume while excluding education content.
        # Experience and project descriptions may contain useful skills.
        fallback_lines = []
        education_headers = {
            "education",
            "academic background",
        }

        section_headers = skill_headers | non_skill_headers
        in_education_section = False

        for line in lines:
            header = line.lower().strip(" :|-•\t")

            if header in education_headers:
                in_education_section = True
                continue

            if header in section_headers:
                in_education_section = False
                continue

            if not in_education_section:
                fallback_lines.append(line)

        search_text = "\n".join(fallback_lines)
    found = []

    for canonical, aliases in SKILL_ALIASES.items():

        if canonical in {"C", "R", "Go"}:
            if skill_pattern(canonical).search(search_text):
                found.append(canonical)
                continue

        for alias in aliases:

            if build_alias_pattern(alias).search(search_text):
                found.append(canonical)
                break

    return found





# ---------------------------------------------------------
# MAIN EXTRACTOR
# ---------------------------------------------------------

def extract_resume(text):
    """Extract structured information from plain-text resumes."""

    text = normalize_text(text)

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    return {
        "name": extract_name(lines),
        "email": extract_email(text),
        "total_years_experience": extract_experience(text),
        "skills": extract_skills(text),
    }
