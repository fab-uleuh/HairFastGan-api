"""E2E tests for health and info endpoints against the live API."""

import httpx
import pytest


class TestRootE2E:
    def test_root_returns_api_info(self, api: httpx.Client):
        r = api.get("/")
        assert r.status_code == 200
        body = r.json()
        assert body["name"] == "HairFastGAN API"
        assert body["version"] == "1.0.0"
        assert body["docs"] == "/docs"
        assert body["health"] == "/api/v1/health"


class TestHealthE2E:
    def test_health_returns_200(self, api: httpx.Client):
        r = api.get("/api/v1/health")
        assert r.status_code == 200

    def test_health_status_healthy(self, api: httpx.Client):
        body = api.get("/api/v1/health").json()
        assert body["status"] == "healthy"

    @pytest.mark.model
    def test_health_model_loaded(self, api: httpx.Client):
        body = api.get("/api/v1/health").json()
        assert body["model_loaded"] is True


class TestOpenAPIE2E:
    def test_swagger_docs_accessible(self, api: httpx.Client):
        r = api.get("/docs")
        assert r.status_code == 200
        assert "text/html" in r.headers["content-type"]

    def test_openapi_json_schema(self, api: httpx.Client):
        r = api.get("/openapi.json")
        assert r.status_code == 200
        schema = r.json()
        assert schema["info"]["title"] == "HairFastGAN API"
        paths = schema["paths"]
        assert "/api/v1/health" in paths
        assert "/api/v1/hair-swap" in paths
        # hair-swap should accept POST with multipart
        swap = paths["/api/v1/hair-swap"]["post"]
        assert "multipart/form-data" in str(swap.get("requestBody", {}))
