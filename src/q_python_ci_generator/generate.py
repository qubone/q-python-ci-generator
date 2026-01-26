"""Generate a Q-Python CI workflow file using Jinja2 templates."""

import logging
import tomllib
from pathlib import Path
from typing import Any

from jinja2 import Environment, PackageLoader, select_autoescape
from tomlkit import array, parse, table

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def ensure_version_file() -> None:
    """Create a VERSION file with 0.1 if it doesn't already exist."""
    version_path = Path("VERSION")

    if not version_path.exists():
        with open(version_path, "w") as f:
            f.write("0.1")
        logger.info("Created VERSION file with initial version 0.1")
    else:
        logger.info("VERSION file already exists. Skipping creation to prevent overwrite.")


def get_default_project_name() -> str | Any:
    """Return the default project name from pyproject.toml or current directory name."""
    pp_path = Path("pyproject.toml")
    if pp_path.exists():
        try:
            with open(pp_path, "rb") as f:
                data = tomllib.load(f)
                return data.get("project", {}).get("name")
        except Exception:
            pass
    return Path.cwd().name


def get_python_version() -> str | None:
    """Return the current Python version as a string."""
    python_version_path = Path(".python-version")

    if python_version_path.exists():
        with open(python_version_path, "r") as f:
            return f.read().strip()
    return None


def ensure_optional_deps() -> None:
    """Ensure optional dependencies for linting, type checking, and testing are present in pyproject.toml."""
    path = Path("pyproject.toml")
    content = path.read_text()
    doc = parse(content)

    project = doc.setdefault("project", table())
    opt_deps = project.setdefault("optional-dependencies", table())

    def ensure_group(name: str, packages: list[str]) -> None:
        if name not in opt_deps:
            arr = array()
            for pkg in packages:
                arr.append(pkg)
            opt_deps[name] = arr
            return

        # merge without duplicates
        existing = {str(x) for x in opt_deps[name]}
        for pkg in packages:
            if pkg not in existing:
                opt_deps[name].append(pkg)

    ensure_group("lint", ["ruff"])
    ensure_group("typecheck", ["mypy"])
    ensure_group("test", ["pytest", "pytest-cov"])

    path.write_text(doc.as_string())


def generate_ci_yml(project_name: str, is_module: bool, has_tests: bool, coverage_threshold: int) -> None:
    """Generate the CI workflow file."""
    project_name = get_default_project_name()

    env = Environment(
        loader=PackageLoader("q_python_ci_generator", "templates"),
        autoescape=select_autoescape(),
    )
    template = env.get_template("ci.yml.j2")
    output = template.render(
        python_version=get_python_version(),
        project_name=project_name,
        is_module=is_module,
        coverage_threshold=coverage_threshold,
    )

    target_dir = Path(".github/workflows")
    target_dir.mkdir(parents=True, exist_ok=True)

    with open(target_dir / "ci.yml", "w") as f:
        f.write(output)

    logger.info(f"Generated .github/workflows/ci.yml for {project_name}")


def generate(is_module: bool, has_tests: bool, coverage_threshold: int) -> None:
    """Generate the CI workflow file."""
    ensure_version_file()
    logger.info("Ensured VERSION file exists.")

    ensure_optional_deps()
    logger.info("Ensured optional dependencies are present.")

    if has_tests:
        logger.info("Project has tests. Including test steps in CI workflow.")
        tests_path = Path("tests")
        tests_path.mkdir(exist_ok=True)
        logger.info("Ensured tests/ directory exists.")

    project_name = get_default_project_name()

    generate_ci_yml(project_name, is_module, has_tests, coverage_threshold)

    logger.info(f"Generated CI workflow for {project_name}")
