#!/usr/bin/env python3
"""
SMCP plugin: image_interpret – interpret an image via Venice vision API.

Pass an image URL and optional prompt (e.g. general description, OCR, specific question).
Default vision model is qwen3-vl-235b-a22b (Venice): strong OCR and scene detail at moderate cost.
Override with model= for cheaper (e.g. grok-41-fast) or heavier analysis (e.g. gemini-3-flash-preview).

Copyright (C) 2025 Sanctum OS (https://github.com/sanctumos)
This program is free software: you can redistribute it and/or modify it under
the terms of the GNU Affero General Public License as published by the Free
Software Foundation, either version 3 of the License, or (at your option) any
later version. See <https://www.gnu.org/licenses/>.
"""

import argparse
import json
import os
import sys
from typing import Any, Dict, List

DEFAULT_MODEL = "qwen3-vl-235b-a22b"
DEFAULT_PROMPT = "Describe this image in detail."
VENICE_BASE = "https://api.venice.ai/api/v1"
_VENICE_KEY_ENV_NAMES = (
    "VENICE_IMAGE_ANALYSIS_API_KEY",
    "VENICE_API_KEY",
    "VENICE_INFERENCE_KEY",
)


def _venice_api_key() -> str:
    """Resolve Venice Bearer token (same inference key Mark uses across Venice surfaces)."""
    for name in _VENICE_KEY_ENV_NAMES:
        value = (os.environ.get(name) or "").strip()
        if value:
            return value
    return ""


def get_plugin_description() -> Dict[str, Any]:
    """Return structured plugin description for SMCP --describe."""
    return {
        "contract_version": "1.0",
        "plugin": {
            "name": "image_interpret",
            "version": "0.1.0",
            "description": "Interpret an image via Venice vision API. Pass image URL and optional prompt (e.g. description, OCR, specific question).",
        },
        "commands": [
            {
                "name": "interpret",
                "description": "Send an image URL to Venice vision model; optional prompt for specific task (e.g. 'Extract all text (OCR)', 'What is in the top-left corner?').",
                "parameters": [
                    {
                        "name": "image_url",
                        "type": "string",
                        "description": "URL of the image to interpret (must be publicly accessible or data URL).",
                        "required": True,
                        "default": None,
                    },
                    {
                        "name": "prompt",
                        "type": "string",
                        "description": "Optional instruction or question (e.g. general description, OCR, coordinates, specific detail). If omitted, a general description is requested.",
                        "required": False,
                        "default": None,
                    },
                    {
                        "name": "model",
                        "type": "string",
                        "description": "Venice vision model ID (default: qwen3-vl-235b-a22b).",
                        "required": False,
                        "default": DEFAULT_MODEL,
                    },
                ],
            },
        ],
    }


def run_interpret(
    image_url: str,
    prompt: str | None = None,
    model: str | None = None,
) -> Dict[str, Any]:
    """Call Venice chat completions with image + optional prompt; return response or error."""
    api_key = _venice_api_key()
    if not api_key:
        return {
            "status": "error",
            "error": (
                "Venice API key not set. Export one of: "
                + ", ".join(_VENICE_KEY_ENV_NAMES)
            ),
        }

    model = model or DEFAULT_MODEL
    text = (prompt or "").strip() or DEFAULT_PROMPT

    # Multimodal user message: content as array (OpenAI-style for vision)
    content: List[Dict[str, Any]] = [
        {"type": "text", "text": text},
        {"type": "image_url", "image_url": {"url": image_url}},
    ]
    messages = [{"role": "user", "content": content}]

    try:
        import urllib.request
        import urllib.error

        url = f"{VENICE_BASE.rstrip('/')}/chat/completions"
        data = json.dumps({
            "model": model,
            "messages": messages,
            "temperature": 0.3,
            "max_completion_tokens": 2048,
        }).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            method="POST",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "User-Agent": "smcp-image-analysis/0.1.0 (Venice vision plugin; https://github.com/sanctumos/smcp-image-analysis)",
            },
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            out = json.load(resp)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        try:
            err_obj = json.loads(body)
            msg = err_obj.get("issues", [{}])[0].get("message", body) if isinstance(err_obj.get("issues"), list) else body
        except (json.JSONDecodeError, IndexError, TypeError):
            msg = body or str(e)
        return {"status": "error", "error": f"HTTP {e.code}: {msg}"}
    except Exception as e:
        return {"status": "error", "error": str(e)}

    choices = out.get("choices") or []
    if not choices:
        return {"status": "error", "error": "No choices in Venice response.", "raw": out}
    msg = choices[0].get("message") or {}
    reply = msg.get("content") or ""
    return {
        "status": "success",
        "reply": reply,
        "model": out.get("model", model),
        "usage": out.get("usage"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Image interpret SMCP plugin – interpret image via Venice vision API."
    )
    parser.add_argument("--describe", action="store_true", help="Output plugin description in JSON")
    subparsers = parser.add_subparsers(dest="command", help="Commands")

    p_interpret = subparsers.add_parser("interpret", help="Interpret image at URL with optional prompt")
    p_interpret.add_argument("--image-url", required=True, dest="image_url", help="Image URL")
    p_interpret.add_argument("--prompt", default=None, help="Optional prompt (e.g. OCR, specific question)")
    p_interpret.add_argument("--model", default=None, help=f"Vision model (default: {DEFAULT_MODEL})")

    args = parser.parse_args()

    if args.describe:
        print(json.dumps(get_plugin_description(), indent=2))
        sys.exit(0)

    if not args.command:
        parser.print_help()
        sys.exit(1)

    if args.command == "interpret":
        result = run_interpret(
            image_url=args.image_url,
            prompt=args.prompt,
            model=args.model,
        )
    else:
        result = {"status": "error", "error": f"Unknown command: {args.command}"}

    print(json.dumps(result))
    sys.exit(0 if result.get("status") == "success" else 1)


if __name__ == "__main__":
    main()
