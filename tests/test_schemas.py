"""Tests for Pydantic schemas."""

from app.schemas import ErrorResponse, HealthResponse, HairSwapResponse


class TestHealthResponse:
    def test_healthy_response(self):
        resp = HealthResponse(status="healthy", model_loaded=True)
        assert resp.status == "healthy"
        assert resp.model_loaded is True

    def test_unhealthy_response(self):
        resp = HealthResponse(status="healthy", model_loaded=False)
        assert resp.model_loaded is False


class TestHairSwapResponse:
    def test_success_response(self):
        resp = HairSwapResponse(
            success=True,
            message="Hair swap complete",
            output_url="/outputs/result.png",
        )
        assert resp.success is True
        assert resp.output_url == "/outputs/result.png"

    def test_response_without_url(self):
        resp = HairSwapResponse(success=True, message="ok")
        assert resp.output_url is None


class TestErrorResponse:
    def test_error_response(self):
        resp = ErrorResponse(error="Something failed", detail="Stack trace here")
        assert resp.success is False
        assert resp.error == "Something failed"
        assert resp.detail == "Stack trace here"

    def test_error_without_detail(self):
        resp = ErrorResponse(error="Something failed")
        assert resp.detail is None
