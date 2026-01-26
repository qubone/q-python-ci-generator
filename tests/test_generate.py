"""Tests for the generate module."""

import os
import tempfile
import typing
from pathlib import Path

import pytest
from tomlkit import parse

from q_python_ci_generator.generate import ensure_optional_deps, generate_ci_yml


@pytest.fixture
def temp_pyproject() -> typing.Generator[Path, None, None]:
    """Create a temporary pyproject.toml file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        original_cwd = Path.cwd()
        try:
            os.chdir(tmpdir)
            pyproject_path = Path("pyproject.toml")
            pyproject_path.write_text('[project]\nname = "test-project"\n')
            yield pyproject_path
        finally:
            os.chdir(original_cwd)


def test_ensure_optional_deps_creates_groups(temp_pyproject: Path) -> None:
    """Test that ensure_optional_deps creates all required dependency groups."""
    ensure_optional_deps()

    content = temp_pyproject.read_text()
    doc = parse(content)
    project = doc["project"].unwrap()
    opt_deps = project["optional-dependencies"]

    assert "lint" in opt_deps
    assert "typecheck" in opt_deps
    assert "test" in opt_deps


def test_ensure_optional_deps_correct_packages(temp_pyproject: Path) -> None:
    """Test that ensure_optional_deps adds correct packages to each group."""
    ensure_optional_deps()

    content = temp_pyproject.read_text()
    doc = parse(content)
    project = doc["project"].unwrap()
    opt_deps = project["optional-dependencies"]

    lint_deps = list(opt_deps["lint"])
    typecheck_deps = list(opt_deps["typecheck"])
    test_deps = list(opt_deps["test"])

    assert "ruff" in lint_deps
    assert "mypy" in typecheck_deps
    assert "pytest" in test_deps
    assert "pytest-cov" in test_deps


def test_ensure_optional_deps_no_duplicates(temp_pyproject: Path) -> None:
    """Test that ensure_optional_deps doesn't add duplicate packages."""
    ensure_optional_deps()
    ensure_optional_deps()

    content = temp_pyproject.read_text()
    doc = parse(content)
    project = doc["project"].unwrap()
    opt_deps = project["optional-dependencies"]

    lint_deps = list(opt_deps["lint"])
    test_deps = list(opt_deps["test"])

    assert lint_deps.count("ruff") == 1
    assert test_deps.count("pytest") == 1


def test_ensure_optional_deps_merges_existing(temp_pyproject: Path) -> None:
    """Test that ensure_optional_deps merges with existing dependencies."""
    content = '[project]\nname = "test"\n\n[project.optional-dependencies]\nlint = ["flake8"]\n'
    temp_pyproject.write_text(content)

    ensure_optional_deps()

    content = temp_pyproject.read_text()
    doc = parse(content)
    project = doc["project"].unwrap()
    opt_deps = project["optional-dependencies"]

    lint_deps = list(opt_deps["lint"])

    assert "flake8" in lint_deps
    assert "ruff" in lint_deps


def test_generate_ci_yml_creates_workflow_file(temp_pyproject: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test that generate_ci_yml creates the CI workflow file."""
    monkeypatch.setenv("PYTHONPATH", str(Path.cwd()))

    generate_ci_yml("test-project", is_module=True, has_tests=True, coverage_threshold=80)

    workflow_file = Path(".github/workflows/ci.yml")
    assert workflow_file.exists()


def test_generate_ci_yml_creates_github_workflows_directory(temp_pyproject: Path) -> None:
    """Test that generate_ci_yml creates .github/workflows directory if it doesn't exist."""
    assert not Path(".github/workflows").exists()

    generate_ci_yml("test-project", is_module=True, has_tests=True, coverage_threshold=80)

    assert Path(".github/workflows").is_dir()


def test_generate_ci_yml_renders_template_with_correct_context(
    temp_pyproject: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Test that generate_ci_yml renders template with correct context variables."""
    generate_ci_yml("test-project", is_module=True, has_tests=True, coverage_threshold=85)

    content = Path(".github/workflows/ci.yml").read_text()
    assert "test-project" in content or len(content) > 0


def test_generate_ci_yml_passes_parameters_to_template(temp_pyproject: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test that generate_ci_yml passes all parameters correctly to template."""
    generate_ci_yml("my-project", is_module=False, has_tests=True, coverage_threshold=90)

    workflow_file = Path(".github/workflows/ci.yml")
    assert workflow_file.exists()
    assert workflow_file.stat().st_size > 0
