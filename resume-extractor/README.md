# Resume Information Extractor

A Python-based tool that extracts structured information
from plain-text resumes and returns JSON.

## Extracted fields

- Candidate name
- Email address
- Total years of experience
- Technical skills

## Approach

This project uses a hybrid rule-based and regex-based
information extraction approach.

It does not use an LLM or external API.

### Why this approach?

1. Fast execution.
2. No API costs.
3. Deterministic output.
4. Easy to test and reproduce.
5. Explainable extraction logic.

## Project structure

src/
    __init__.py
    extractor.py
    cli.py

data/
    resumes/
    ground_truth.json

evaluation/
    evaluate.py
    experiment.py

tests/
    test_extractor.py

README.md
NOTES.md
requirements.txt
pytest.ini

## Requirements

- Python 3.10+
- pytest

## Installation

Clone the repository:

git clone https://github.com/HariPriyamDwivedi/LambdaQ-Assignment.git

cd LambdaQ-Assignment/resume-extractor

Create virtual environment:

python -m venv .venv

Activate environment:

Mac/Linux:
source .venv/bin/activate

Windows:
.venv\Scripts\activate

Install dependencies:

pip install -r requirements.txt

## Usage

Run extractor:

python -m src.cli data/resumes/01.txt

Example JSON output:

{
  "name": "Aarav Mehta",
  "email": "aarav.mehta@example.com",
  "total_years_experience": 3.0,
  "skills": [
    "Python",
    "SQL",
    "AWS"
  ]
}

## Evaluation

Run:

python -m evaluation.evaluate

This calculates:

- Name accuracy
- Email accuracy
- Experience accuracy
- Skills accuracy
- Overall field accuracy

## Tests

Run:

python -m pytest -q

## Dataset

The project includes 25 synthetic resumes.

All resumes were manually written for testing.

Expected outputs were separately written in
data/ground_truth.json.

All email addresses use reserved example domains.

## Limitations

- Name extraction assumes the candidate's name
  appears near the beginning of the resume.
- Experience extraction uses explicit statements
  or calendar-year date ranges.
- Month-level date calculations are not supported.
- Skills are limited to a predefined dictionary.
- Go, C and R are only detected in lists or after words
  like "in", "with" or "using", to avoid matching ordinary text.
- Study years are ignored only when an Education heading
  or a degree name marks them.
- Multiple email addresses are not disambiguated.
- Multilingual names are not fully supported.

## Future improvements

- Add multilingual name recognition.
- Support PDF and DOCX resumes.
- Improve experience calculation using month-level dates.
- Add skill aliases and normalization.
- Introduce confidence scores.
- Compare rule-based extraction with an NER model.
