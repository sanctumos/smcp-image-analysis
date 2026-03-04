"""
End-to-end tests: full CLI (main) with mocked Venice API.
No live network; exercises argparse and JSON output.
"""
import json
import os
import sys
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from image_interpret.cli import DEFAULT_MODEL, main


@pytest.mark.e2e
def test_main_describe_exits_zero_and_valid_json(capsys):
    with patch.object(sys, "argv", ["cli.py", "--describe"]):
        with pytest.raises(SystemExit) as exc_info:
            main()
    assert exc_info.value.code == 0
    out = capsys.readouterr().out
    parsed = json.loads(out)
    assert parsed["plugin"]["name"] == "image_interpret"
    assert "commands" in parsed


@pytest.mark.e2e
def test_main_interpret_success_mocked(capsys):
    mock_response = MagicMock()
    mock_response.read.return_value = json.dumps({
        "id": "x",
        "object": "chat.completion",
        "model": DEFAULT_MODEL,
        "choices": [{"index": 0, "message": {"role": "assistant", "content": "Done."}, "finish_reason": "stop"}],
        "usage": {},
    }).encode("utf-8")
    mock_response.__enter__ = MagicMock(return_value=mock_response)
    mock_response.__exit__ = MagicMock(return_value=False)

    with patch.dict(os.environ, {"VENICE_IMAGE_ANALYSIS_API_KEY": "key"}):
        with patch("urllib.request.urlopen", return_value=mock_response):
            with patch.object(sys, "argv", ["cli.py", "interpret", "--image-url", "https://example.com/p.jpg"]):
                with pytest.raises(SystemExit) as exc_info:
                    main()
    assert exc_info.value.code == 0
    out = capsys.readouterr().out
    parsed = json.loads(out)
    assert parsed["status"] == "success"
    assert parsed["reply"] == "Done."


@pytest.mark.e2e
def test_main_interpret_missing_api_key_exits_nonzero(capsys):
    with patch.dict(os.environ, {}, clear=False):
        if "VENICE_IMAGE_ANALYSIS_API_KEY" in os.environ:
            del os.environ["VENICE_IMAGE_ANALYSIS_API_KEY"]
        with patch.object(sys, "argv", ["cli.py", "interpret", "--image-url", "https://example.com/p.jpg"]):
            with pytest.raises(SystemExit) as exc_info:
                main()
    assert exc_info.value.code == 1
    parsed = json.loads(capsys.readouterr().out)
    assert parsed["status"] == "error"


@pytest.mark.e2e
def test_main_unknown_command_exits_nonzero(capsys):
    with patch.object(sys, "argv", ["cli.py", "unknown_cmd"]):
        with pytest.raises(SystemExit) as exc_info:
            main()
    assert exc_info.value.code != 0
