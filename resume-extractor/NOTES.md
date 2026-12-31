# Engineering Notes

## 1. Approach

I implemented a hybrid rule-based and regex-based
resume information extraction system.

The system processes plain-text resumes and extracts:

- Name
- Email
- Total years of experience
- Skills

I avoided using an LLM because the assignment has
a small and well-defined output schema.

Regex and deterministic rules make the system:

- Faster
- Cheaper
- Easier to debug
- Reproducible
- Independent of external APIs

## 2. Important decisions

### Decision 1: Regex for email and experience

Email addresses have relatively predictable patterns.

Regex is a reasonable choice for extracting them.

For experience, I prioritize explicitly stated values
before attempting to calculate experience from dates.

I also merge overlapping date ranges to reduce
double-counting.

Rejected alternative:
Using an LLM for every field.

Reason:
It introduces unnecessary latency, API costs,
and non-deterministic output.

### Decision 2: Dictionary-based skill extraction

I created a predefined list of technical skills.

Each skill is matched using token boundaries.

This prevents incorrect substring matches such as
matching Java inside JavaScript.

Rejected alternative:
Simple substring matching.

Reason:
It produces false positives.

## 3. Dataset

I created 25 synthetic resumes.

The resumes contain different:

- Candidate names
- Email formats
- Experience values
- Job titles
- Technical skills
- Employment date formats

The expected outputs were manually written
in a separate JSON file.

The dataset is synthetic and does not contain
real candidate information.

## 4. Evaluation

I use exact-match accuracy for each field.

For skills, I compare sets instead of lists
because skill ordering is not important.

The evaluation command is:

python -m evaluation.evaluate

The evaluation reports field-level accuracy
and micro-average accuracy.

## 5. Five important failure cases

The following are known failure modes identified
through manual edge-case analysis.

They are not claimed as failures observed in the
25 clean benchmark examples.

### Failure 1: Multilingual candidate names

Example:

नाम: अर्जुन शर्मा

The current name extraction pattern is ASCII-based.

It may return null.

Improvement:
Use Unicode-aware name recognition or multilingual NER.

### Failure 2: Multiple names in a resume

Example:

John Smith - Recruiter

Candidate: Maria Lopez

The current heuristic might extract John Smith
instead of Maria Lopez.

Improvement:
Prioritize candidate-labelled sections and
understand document context.

### Failure 3: Multiple email addresses

Example:

Reference: manager@example.com
Candidate: maria@example.com

The extractor returns the first email.

This might be the wrong address.

Improvement:
Prioritize email addresses in candidate contact sections.

### Failure 4: Skill aliases

Example:

Python, sklearn, ML, AWS

The dictionary may recognize Python and AWS
but miss sklearn and ML.

Improvement:
Introduce a skill alias mapping and normalization layer.

### Failure 5: Month-level experience

Example:

January 2020 - June 2023

The current date parser supports year-level ranges
but not month-level calculations.

It may return null.

Improvement:
Parse month and year using a date parser
and calculate the exact duration.

## 6. An experiment that did not help

I considered broadening name extraction to accept
any capitalized single-word heading as a candidate name.

I tested this on a one-example adversarial probe:

Input:

RESUME

Expected name:

null

Original conservative heuristic:

Correct: 1/1
Accuracy: 100%

Modified permissive heuristic:

Predicted: RESUME
Correct: 0/1
Accuracy: 0%

The change introduced a false positive.

Therefore, I rejected it.

Note: This is a small targeted probe, not a statistically
representative benchmark.

## 7. Current limitations

The dataset is synthetic and relatively clean.

The skill dictionary is limited.

The experience calculation does not account for
part-time work or employment gaps at month-level precision.

The name extraction heuristic is not multilingual.

## 8. What I would do with another day

1. Expand the dataset with more realistic resumes.
2. Add multilingual name recognition.
3. Improve date and experience calculations.
4. Add skill aliases.
5. Introduce confidence scores.
6. Compare regex extraction against an NER model.
7. Add precision, recall and F1 evaluation for skills.
8. Test extraction against noisy and malformed resumes.

## 9. Conclusion

The implementation prioritizes simplicity,
reproducibility, and explainability.

It provides a working baseline for extracting
structured information from plain-text resumes.
