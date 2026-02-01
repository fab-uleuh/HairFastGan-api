"""Tests for hair swap service module."""

from unittest.mock import patch, MagicMock
from pathlib import Path

import app.hair_swap_service as service


class TestIsModelLoaded:
    def test_model_not_loaded_initially(self):
        with patch.object(service, "_hair_fast_instance", None):
            assert service.is_model_loaded() is False

    def test_model_loaded(self):
        with patch.object(service, "_hair_fast_instance", MagicMock()):
            assert service.is_model_loaded() is True


class TestWarmupModel:
    def test_warmup_calls_get_hair_fast(self):
        with patch.object(service, "_get_hair_fast") as mock_get:
            service.warmup_model()
            mock_get.assert_called_once()

    def test_warmup_handles_error(self):
        with patch.object(service, "_get_hair_fast", side_effect=ImportError("no module")):
            # Should not raise
            service.warmup_model()
