"""CLI entry point for Q-Python CI Generator."""

import click

from q_python_ci_generator.generate import generate


@click.command()
def init() -> None:
    """Initialize Q-Python CI workflow generation."""
    is_module = click.confirm("Is this a python library module?", default=True)
    has_tests = click.confirm("Does this project have tests?", default=True)
    coverage_threshold = click.prompt("Coverage threshold (in %)", default=80, type=int)
    generate(is_module=is_module, has_tests=has_tests, coverage_threshold=coverage_threshold)


if __name__ == "__main__":
    init()
