# q-python-ci-generator

A tool to standardize GitHub Actions across our Python modules using uv.

## Installation
```bash
uv add git+https://github.com/qubone/q-python-ci-generator.git@main --group ci

```

## Usage
```bash
uv run q-ci-generator

```
Answer prompted questions:
- Is this a python library module? Y/n
- Does this project have tests? Y/n
- Coverage threshold (in %)

Then commit the generated .github/workflows/ci.yml file to enable the CI flow.
