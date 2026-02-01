"""E2E tests for the /api/v1/hair-swap endpoint against the live API.

These tests send real images, call the real model, and validate
that the response is a valid image with correct properties.
"""

import io

import httpx
import pytest
from PIL import Image


@pytest.mark.model
class TestHairSwapSuccess:
    """Tests that verify successful hair swap produces valid images.

    These require the HairFastGAN model to be loaded (run inside Docker with GPU).
    Skip with: pytest -m "not model"
    """

    def test_swap_returns_200(self, api: httpx.Client, face_png, shape_png, color_png):
        r = api.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.png", face_png, "image/png"),
                "shape": ("shape.png", shape_png, "image/png"),
                "color": ("color.png", color_png, "image/png"),
            },
        )
        assert r.status_code == 200

    def test_swap_returns_png_content_type(self, api: httpx.Client, face_png, shape_png, color_png):
        r = api.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.png", face_png, "image/png"),
                "shape": ("shape.png", shape_png, "image/png"),
                "color": ("color.png", color_png, "image/png"),
            },
        )
        assert "image/png" in r.headers["content-type"]

    def test_swap_result_is_valid_image(self, api: httpx.Client, face_png, shape_png, color_png):
        r = api.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.png", face_png, "image/png"),
                "shape": ("shape.png", shape_png, "image/png"),
                "color": ("color.png", color_png, "image/png"),
            },
        )
        img = Image.open(io.BytesIO(r.content))
        assert img.format == "PNG"
        assert img.mode in ("RGB", "RGBA")

    def test_swap_result_has_reasonable_dimensions(self, api: httpx.Client, face_png, shape_png, color_png):
        r = api.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.png", face_png, "image/png"),
                "shape": ("shape.png", shape_png, "image/png"),
                "color": ("color.png", color_png, "image/png"),
            },
        )
        img = Image.open(io.BytesIO(r.content))
        w, h = img.size
        assert w >= 64, f"Result too narrow: {w}px"
        assert h >= 64, f"Result too short: {h}px"
        assert w <= 4096, f"Result too wide: {w}px"
        assert h <= 4096, f"Result too tall: {h}px"

    def test_swap_result_not_empty(self, api: httpx.Client, face_png, shape_png, color_png):
        r = api.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.png", face_png, "image/png"),
                "shape": ("shape.png", shape_png, "image/png"),
                "color": ("color.png", color_png, "image/png"),
            },
        )
        assert len(r.content) > 1000, "Response image suspiciously small"

    def test_swap_same_shape_and_color(self, api: httpx.Client, face_png, shape_png):
        """Using the same image for shape and color should work."""
        r = api.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.png", face_png, "image/png"),
                "shape": ("ref.png", shape_png, "image/png"),
                "color": ("ref.png", shape_png, "image/png"),
            },
        )
        assert r.status_code == 200
        img = Image.open(io.BytesIO(r.content))
        assert img.format == "PNG"

    def test_swap_with_jpeg_input(self, api: httpx.Client, face_jpeg, shape_png, color_png):
        """JPEG input should be accepted."""
        r = api.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.jpg", face_jpeg, "image/jpeg"),
                "shape": ("shape.png", shape_png, "image/png"),
                "color": ("color.png", color_png, "image/png"),
            },
        )
        assert r.status_code == 200
        img = Image.open(io.BytesIO(r.content))
        assert img.format == "PNG"

    def test_swap_result_differs_from_input(self, api: httpx.Client, face_png, shape_png, color_png):
        """The output image should not be identical to any input."""
        r = api.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.png", face_png, "image/png"),
                "shape": ("shape.png", shape_png, "image/png"),
                "color": ("color.png", color_png, "image/png"),
            },
        )
        assert r.content != face_png
        assert r.content != shape_png
        assert r.content != color_png


class TestHairSwapValidation:
    """Tests for input validation (no model needed — fast)."""

    def test_missing_face_returns_422(self, api: httpx.Client, shape_png, color_png):
        r = api.post(
            "/api/v1/hair-swap",
            files={
                "shape": ("shape.png", shape_png, "image/png"),
                "color": ("color.png", color_png, "image/png"),
            },
        )
        assert r.status_code == 422

    def test_missing_shape_returns_422(self, api: httpx.Client, face_png, color_png):
        r = api.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.png", face_png, "image/png"),
                "color": ("color.png", color_png, "image/png"),
            },
        )
        assert r.status_code == 422

    def test_missing_color_returns_422(self, api: httpx.Client, face_png, shape_png):
        r = api.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.png", face_png, "image/png"),
                "shape": ("shape.png", shape_png, "image/png"),
            },
        )
        assert r.status_code == 422

    def test_no_files_returns_422(self, api: httpx.Client):
        r = api.post("/api/v1/hair-swap")
        assert r.status_code == 422

    def test_text_file_rejected(self, api: httpx.Client, shape_png, color_png):
        r = api.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.txt", b"not an image", "text/plain"),
                "shape": ("shape.png", shape_png, "image/png"),
                "color": ("color.png", color_png, "image/png"),
            },
        )
        assert r.status_code == 400
        assert "must be an image" in r.json()["detail"]

    def test_unsupported_extension_rejected(self, api: httpx.Client, face_png, shape_png, color_png):
        r = api.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.bmp", face_png, "image/bmp"),
                "shape": ("shape.png", shape_png, "image/png"),
                "color": ("color.png", color_png, "image/png"),
            },
        )
        assert r.status_code == 400
        assert "unsupported format" in r.json()["detail"]

    def test_oversized_file_rejected(self, api: httpx.Client, shape_png, color_png):
        """A file exceeding MAX_FILE_SIZE_MB should be rejected."""
        # 11 MB of zeros (default limit is 10 MB)
        huge = b"\x00" * (11 * 1024 * 1024)
        r = api.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.png", huge, "image/png"),
                "shape": ("shape.png", shape_png, "image/png"),
                "color": ("color.png", color_png, "image/png"),
            },
        )
        assert r.status_code == 400
        assert "too large" in r.json()["detail"].lower()


class TestCORSE2E:
    def test_cors_allows_any_origin(self, api: httpx.Client):
        r = api.options(
            "/api/v1/hair-swap",
            headers={
                "Origin": "https://my-external-site.com",
                "Access-Control-Request-Method": "POST",
            },
        )
        assert r.headers.get("access-control-allow-origin") in ("*", "https://my-external-site.com")
