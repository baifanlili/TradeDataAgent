"""Batch evaluation runner placeholder."""

from pathlib import Path
import json


def main() -> None:
    cases_path = Path(__file__).with_name("cases.json")
    cases = json.loads(cases_path.read_text(encoding="utf-8"))
    print(f"Loaded {len(cases)} eval cases.")
    print("Eval runner will be implemented in v0.3.")


if __name__ == "__main__":
    main()

