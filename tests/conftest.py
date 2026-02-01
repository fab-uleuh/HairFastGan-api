import io
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from PIL import Image


@pytest.fixture
def mock_hair_swap_service():
    """Mock the hair swap service to avoid loading the actual model."""
    with patch("app.routes.swap_hair") as mock_swap, \
         patch("app.routes.is_model_loaded") as mock_loaded:
        mock_loaded.return_value = True
        yield mock_swap, mock_loaded


@pytest.fixture
def client(mock_hair_swap_service):
    """Create a test client with mocked model."""
    mock_swap, _ = mock_hair_swap_service

    # Create a real output image for the mock to return
    output_dir = Path("/tmp/test_outputs")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "test_result.png"

    img = Image.new("RGB", (256, 256), color=(255, 128, 64))
    img.save(str(output_path))

    mock_swap.return_value = output_path

    with patch("app.hair_swap_service.warmup_model"):
        from app.main import app
        with TestClient(app) as c:
            yield c

    # Cleanup
    if output_path.exists():
        output_path.unlink()


@pytest.fixture
def sample_image_bytes():
    """Generate a sample PNG image as bytes."""
    img = Image.new("RGB", (256, 256), color=(100, 150, 200))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.getvalue()


@pytest.fixture
def sample_jpeg_bytes():
    """Generate a sample JPEG image as bytes."""
    img = Image.new("RGB", (256, 256), color=(200, 100, 50))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    buf.seek(0)
    return buf.getvalue()
