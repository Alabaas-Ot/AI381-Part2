import argparse
import json
import math
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATASET = ROOT / "evaluation/golden_set/golden_set.jsonl"
PROBABILITY_TOLERANCE = 1e-9


def run_evaluation(base_url):
    cases = [
        json.loads(line)
        for line in DATASET.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    if not cases:
        raise ValueError("Golden Set is empty.")

    passed = 0
    class_matches = 0
    probability_errors = []
    failures = []

    for case in cases:
        request = urllib.request.Request(
            f"{base_url.rstrip('/')}/predict",
            data=json.dumps(case["input_data"]).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                actual = json.loads(response.read().decode("utf-8"))

            actual_class = actual.get("churn_prediction")
            actual_probability = actual.get("churn_probability")

            if type(actual_class) is not int or actual_class not in (0, 1):
                raise ValueError("Invalid churn_prediction.")

            if (
                isinstance(actual_probability, bool)
                or not isinstance(actual_probability, (int, float))
                or not math.isfinite(actual_probability)
                or not 0 <= actual_probability <= 1
            ):
                raise ValueError("Invalid churn_probability.")

            expected = case["expected"]
            expected_class = expected["churn_prediction"]
            expected_probability = expected["churn_probability"]

            if type(expected_class) is not int or expected_class not in (0, 1):
                raise ValueError("Invalid expected churn_prediction.")

            if (
                isinstance(expected_probability, bool)
                or not isinstance(expected_probability, (int, float))
                or not math.isfinite(expected_probability)
                or not 0 <= expected_probability <= 1
            ):
                raise ValueError("Invalid expected churn_probability.")

            class_match = actual_class == expected_class
            probability_error = abs(actual_probability - expected_probability)

            probability_errors.append(probability_error)

            if class_match:
                class_matches += 1

            if class_match and probability_error <= PROBABILITY_TOLERANCE:
                passed += 1
                print(f"PASS {case['id']}")
            else:
                failures.append(
                    (
                        case["id"],
                        f"class_match={class_match}, "
                        f"probability_error={probability_error:.12g}",
                    )
                )
                print(f"FAIL {case['id']}")

        except (
            urllib.error.URLError,
            TimeoutError,
            json.JSONDecodeError,
            ValueError,
            KeyError,
            TypeError,
        ) as exc:
            failures.append((case["id"], str(exc)))
            print(f"FAIL {case['id']}: {exc}")

    total = len(cases)
    mae = (
        sum(probability_errors) / len(probability_errors)
        if probability_errors
        else float("inf")
    )

    print("\n===== PART 1 GOLDEN REGRESSION SUMMARY =====")
    print(f"Total cases: {total}")
    print(f"Passed: {passed}/{total}")
    print(f"Class agreement: {class_matches}/{total} ({class_matches / total:.2%})")
    print(f"Probability MAE: {mae:.12g}")
    print(f"Maximum probability error: {max(probability_errors, default=float('inf')):.12g}")
    print(f"Tolerance: {PROBABILITY_TOLERANCE}")
    print(f"Failures: {len(failures)}")

    for case_id, reason in failures:
        print(f"FAIL DETAIL {case_id}: {reason}")

    if failures or passed != total:
        print("\nPART 1 GOLDEN REGRESSION FAILED.")
        return 1

    print("\nPART 1 GOLDEN REGRESSION PASSED.")
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Compare Part 1 API predictions against Golden Set references."
    )
    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:8002",
        help="Part 1 API base URL.",
    )
    args = parser.parse_args()

    try:
        return run_evaluation(args.base_url)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Evaluation failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
