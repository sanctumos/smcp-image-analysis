"""
Unit tests: plugin description and run_interpret with mocked Venice API.
No CLI entrypoint, no live network.
"""
import json
import os
import sys
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from image_interpret.cli import (
    DEFAULT_MODEL,
    DEFAULT_PROMPT,
    get_plugin_description,
    run_interpret,
)


@pytest.mark.unit
class TestDescribe:
    def test_returns_dict(self):
        out = get_plugin_description()
        assert isinstance(out, dict)

    def test_has_plugin_section(self):
        out = get_plugin_description()
        assert "plugin" in out
        assert out["plugin"]["name"] == "image_interpret"
        assert out["plugin"]["version"] == "0.1.0"
        assert "description" in out["plugin"]

    def test_has_commands_list(self):
        out = get_plugin_description()
        assert "commands" in out
        assert isinstance(out["commands"], list)
        assert len(out["commands"]) >= 1

    def test_interpret_command_structure(self):
        out = get_plugin_description()
        interpret = next((c for c in out["commands"] if c["name"] == "interpret"), None)
        assert interpret is not None
        assert "parameters" in interpret
        params = {p["name"]: p for p in interpret["parameters"]}
        assert "image_url" in params
        assert params["image_url"]["required"] is True
        assert params["image_url"]["type"] == "string"
        assert "prompt" in params
        assert params["prompt"]["required"] is False
        assert "model" in params
        assert params["model"]["default"] == DEFAULT_MODEL


@pytest.mark.unit
class TestRunInterpretApiKey:
    def test_missing_api_key(self):
        with patch.dict(os.environ, {}, clear=False):
            for name in ("VENICE_IMAGE_ANALYSIS_API_KEY", "VENICE_API_KEY", "VENICE_INFERENCE_KEY"):
                os.environ.pop(name, None)
        result = run_interpret("https://example.com/image.png")
        assert result["status"] == "error"
        assert "Venice API key not set" in result["error"]

    def test_empty_api_key(self):
        with patch.dict(os.environ, {"VENICE_IMAGE_ANALYSIS_API_KEY": "   "}):
            result = run_interpret("https://example.com/image.png")
        assert result["status"] == "error"
        assert "Venice API key not set" in result["error"]

    def test_falls_back_to_venice_api_key(self):
        with patch.dict(os.environ, {"VENICE_API_KEY": "test-key"}, clear=False):
            os.environ.pop("VENICE_IMAGE_ANALYSIS_API_KEY", None)
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            "choices": [{"message": {"content": "ok"}}],
            "model": DEFAULT_MODEL,
        }).encode()
        mock_resp = MagicMock()
        mock_resp.__enter__ = MagicMock(return_value=mock_response)
        mock_resp.__exit__ = MagicMock(return_value=False)
        with patch("urllib.request.urlopen", return_value=mock_resp):
            result = run_interpret("https://example.com/image.png")
        assert result["status"] == "success"


@pytest.mark.unit
class TestRunInterpretMocked:
    def test_success_mocked(self):
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            "id": "chatcmpl-test",
            "object": "chat.completion",
            "model": DEFAULT_MODEL,
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": "A red circle."},
                    "finish_reason": "stop",
                }
            ],
            "usage": {"prompt_tokens": 10, "completion_tokens": 3, "total_tokens": 13},
        }).encode("utf-8")
        mock_response.__enter__ = MagicMock(return_value=mock_response)
        mock_response.__exit__ = MagicMock(return_value=False)

        with patch.dict(os.environ, {"VENICE_IMAGE_ANALYSIS_API_KEY": "test-key"}):
            with patch("urllib.request.urlopen", return_value=mock_response):
                result = run_interpret("https://example.com/photo.jpg")

        assert result["status"] == "success"
        assert result["reply"] == "A red circle."
        assert result["model"] == DEFAULT_MODEL
        assert "usage" in result

    def test_uses_default_prompt_when_prompt_empty_mocked(self):
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            "id": "x",
            "object": "chat.completion",
            "model": DEFAULT_MODEL,
            "choices": [{"index": 0, "message": {"role": "assistant", "content": "OK"}, "finish_reason": "stop"}],
            "usage": {},
        }).encode("utf-8")
        mock_response.__enter__ = MagicMock(return_value=mock_response)
        mock_response.__exit__ = MagicMock(return_value=False)

        with patch.dict(os.environ, {"VENICE_IMAGE_ANALYSIS_API_KEY": "test-key"}):
            with patch("urllib.request.urlopen", return_value=mock_response) as m:
                result = run_interpret("https://example.com/img.png", prompt="")
        assert result["status"] == "success"
        call_args = m.call_args
        assert call_args is not None
        data = json.loads(call_args[0][0].data.decode("utf-8"))
        assert data["messages"][0]["content"][0]["text"] == DEFAULT_PROMPT

    def test_custom_prompt_and_model_mocked(self):
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            "id": "x",
            "object": "chat.completion",
            "model": "grok-41-fast",
            "choices": [{"index": 0, "message": {"role": "assistant", "content": "OCR result"}, "finish_reason": "stop"}],
            "usage": {},
        }).encode("utf-8")
        mock_response.__enter__ = MagicMock(return_value=mock_response)
        mock_response.__exit__ = MagicMock(return_value=False)

        with patch.dict(os.environ, {"VENICE_IMAGE_ANALYSIS_API_KEY": "test-key"}):
            with patch("urllib.request.urlopen", return_value=mock_response) as m:
                result = run_interpret(
                    "https://example.com/doc.png",
                    prompt="Extract all text (OCR).",
                    model="grok-41-fast",
                )
        assert result["status"] == "success"
        assert result["reply"] == "OCR result"
        assert result["model"] == "grok-41-fast"
        data = json.loads(m.call_args[0][0].data.decode("utf-8"))
        assert data["model"] == "grok-41-fast"
        assert data["messages"][0]["content"][0]["text"] == "Extract all text (OCR)."
        assert data["messages"][0]["content"][1]["image_url"]["url"] == "https://example.com/doc.png"

    def test_no_choices_in_response_mocked(self):
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({"choices": []}).encode("utf-8")
        mock_response.__enter__ = MagicMock(return_value=mock_response)
        mock_response.__exit__ = MagicMock(return_value=False)

        with patch.dict(os.environ, {"VENICE_IMAGE_ANALYSIS_API_KEY": "test-key"}):
            with patch("urllib.request.urlopen", return_value=mock_response):
                result = run_interpret("https://example.com/x.jpg")

        assert result["status"] == "error"
        assert "No choices" in result["error"]
        assert "raw" in result

    def test_network_error_mocked(self):
        with patch.dict(os.environ, {"VENICE_IMAGE_ANALYSIS_API_KEY": "test-key"}):
            with patch("urllib.request.urlopen", side_effect=OSError("Connection refused")):
                result = run_interpret("https://example.com/x.jpg")

        assert result["status"] == "error"
        assert "Connection refused" in result["error"] or "error" in result
