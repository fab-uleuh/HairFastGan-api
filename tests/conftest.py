import io
import os

import httpx
import pytest
from PIL import Image, ImageDraw


API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")


@pytest.fixture(scope="session")
def api_url():
    """Base URL of the running HairFastGAN API."""
    return API_BASE_URL


@pytest.fixture(scope="session")
def api(api_url):
    """httpx client pointing at the live API."""
    with httpx.Client(base_url=api_url, timeout=120.0) as client:
        yield client


@pytest.fixture(scope="session")
def face_png() -> bytes:
    """Generate a synthetic face-like 256x256 PNG for testing."""
    img = Image.new("RGB", (256, 256), color=(210, 180, 160))
    draw = ImageDraw.Draw(img)
    # Rough face shape: oval + features
    draw.ellipse([48, 28, 208, 228], fill=(220, 190, 170))
    draw.ellipse([80, 90, 110, 115], fill=(60, 40, 30))   # left eye
    draw.ellipse([146, 90, 176, 115], fill=(60, 40, 30))   # right eye
    draw.ellipse([113, 130, 143, 165], fill=(200, 170, 150))  # nose
    draw.arc([95, 160, 161, 195], start=0, end=180, fill=(150, 80, 80), width=2)
    # Dark hair on top
    draw.chord([48, 10, 208, 100], start=180, end=0, fill=(30, 20, 15))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture(scope="session")
def shape_png() -> bytes:
    """Generate a different hair shape reference image."""
    img = Image.new("RGB", (256, 256), color=(210, 180, 160))
    draw = ImageDraw.Draw(img)
    draw.ellipse([48, 28, 208, 228], fill=(220, 190, 170))
    draw.ellipse([80, 90, 110, 115], fill=(60, 40, 30))
    draw.ellipse([146, 90, 176, 115], fill=(60, 40, 30))
    draw.arc([95, 160, 161, 195], start=0, end=180, fill=(150, 80, 80), width=2)
    # Long blonde hair
    draw.chord([30, 5, 226, 120], start=180, end=0, fill=(220, 190, 100))
    draw.rectangle([30, 60, 60, 220], fill=(220, 190, 100))
    draw.rectangle([196, 60, 226, 220], fill=(220, 190, 100))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture(scope="session")
def color_png() -> bytes:
    """Generate a hair color reference image (red hair)."""
    img = Image.new("RGB", (256, 256), color=(210, 180, 160))
    draw = ImageDraw.Draw(img)
    draw.ellipse([48, 28, 208, 228], fill=(220, 190, 170))
    draw.ellipse([80, 90, 110, 115], fill=(60, 40, 30))
    draw.ellipse([146, 90, 176, 115], fill=(60, 40, 30))
    draw.arc([95, 160, 161, 195], start=0, end=180, fill=(150, 80, 80), width=2)
    # Red hair
    draw.chord([48, 10, 208, 100], start=180, end=0, fill=(180, 40, 30))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture(scope="session")
def face_jpeg() -> bytes:
    """Same face image but as JPEG."""
    img = Image.new("RGB", (256, 256), color=(210, 180, 160))
    draw = ImageDraw.Draw(img)
    draw.ellipse([48, 28, 208, 228], fill=(220, 190, 170))
    draw.ellipse([80, 90, 110, 115], fill=(60, 40, 30))
    draw.ellipse([146, 90, 176, 115], fill=(60, 40, 30))
    draw.chord([48, 10, 208, 100], start=180, end=0, fill=(30, 20, 15))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()
