import argparse
import json
import math
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATASET = ROOT / "evaluation/golden_set/golden_set.jsonl"

REQUIRED_FIELDS = {
    "tenure_months",
    "monthly_fee",
    "support_calls",
    "contract",
    "internet_service",
}
VALID_CONTRACTS = {"month-to-month", "one-year", "two-year"}
VALID_INTERNET = {"fiber", "dsl", "none"}
PROBABILITY_TOLERANCE = 1e-6


def load_cases():
    cases = []

    for line_number, line in enumerate(
        DATASET.read_text(encoding="utf-8").splitlines(), 1
    ):
        if not line.strip():
            continue

        try:
            case = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Line {line_number}: invalid JSON: {exc}") from exc

        if not isinstance(case, dict):
            raise ValueError(f"Line {line_number}: expected a JSON object.")

        required = {"id", "language", "question", "input_data", "expected"}
        if not required.issubset(case):
            raise ValueError(
                f"Line {line_number}: missing fields {required - case.keys()}"
            )

        if not isinstance(case["id"], str) or not case["id"].strip():
            raise ValueError(f"Line {line_number}: invalid case ID.")

        if case["language"] not in {"en", "ar"}:
            raise ValueError(f"Line {line_number}: invalid language.")

        if not isinstance(case["question"], str) or not case["question"].strip():
            raise ValueError(f"Line {line_number}: empty question.")

        data = case["input_data"]
        if not isinstance(data, dict) or set(data) != REQUIRED_FIELDS:
            raise ValueError(f"Line {line_number}: invalid input_data fields.")

        if type(data["tenure_months"]) is not int or data["tenure_months"] < 0:
            raise ValueError(f"Line {line_number}: invalid tenure_months.")

        if type(data["support_calls"]) is not int or data["support_calls"] < 0:
            raise ValueError(f"Line {line_number}: invalid support_calls.")

        fee = data["monthly_fee"]
        if (
            isinstance(fee, bool)
            or not isinstance(fee, (int, float))
            or not math.isfinite(fee)
            or fee < 0
        ):
            raise ValueError(f"Line {line_number}: invalid monthly_fee.")

        if data["contract"] not in VALID_CONTRACTS:
            raise ValueError(f"Line {line_number}: invalid contract.")

        if data["internet_service"] not in VALID_INTERNET:
            raise ValueError(f"Line {line_number}: invalid internet_service.")

        expected = case["expected"]
        if not isinstance(expected, dict):
            raise ValueError(f"Line {line_number}: expected must be an object.")

        if type(expected.get("churn_prediction")) is not int or expected["churn_prediction"] not in (0, 1):
            raise ValueError(f"Line {line_number}: invalid expected class.")

        probability = expected.get("churn_probability")
        if (
            isinstance(probability, bool)
            or not isinstance(probability, (int, float))
            or not math.isfinite(probability)
            or not 0 <= probability <= 1
        ):
            raise ValueError(f"Line {line_number}: invalid expected probability.")

        cases.append(case)

    return cases


def validate_dataset(cases):
    ids = [case["id"] for case in cases]

    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate Golden Set IDs.")

    arabic = sum(case["language"] == "ar" for case in cases)
    english = sum(case["language"] == "en" for case in cases)

    if len(cases) < 20:
        raise ValueError(f"Expected at least 20 cases; found {len(cases)}.")
    if arabic < 5:
        raise ValueError(f"Expected at least 5 Arabic cases; found {arabic}.")
    if english < 1:
        raise ValueError("At least one English case is required.")

    print(
        f"Dataset validation passed: {len(cases)} cases "
        f"({english} English, {arabic} Arabic), all with reference predictions."
    )


def run_live(cases, base_url):
    passed = 0
    class_matches = 0
    failed = []
    probability_errors = []
    language_results = {
        "en": {"passed": 0, "total": 0},
        "ar": {"passed": 0, "total": 0},
    }

    for case in cases:
        language_results[case["language"]]["total"] += 1

        payload = json.dumps({
            "message": case["question"],
            "input_data": case["input_data"],
        }).encode("utf-8")

        request = urllib.request.Request(
            f"{base_url.rstrip('/')}/api/v1/agent",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                result = json.loads(response.read().decode("utf-8"))

            calls = result.get("tool_calls", [])
            if (
                result.get("status") != "success"
                or result.get("guardrails", {}).get("passed") is not True
                or len(calls) != 1
                or calls[0].get("name") != "part1_model"
                or calls[0].get("status") != "success"
            ):
                failed.append((case["id"], "Agent, guardrail, or tool-call failure"))
                continue

            prediction = calls[0].get("result")
            if not isinstance(prediction, dict):
                failed.append((case["id"], "Missing prediction result"))
                continue

            actual_class = prediction.get("churn_prediction")
            actual_probability = prediction.get("churn_probability")

            if (
                type(actual_class) is not int
                or actual_class not in (0, 1)
                or isinstance(actual_probability, bool)
                or not isinstance(actual_probability, (int, float))
                or not math.isfinite(actual_probability)
                or not 0 <= actual_probability <= 1
            ):
                failed.append((case["id"], "Invalid prediction values"))
                continue

            expected = case["expected"]
            class_match = actual_class == expected["churn_prediction"]
            probability_error = abs(
                actual_probability - expected["churn_probability"]
            )
            probability_match = probability_error <= PROBABILITY_TOLERANCE
            probability_errors.append(probability_error)

            if class_match:
                class_matches += 1

            if class_match and probability_match:
                passed += 1
                language_results[case["language"]]["passed"] += 1
                print(f"PASS {case['id']} ({case['language']})")
            else:
                failed.append((
                    case["id"],
                    f"class_match={class_match}, probability_error={probability_error:.8f}",
                ))

        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            failed.append((case["id"], str(exc)))

    total = len(cases)
    mae = sum(probability_errors) / len(probability_errors) if probability_errors else 0

    print(f"\nClass agreement: {class_matches}/{total} ({class_matches / total:.1%})")
    print(f"Exact reference agreement: {passed}/{total} ({passed / total:.1%})")
    mae_display = f"{mae:.8f}" if probability_errors else "N/A"
    print(f"Probability MAE across valid responses: {mae_display}")

    for language, stats in language_results.items():
        rate = stats["passed"] / stats["total"] if stats["total"] else 0
        print(
            f"{language.upper()}: {stats['passed']}/{stats['total']} "
            f"({rate:.1%})"
        )

    if failed:
        for case_id, reason in failed:
            print(f"FAIL {case_id}: {reason}")
        return 1

    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Validate and evaluate the Part 2 Golden Set."
    )
    parser.add_argument(
        "--live",
        action="store_true",
        help="Evaluate against a running Agent API.",
    )
    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:8010",
        help="Agent API base URL.",
    )
    args = parser.parse_args()

    try:
        cases = load_cases()
        validate_dataset(cases)
    except (OSError, ValueError) as exc:
        print(f"Golden Set validation failed: {exc}", file=sys.stderr)
        return 1

    if args.live:
        return run_live(cases, args.base_url)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
