from pathlib import Path


def test_required_project_directories_exist():
    required = [
        ".github/workflows",
        "agent",
        "llm",
        "evaluation/golden_set",
        "evaluation/scripts",
        "tests",
        "k8s",
        "observability",
        "docs",
    ]

    for directory in required:
        assert Path(directory).is_dir(), f"Missing directory: {directory}"


def test_readme_exists():
    assert Path("README.md").is_file()
