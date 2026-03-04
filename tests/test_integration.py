"""
Integration tests: live Venice API. Skip when VENICE_IMAGE_ANALYSIS_API_KEY is not set.
Run with: pytest -m integration
Set VENICE_IMAGE_ANALYSIS_API_KEY to your Venice API key.
"""
import os
import pytest

TEST_IMAGE_URL = "https://via.placeholder.com/150"


def _has_venice_key() -> bool:
    key = os.environ.get("VENICE_IMAGE_ANALYSIS_API_KEY") or ""
    return bool(key.strip())


@pytest.mark.integration
@pytest.mark.skipif(
    not _has_venice_key(),
    reason="VENICE_IMAGE_ANALYSIS_API_KEY not set; skipping live API test",
)
def test_interpret_live_api():
    """Call real Venice API with a public image URL."""
    from image_interpret.cli import run_interpret

    result = run_interpret(
        image_url=TEST_IMAGE_URL,
        prompt="In one sentence, what is in this image?",
    )
    assert result["status"] == "success", result.get("error", result)
    assert "reply" in result
    assert isinstance(result["reply"], str)
    assert len(result["reply"]) > 0
