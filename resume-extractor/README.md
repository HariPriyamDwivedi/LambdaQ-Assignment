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
    evaluate_unseen.py
    experiment.py
    unseen_resumes/
    unseen_ground_truth.json

tests/
    test_extractor.py
    test_messy_resumes.py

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

Run the 10 more varied resumes:

python -m evaluation.evaluate_unseen

This also reports precision, recall and F1 for skills.

Run the experiment that did not help:

python -m evaluation.experiment

Results:

| Field | 25 clean resumes | 10 varied resumes |
|---|---|---|
| Name | 100% | 90% |
| Email | 100% | 100% |
| Experience | 100% | 90% |
| Skills | 100% | 100% |
| All fields | 100% | 95% |

From January 2027 the varied total is 92.5%, because one resume
ends in "Present". NOTES.md explains this and the failures.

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
- Stated years of experience are used before dates,
  even if they describe only one skill.
- Skills are limited to a predefined dictionary and its aliases.
- If there is a skills section, skills elsewhere are ignored.
- Go, C and R are only detected in lists or after words
  like "in", "with" or "using", to avoid matching ordinary text.
- Study years are ignored only when an Education heading
  or a degree name marks them.
- The first email address found is always used.
- Names in non-Latin scripts are not fully supported.

## Future improvements

- Add multilingual name recognition.
- Support PDF and DOCX resumes.
- Use a fixed date in the evaluation.
- Add more skills and aliases.
- Introduce confidence scores.
- Compare rule-based extraction with an NER model.
