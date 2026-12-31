import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.extractor import extract_resume

RESUME_DIR = ROOT / "evaluation" / "unseen_resumes"
GROUND_TRUTH_PATH = ROOT / "evaluation" / "unseen_ground_truth.json"

FIELDS = ["name", "email", "total_years_experience", "skills"]


def evaluate():
    ground_truth = json.loads(
        GROUND_TRUTH_PATH.read_text(encoding="utf-8")
    )

    correct = {field: 0 for field in FIELDS}
    tp = fp = fn = 0
    failures = []

    for case in ground_truth:
        resume_path = RESUME_DIR / case["file"]
        text = resume_path.read_text(encoding="utf-8")
        predicted = extract_resume(text)

        for field in FIELDS:
            expected = case[field]
            actual = predicted[field]

            if field == "skills":
                expected_set = set(expected)
                actual_set = set(actual)

                passed = expected_set == actual_set
                tp += len(expected_set & actual_set)
                fp += len(actual_set - expected_set)
                fn += len(expected_set - actual_set)
            else:
                passed = expected == actual

            if passed:
                correct[field] += 1
            else:
                failures.append({
                    "file": case["file"],
                    "field": field,
                    "expected": expected,
                    "actual": actual,
                })

    total = len(ground_truth)

    print("\n========== UNSEEN EVALUATION ==========")
    print(f"Total resumes: {total}")

    for field in FIELDS:
        accuracy = correct[field] / total * 100
        print(f"{field}: {correct[field]}/{total} ({accuracy:.2f}%)")

    total_correct = sum(correct.values())
    total_predictions = total * len(FIELDS)

    print(
        f"\nMicro field accuracy: "
        f"{total_correct}/{total_predictions} "
        f"({total_correct / total_predictions * 100:.2f}%)"
    )

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0
    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    print("\n========== SKILL METRICS ==========")
    print(f"True positives: {tp}")
    print(f"False positives: {fp}")
    print(f"False negatives: {fn}")
    print(f"Precision: {precision * 100:.2f}%")
    print(f"Recall: {recall * 100:.2f}%")
    print(f"F1-score: {f1 * 100:.2f}%")

    print("\n========== FAILURES ==========")
    if not failures:
        print("No failures found.")
    else:
        for failure in failures:
            print(json.dumps(failure, indent=2))


if __name__ == "__main__":
    evaluate()
