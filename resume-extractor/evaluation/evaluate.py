import json
import sys

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

from src.extractor import extract_resume


ROOT = Path(__file__).resolve().parents[1]

FIELDS = [
    "name",
    "email",
    "total_years_experience",
    "skills"
]


def evaluate():

    ground_truth_path = ROOT / "data" / "ground_truth.json"

    ground_truth = json.loads(
        ground_truth_path.read_text(encoding="utf-8")
    )

    correct = {
        field: 0
        for field in FIELDS
    }

    failures = []

    total = len(ground_truth)

    for case in ground_truth:

        resume_path = (
            ROOT / "data" / "resumes" / case["file"]
        )

        resume_text = resume_path.read_text(
            encoding="utf-8"
        )

        predicted = extract_resume(resume_text)

        for field in FIELDS:

            expected = case[field]
            actual = predicted[field]

            if field == "skills":

                passed = set(expected) == set(actual)

            else:

                passed = expected == actual

            if passed:

                correct[field] += 1

            else:

                failures.append({
                    "file": case["file"],
                    "field": field,
                    "expected": expected,
                    "actual": actual
                })

    print("\n========== EVALUATION ==========")

    print(f"Total resumes: {total}")

    for field in FIELDS:

        accuracy = correct[field] / total * 100

        print(
            f"{field}: "
            f"{correct[field]}/{total} "
            f"({accuracy:.2f}%)"
        )

    total_correct = sum(correct.values())

    total_predictions = total * len(FIELDS)

    micro_accuracy = (
        total_correct / total_predictions
    ) * 100

    print(
        f"\nMicro field accuracy: "
        f"{total_correct}/{total_predictions} "
        f"({micro_accuracy:.2f}%)"
    )

    print("\n========== FAILURES ==========")

    if not failures:

        print("No failures found.")

    else:

        for failure in failures:

            print(json.dumps(failure, indent=2))


if __name__ == "__main__":
    evaluate()