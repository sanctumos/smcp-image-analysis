# Architecture

This document describes how the SMCP Image Analysis plugin is structured and how it integrates with SMCP and the Venice API.

## Overview

The plugin is a single Python package, `image_interpret`, that SMCP loads as a subprocess plugin. It exposes one command, `interpret`, which sends an image URL and optional text prompt to the Venice chat completions API (vision) and returns the model’s reply.

## Components

### 1. Plugin entrypoint: `cli.py`

- **`--describe`**  
  Prints a JSON description of the plugin (name, version, commands, parameters). SMCP calls this to discover the tool and its schema.

- **`interpret`**  
  Subcommand that:
  1. Reads `VENICE_IMAGE_ANALYSIS_API_KEY` from the environment.
  2. Builds a multimodal user message: `[{ "type": "text", "text": "<prompt>" }, { "type": "image_url", "image_url": { "url": "<image_url>" } }]`.
  3. POSTs to `https://api.venice.ai/api/v1/chat/completions` with `Authorization: Bearer <key>`.
  4. Parses the first choice’s `message.content` and returns it in a structured result (`status`, `reply`, `model`, `usage`).

All output is JSON so SMCP and MCP clients can parse it reliably.

### 2. SMCP integration

- SMCP expects plugins under `plugins/<name>/` with an executable `cli.py` (or equivalent).
- It invokes `cli.py --describe` to get the tool schema and `cli.py interpret --image-url ... [--prompt ...] [--model ...]` to run the tool.
- The tool is exposed to MCP clients as `image_interpret__interpret` (plugin name + command name).

No SMCP-specific Python imports are required; the contract is CLI and JSON.

### 3. Venice API

- **Endpoint:** `POST https://api.venice.ai/api/v1/chat/completions`
- **Auth:** `Authorization: Bearer <VENICE_IMAGE_ANALYSIS_API_KEY>`
- **Body:** OpenAI-style chat payload with `model`, `messages` (user message with `content` array mixing `text` and `image_url`), `temperature`, `max_completion_tokens`.
- **Response:** Standard chat completion with `choices[].message.content` as the reply text.

The plugin uses a dedicated env var (`VENICE_IMAGE_ANALYSIS_API_KEY`) so it can coexist with other Venice keys (e.g. for other SMCP plugins or services).

## Data flow

1. MCP client calls tool `image_interpret__interpret` with `image_url`, optional `prompt`, optional `model`.
2. SMCP maps that to `cli.py interpret --image-url <url> [--prompt <prompt>] [--model <model>]`.
3. `cli.py` reads env, builds the request, calls Venice, parses the response.
4. Result JSON (e.g. `{"status": "success", "reply": "...", "model": "..."}`) is printed to stdout.
5. SMCP returns that result to the MCP client.

## Error handling

- Missing or empty `VENICE_IMAGE_ANALYSIS_API_KEY`: returns `{"status": "error", "error": "VENICE_IMAGE_ANALYSIS_API_KEY environment variable is not set."}`.
- HTTP or network errors: caught and returned as `{"status": "error", "error": "<message>"}`.
- Empty `choices` in the Venice response: `{"status": "error", "error": "No choices in Venice response.", "raw": ...}`.

Exit codes: 0 for success, 1 for application error (e.g. missing key or API failure), 2 for invalid arguments (e.g. unknown subcommand).

## Testing layout

- **Unit:** `get_plugin_description()` and `run_interpret()` with mocked `urllib.request.urlopen`; no network.
- **E2E:** `main()` with mocked HTTP; exercises argparse and JSON output.
- **Integration:** One test that calls the real Venice API when `VENICE_IMAGE_ANALYSIS_API_KEY` is set; otherwise skipped.

See the main [README](../README.md) and [CONTRIBUTING.md](CONTRIBUTING.md) for how to run each suite.
