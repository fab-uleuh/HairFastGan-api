"""Tests for configuration module."""

import os
from unittest.mock import patch


class TestConfig:
    def test_default_config_values(self):
        # Re-import to get defaults
        with patch.dict(os.environ, {}, clear=True):
            from importlib import reload
            import app.config
            reload(app.config)

            assert app.config.MAX_FILE_SIZE_MB == 10
            assert app.config.DEFAULT_SEED == 3407
            assert app.config.ALIGN_FACES is True
            assert ".png" in app.config.ALLOWED_EXTENSIONS
            assert ".jpg" in app.config.ALLOWED_EXTENSIONS
            assert ".jpeg" in app.config.ALLOWED_EXTENSIONS
            assert ".webp" in app.config.ALLOWED_EXTENSIONS

    def test_config_from_environment(self):
        env = {
            "MAX_FILE_SIZE_MB": "20",
            "DEFAULT_SEED": "42",
            "ALIGN_FACES": "false",
        }
        with patch.dict(os.environ, env):
            from importlib import reload
            import app.config
            reload(app.config)

            assert app.config.MAX_FILE_SIZE_MB == 20
            assert app.config.DEFAULT_SEED == 42
            assert app.config.ALIGN_FACES is False

    def test_upload_dir_created(self, tmp_path):
        env = {
            "UPLOAD_DIR": str(tmp_path / "uploads"),
            "OUTPUT_DIR": str(tmp_path / "outputs"),
        }
        with patch.dict(os.environ, env):
            from importlib import reload
            import app.config
            reload(app.config)

            assert app.config.UPLOAD_DIR.exists()
            assert app.config.OUTPUT_DIR.exists()
