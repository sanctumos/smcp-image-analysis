# image_interpret – SMCP plugin

Interpret an image via the Venice vision API. Pass an image URL and an optional prompt (e.g. general description, OCR, or a specific question).

This plugin is part of [smcp-image-analysis](https://github.com/sanctumos/smcp-image-analysis). It runs in the context of [SMCP](https://github.com/sanctumos/smcp) (the Sanctum MCP server). Copy this folder into your SMCP `plugins/` directory.

## Requirements

- `VENICE_IMAGE_ANALYSIS_API_KEY` in the environment (or set where SMCP runs).

## Install

This folder is the plugin. Copy it into your SMCP `plugins/` directory and make `cli.py` executable:

```bash
cp -r image_interpret /path/to/smcp/plugins/
chmod +x /path/to/smcp/plugins/image_interpret/cli.py
```

Restart SMCP so it picks up the plugin. See the [main repository README](https://github.com/sanctumos/smcp-image-analysis) for full documentation.

## Usage (via SMCP)

The tool is exposed as `image_interpret__interpret`.

- **image_url** (required): URL of the image (e.g. from tmpfiles.org or any public URL).
- **prompt** (optional): What to ask (e.g. “Describe this image”, “Extract all text (OCR)”, “What are the coordinates of the red button?”). If omitted, a general description is requested.
- **model** (optional): Venice vision model ID; default is `qwen3-vl-235b-a22b` (balanced OCR/detail vs cost on Venice).
