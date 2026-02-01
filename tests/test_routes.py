"""Tests for the HairFastGAN API routes."""

import io
from pathlib import Path
from unittest.mock import patch

import pytest
from PIL import Image


class TestRootEndpoint:
    def test_root_returns_api_info(self, client):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "HairFastGAN API"
        assert data["version"] == "1.0.0"
        assert "docs" in data
        assert "health" in data


class TestHealthEndpoint:
    def test_health_check_returns_healthy(self, client):
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["model_loaded"] is True

    def test_health_check_model_not_loaded(self, client, mock_hair_swap_service):
        _, mock_loaded = mock_hair_swap_service
        mock_loaded.return_value = False

        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["model_loaded"] is False


class TestHairSwapEndpoint:
    def test_successful_hair_swap(self, client, sample_image_bytes):
        response = client.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.png", sample_image_bytes, "image/png"),
                "shape": ("shape.png", sample_image_bytes, "image/png"),
                "color": ("color.png", sample_image_bytes, "image/png"),
            },
        )
        assert response.status_code == 200
        assert response.headers["content-type"] == "image/png"

    def test_hair_swap_with_jpeg(self, client, sample_jpeg_bytes):
        response = client.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.jpg", sample_jpeg_bytes, "image/jpeg"),
                "shape": ("shape.jpg", sample_jpeg_bytes, "image/jpeg"),
                "color": ("color.jpg", sample_jpeg_bytes, "image/jpeg"),
            },
        )
        assert response.status_code == 200

    def test_hair_swap_missing_face(self, client, sample_image_bytes):
        response = client.post(
            "/api/v1/hair-swap",
            files={
                "shape": ("shape.png", sample_image_bytes, "image/png"),
                "color": ("color.png", sample_image_bytes, "image/png"),
            },
        )
        assert response.status_code == 422

    def test_hair_swap_missing_shape(self, client, sample_image_bytes):
        response = client.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.png", sample_image_bytes, "image/png"),
                "color": ("color.png", sample_image_bytes, "image/png"),
            },
        )
        assert response.status_code == 422

    def test_hair_swap_missing_color(self, client, sample_image_bytes):
        response = client.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.png", sample_image_bytes, "image/png"),
                "shape": ("shape.png", sample_image_bytes, "image/png"),
            },
        )
        assert response.status_code == 422

    def test_hair_swap_invalid_content_type(self, client):
        response = client.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.txt", b"not an image", "text/plain"),
                "shape": ("shape.png", b"data", "image/png"),
                "color": ("color.png", b"data", "image/png"),
            },
        )
        assert response.status_code == 400
        assert "must be an image" in response.json()["detail"]

    def test_hair_swap_unsupported_format(self, client, sample_image_bytes):
        response = client.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.bmp", sample_image_bytes, "image/bmp"),
                "shape": ("shape.png", sample_image_bytes, "image/png"),
                "color": ("color.png", sample_image_bytes, "image/png"),
            },
        )
        assert response.status_code == 400
        assert "unsupported format" in response.json()["detail"]

    def test_hair_swap_service_error(self, client, mock_hair_swap_service, sample_image_bytes):
        mock_swap, _ = mock_hair_swap_service
        mock_swap.side_effect = RuntimeError("CUDA out of memory")

        response = client.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.png", sample_image_bytes, "image/png"),
                "shape": ("shape.png", sample_image_bytes, "image/png"),
                "color": ("color.png", sample_image_bytes, "image/png"),
            },
        )
        assert response.status_code == 500
        assert "Hair swap failed" in response.json()["detail"]

    def test_uploaded_files_cleaned_up(self, client, mock_hair_swap_service, sample_image_bytes):
        """Verify uploaded temp files are removed after processing."""
        mock_swap, _ = mock_hair_swap_service
        saved_paths = []
        original_return = mock_swap.return_value

        def capture_paths(**kwargs):
            saved_paths.extend([kwargs.get("face_path"), kwargs.get("shape_path"), kwargs.get("color_path")])
            return original_return

        mock_swap.side_effect = capture_paths

        response = client.post(
            "/api/v1/hair-swap",
            files={
                "face": ("face.png", sample_image_bytes, "image/png"),
                "shape": ("shape.png", sample_image_bytes, "image/png"),
                "color": ("color.png", sample_image_bytes, "image/png"),
            },
        )
        assert response.status_code == 200

        # Uploaded files should be cleaned up
        for path in saved_paths:
            if path is not None:
                assert not Path(path).exists(), f"Temp file was not cleaned up: {path}"


class TestCORS:
    def test_cors_headers_present(self, client):
        response = client.options(
            "/api/v1/hair-swap",
            headers={
                "Origin": "http://example.com",
                "Access-Control-Request-Method": "POST",
            },
        )
        assert "access-control-allow-origin" in response.headers


class TestOpenAPIDocs:
    def test_openapi_docs_available(self, client):
        response = client.get("/docs")
        assert response.status_code == 200

    def test_openapi_json_available(self, client):
        response = client.get("/openapi.json")
        assert response.status_code == 200
        data = response.json()
        assert data["info"]["title"] == "HairFastGAN API"
        assert "/api/v1/hair-swap" in data["paths"]
        assert "/api/v1/health" in data["paths"]
