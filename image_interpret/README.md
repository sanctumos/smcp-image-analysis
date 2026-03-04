# image_interpret – SMCP plugin

Interpret an image via the Venice vision API. Pass an image URL and an optional prompt (e.g. general description, OCR, or a specific question).

## Requirements

- `VENICE_IMAGE_ANALYSIS_API_KEY` in the environment (or set where SMCP runs).

## Install

This folder is the plugin. Copy it into your SMCP `plugins/` directory and make `cli.py` executable:

```bash
cp -r image_interpret /path/to/smcp/plugins/
chmod +x /path/to/smcp/plugins/image_interpret/cli.py
```

Restart SMCP so it picks up the plugin.

## Usage (via SMCP)

The tool is exposed as `image_interpret__interpret` (or `image_interpret.interpret`).

- **image_url** (required): URL of the image (e.g. from tmpfiles.org or any public URL).
- **prompt** (optional): What to ask (e.g. “Describe this image”, “Extract all text (OCR)”, “What are the coordinates of the red button?”). If omitted, a general description is requested.
- **model** (optional): Venice vision model ID; default is `google-gemma-3-27b-it` (cheapest vision model).
