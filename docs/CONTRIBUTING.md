# Contributing

Thank you for considering contributing to the SMCP Image Analysis plugin. This document explains how to run the project, run tests, and submit changes.

## Prerequisites

- Python 3.9 or newer
- (Optional) A Venice API key in `VENICE_IMAGE_ANALYSIS_API_KEY` for integration tests

## Development setup

```bash
git clone https://github.com/sanctumos/smcp-image-analysis.git
cd smcp-image-analysis
pip install -r requirements-test.txt
```

## Running tests

- **Unit tests** (no network, fast):
  ```bash
  pytest -m unit -v
  ```
- **E2E tests** (CLI with mocked API):
  ```bash
  pytest -m e2e -v
  ```
- **Integration test** (live Venice API; requires `VENICE_IMAGE_ANALYSIS_API_KEY`):
  ```bash
  export VENICE_IMAGE_ANALYSIS_API_KEY="your-key"
  pytest -m integration -v
  ```
- **All** (unit + e2e; integration skipped if key unset):
  ```bash
  pytest tests/ -v
  ```

Coverage (optional):

```bash
pytest tests/ --cov=image_interpret --cov-report=term-missing
```

We aim to keep test coverage high; new code should include unit (and where appropriate e2e) tests.

## Code style and layout

- **Style:** Follow the existing style in the repo (e.g. 4-space indent, clear names). There is no enforced formatter in CI; keep changes consistent with the current files.
- **Imports:** Standard library first, then third-party, then local. Avoid unused imports.
- **Types:** The code uses type hints where helpful; new functions should use them for public APIs.
- **Docstrings:** Public functions and the plugin entrypoint should have brief docstrings.

## Submitting changes

1. Fork the repository on GitHub (under your account or your organization).
2. Create a branch from `main` for your change (e.g. `feature/ocr-default` or `fix/error-message`).
3. Make your changes and add or update tests as needed.
4. Run the full test suite and fix any failures.
5. Commit with clear messages (e.g. “Add optional default prompt for OCR”, “Fix missing key error message”).
6. Push your branch and open a pull request against `sanctumos/smcp-image-analysis` `main`.
7. In the PR description, explain the change and how it was tested.

By contributing, you agree that your contributions will be licensed under the same licenses as the project (AGPL-3.0 for code, CC BY-SA 4.0 for documentation).

## Reporting issues

Open an issue on GitHub: [github.com/sanctumos/smcp-image-analysis/issues](https://github.com/sanctumos/smcp-image-analysis/issues). Include:

- What you did (steps or code)
- What you expected
- What actually happened (output, error message)
- Your environment (Python version, OS, how SMCP is run, whether `VENICE_IMAGE_ANALYSIS_API_KEY` is set)

If the problem is with SMCP itself (e.g. plugin discovery, MCP transport), consider opening an issue in the main SMCP repo: [github.com/sanctumos/smcp](https://github.com/sanctumos/smcp).
