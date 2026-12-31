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

I created a predefined list of technical skills, with
aliases such as sklearn for Scikit-learn and k8s for Kubernetes.

If the resume has a skills section, only that section is read.
Otherwise the whole resume except education is searched.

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

There are two evaluation sets:

| Field | 25 clean resumes | 10 varied resumes |
|---|---|---|
| Name | 25/25 (100%) | 9/10 (90%) |
| Email | 25/25 (100%) | 10/10 (100%) |
| Experience | 25/25 (100%) | 9/10 (90%) |
| Skills | 25/25 (100%) | 10/10 (100%) |
| All fields | 100/100 (100%) | 38/40 (95%) |

Commands:

python -m evaluation.evaluate

python -m evaluation.evaluate_unseen

How to read these numbers:

- The 25 clean resumes are short and simple, so 100% there
  does not mean the extractor is perfect.
- The 10 varied resumes are not a true held-out test. The commit
  that added them also changed the extractor, and that change
  raised their score from 36/40 to 38/40.
- Resume 08 in the varied set says "January 2023 - Present".
  Its expected value of 4 years is correct in December 2026.
  From January 2027 it counts as a failure and the total
  becomes 37/40 (92.5%).

## 5. Five worst failures

The first two come from the varied evaluation set. That set has
only two failures, so the other three are inputs I tried separately.

### Failure 1: Sentence fragment returned as a name

Varied set, 09.txt. The resume has no name.

Expected: null

Actual: "MongoDB and AWS."

Why: any line of 2 to 4 alphabetic words near the top can be
a name unless it contains a blocked word. Dots are ignored, and
skill names are not blocked.

Improvement:
Reject lines that contain known skills or words like "and".

### Failure 2: Stated years against exact dates

Varied set, 07.txt.

Expected: 3.1

Actual: 3.0

Why: the resume says "3 years of experience" but its dates,
February 2022 - February 2025, cover 37 months. The extractor
trusts the stated number first. The label uses the dates, so
this is partly a labelling choice.

Improvement:
Decide on one rule and label every resume with it.

### Failure 3: Wrong email address

Input:

Reference: manager@example.com
Candidate: maria@example.com

Expected: maria@example.com

Actual: manager@example.com

Why: the extractor returns the first email it finds.

Improvement:
Ignore emails on lines labelled as references.

### Failure 4: Years for one skill taken as the total

Input:

2 years experience in SQL
Acme 2015 - 2023

Expected: 8

Actual: 2.0

Why: a stated number of years always wins over dates,
even when it describes a single skill.

Improvement:
Skip phrases followed by "in" or "with" and a skill name.

### Failure 5: Skill the candidate does not have

Input:

No experience with Docker

Expected: no skills

Actual: Docker

Why: matching looks only at the skill word, not its context.

Improvement:
Ignore skills that follow words like "no" or "without".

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

Both datasets are synthetic, and the varied set is small.

The skill dictionary is limited. Skills such as Rust and
Kafka are missing, and "ML" is not an alias for Machine Learning.

"I excel at" is matched as the skill Excel.

Unlisted job titles above the name, such as "Growth Hacker",
can be returned as the name.

Names in Latin letters with accents work, but the Hindi example
"नाम: अर्जुन शर्मा" returns null.

## 8. What I would do with another day

1. Fix the five failures above and add a test for each.
2. Write a larger test set and keep it separate from development.
3. Use a fixed date in the evaluation so "Present" is repeatable.
4. Add more skills and aliases.
5. Support names in more scripts.
6. Compare the rules against an NER model.

## 9. Conclusion

The implementation prioritizes simplicity,
reproducibility, and explainability.

It provides a working baseline for extracting
structured information from plain-text resumes.
