# SMCP Image Analysis

A standalone **SMCP plugin** that interprets images via the [Venice](https://venice.ai) vision API. Give it an image URL and an optional prompt (e.g. “describe this image”, “extract all text (OCR)”, “what is in the top-left?”); it returns a text description or answer from a vision model.

---

## Context: Where This Fits

This repository is an **SMCP (Sanctum MCP) plugin**. SMCP is the MCP server and plugin system used in the [Sanctum OS](https://github.com/sanctumos) ecosystem. To understand how plugins are loaded, how tools are exposed, and how to run SMCP in your environment, you need the **original SMCP server and documentation**:

- **SMCP (main project):** [**github.com/sanctumos/smcp**](https://github.com/sanctumos/smcp)  
  That repo is the canonical SMCP server and plugin host. This image-analysis project is a *plugin* that you install into an existing SMCP deployment; it does not replace SMCP. Install this plugin by copying the `image_interpret/` folder into your SMCP `plugins/` directory and configuring the environment as described below.

- **MCP (Model Context Protocol):** [modelcontextprotocol.io](https://modelcontextprotocol.io/)  
  SMCP implements MCP so that agents (e.g. Letta, Cursor, or other MCP clients) can call tools. This plugin adds one such tool: image interpretation via Venice.

If you do not yet have SMCP set up, start with the [sanctumos/smcp](https://github.com/sanctumos/smcp) repository for setup, then come back here to add image analysis.

---

## Features

- **Single command:** `interpret` — send an image URL and optional prompt to a Venice vision model.
- **Configurable model:** Default is `google-gemma-3-27b-it` (low-cost vision model); you can override with any Venice vision-capable model.
- **Flexible prompts:** Omit the prompt for a generic “describe this image” response, or specify OCR, region questions, or other instructions.
- **Isolated API key:** Uses `VENICE_IMAGE_ANALYSIS_API_KEY` so it does not conflict with other Venice keys in the same environment.
- **SMCP-native:** Exposes one tool (`image_interpret__interpret`) to any MCP client connected to your SMCP server.

---

## Requirements

- **Python:** 3.9+
- **SMCP:** An existing SMCP installation (see [sanctumos/smcp](https://github.com/sanctumos/smcp)).
- **Environment variable:** `VENICE_IMAGE_ANALYSIS_API_KEY` — your Venice API key for inference. Get one at [venice.ai](https://venice.ai). This name is used so multiple Venice keys can coexist (e.g. one for image analysis, another for chat).

---

## Project Layout

| Path | Description |
|------|-------------|
| `image_interpret/` | The SMCP plugin. Copy this directory into your SMCP `plugins/` folder. |
| `image_interpret/cli.py` | Plugin entrypoint: `--describe` and `interpret` subcommand. |
| `image_interpret/__init__.py` | Package marker. |
| `tests/` | Unit, e2e, and integration tests. |
| `docs/` | Additional documentation (architecture, API details). |
| `pyproject.toml` | Project metadata and pytest config. |
| `requirements-test.txt` | Test dependencies (e.g. pytest). |

---

## Installation

1. **Get the plugin** (clone or download this repo):
   ```bash
   git clone https://github.com/sanctumos/smcp-image-analysis.git
   cd smcp-image-analysis
   ```

2. **Copy the plugin into SMCP** (replace `/path/to/smcp` with your SMCP root):
   ```bash
   cp -r image_interpret /path/to/smcp/plugins/
   chmod +x /path/to/smcp/plugins/image_interpret/cli.py
   ```

3. **Set the API key** in the environment where SMCP runs:
   ```bash
   export VENICE_IMAGE_ANALYSIS_API_KEY="your-venice-api-key"
   ```
   (Or set it in your SMCP env file, systemd unit, etc.)

4. **Restart SMCP** so it discovers the new plugin. See [sanctumos/smcp](https://github.com/sanctumos/smcp) for how you run and restart SMCP.

---

## Usage (via SMCP)

Once installed, the tool is exposed to MCP clients as **`image_interpret__interpret`**.

### Parameters

| Parameter   | Type   | Required | Description |
|------------|--------|----------|-------------|
| `image_url` | string | Yes      | Public URL of the image (e.g. from tmpfiles.org or any publicly reachable URL). |
| `prompt`    | string | No       | Instruction or question (e.g. “Describe this image”, “Extract all text (OCR)”, “What is in the top-left corner?”). If omitted, a default description prompt is used. |
| `model`     | string | No       | Venice vision model ID. Default: `google-gemma-3-27b-it`. |

### Example (from an MCP client)

- **image_url:** `https://example.com/chart.png`  
- **prompt:** `Summarize the main trend in one sentence.`  
- **model:** (omit to use default)

The plugin calls the Venice chat completions API with a multimodal user message (text + image URL) and returns the model’s reply.

### CLI (for debugging or scripting)

```bash
# Plugin description (JSON)
python image_interpret/cli.py --describe

# Run interpret (from repo root; ensure VENICE_IMAGE_ANALYSIS_API_KEY is set)
python image_interpret/cli.py interpret --image-url "https://via.placeholder.com/150" --prompt "What is in this image?"
```

---

## Configuration

- **API key:** `VENICE_IMAGE_ANALYSIS_API_KEY` must be set in the environment where the plugin runs (same process as SMCP, or the process that invokes the plugin).
- **Model:** Override per call with the `model` parameter, or change the default in `image_interpret/cli.py` (`DEFAULT_MODEL`).
- **Venice base URL:** The code uses `https://api.venice.ai/api/v1`. To use a different endpoint you would need to change `VENICE_BASE` in `cli.py`.

---

## Tests

```bash
pip install -r requirements-test.txt   # or: pip install pytest
```

| Suite        | Command                         | Notes |
|-------------|----------------------------------|-------|
| Unit        | `pytest -m unit -v`             | No network; mocks Venice API. |
| E2E         | `pytest -m e2e -v`               | Full CLI with mocked HTTP. |
| Integration | `pytest -m integration -v`       | Live Venice API; requires `VENICE_IMAGE_ANALYSIS_API_KEY`. |
| All         | `pytest tests/ -v`              | Runs unit + e2e; integration is skipped if the key is not set. |

Integration tests may return 403 if the key lacks permissions or model access.

---

## Documentation

- **This README** — overview, context, install, usage, tests, license.
- **[docs/](docs/)** — extra documentation (architecture, API behavior, contributing).

---

## License

- **Code (software):** [GNU Affero General Public License v3.0 (AGPL-3.0)](LICENSE). See [LICENSE](LICENSE) in this repository and [gnu.org/licenses/agpl-3.0.html](https://www.gnu.org/licenses/agpl-3.0.html).
- **Documentation and other non-code content:** [Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)](LICENSE-DOCS). See [LICENSE-DOCS](LICENSE-DOCS) and [creativecommons.org/licenses/by-sa/4.0](https://creativecommons.org/licenses/by-sa/4.0/).

Copyright (C) 2025 [Sanctum OS](https://github.com/sanctumos).
