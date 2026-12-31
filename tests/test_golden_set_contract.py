from collections import Counter

import pytest

from evaluation.scripts import run_golden_set


def test_golden_set_has_approved_size_and_language_distribution():
    cases = run_golden_set.load_cases()

    run_golden_set.validate_dataset(cases)

    languages = Counter(case["language"] for case in cases)

    assert len(cases) == 40
    assert languages == Counter({"en": 30, "ar": 10})


def test_golden_set_ids_are_unique():
    cases = run_golden_set.load_cases()
    ids = [case["id"] for case in cases]

    assert len(ids) == len(set(ids))


def test_validator_rejects_duplicate_ids():
    cases = run_golden_set.load_cases()
    duplicated_cases = cases + [cases[0]]

    with pytest.raises(ValueError, match="Duplicate Golden Set IDs"):
        run_golden_set.validate_dataset(duplicated_cases)
