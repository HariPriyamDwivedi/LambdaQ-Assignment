import re

from src.extractor import extract_name


def permissive_name_extractor(lines):
    """
    Modified approach:
    Accept any capitalized single-word heading.
    """

    for line in lines:

        candidate = line.strip()

        if re.fullmatch(r"[A-Z][a-zA-Z]+", candidate):
            return candidate

    return None


def main():

    test_input = ["RESUME"]

    expected = None

    baseline = extract_name(test_input)

    modified = permissive_name_extractor(test_input)

    baseline_accuracy = int(baseline == expected)

    modified_accuracy = int(modified == expected)

    print("Original approach:")
    print(f"Prediction: {baseline}")
    print(f"Accuracy: {baseline_accuracy}/1")

    print("\nModified approach:")
    print(f"Prediction: {modified}")
    print(f"Accuracy: {modified_accuracy}/1")


if __name__ == "__main__":
    main()