# SMCP Image Analysis

Standalone SMCP plugin for image interpretation via the Venice vision API. Pass an image URL and optional prompt (e.g. description, OCR, specific question).

## Project layout

- **`image_interpret/`** – The SMCP plugin. Copy this folder into your SMCP `plugins/` directory.

## Requirements

- `VENICE_IMAGE_ANALYSIS_API_KEY` in the environment where SMCP runs.

## Install

Copy the plugin folder into your SMCP plugins directory and make the CLI executable:

```bash
cp -r image_interpret /path/to/smcp/plugins/
chmod +x /path/to/smcp/plugins/image_interpret/cli.py
```

Restart SMCP so it discovers the plugin.

## Usage (via SMCP)

The tool is exposed as **`image_interpret__interpret`**.

- **image_url** (required): URL of the image (e.g. from tmpfiles.org or any public URL).
- **prompt** (optional): What to ask (e.g. “Describe this image”, “Extract all text (OCR)”, “What is in the top-left corner?”). If omitted, a general description is requested.
- **model** (optional): Venice vision model ID; default is `google-gemma-3-27b-it` (cheapest vision model).

## Tests

```bash
pip install -r requirements-test.txt   # or: pip install pytest
```

- **Unit** (no network): `pytest -m unit -v`
- **E2E** (CLI with mocked API): `pytest -m e2e -v`
- **Integration** (live Venice API): set `VENICE_IMAGE_ANALYSIS_API_KEY`, then `pytest -m integration -v` (403 may indicate key permissions or model access).

Run everything (integration skipped if no key): `pytest tests/ -v`

## License

Same as Sanctum / your preference.
