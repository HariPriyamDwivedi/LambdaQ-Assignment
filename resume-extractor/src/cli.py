import argparse
import json

from pathlib import Path

from src.extractor import extract_resume


def main():

    parser = argparse.ArgumentParser(
        description="Resume Information Extractor"
    )

    parser.add_argument(
        "resume",
        help="Path to plain-text resume"
    )

    args = parser.parse_args()

    resume_path = Path(args.resume)

    if not resume_path.exists():
        parser.error("Resume file does not exist")

    if not resume_path.is_file():
        parser.error("Resume path is not a file")

    text = resume_path.read_text(
        encoding="utf-8"
    )

    result = extract_resume(text)

    print(
        json.dumps(
            result,
            indent=2
        )
    )


if __name__ == "__main__":
    main()
