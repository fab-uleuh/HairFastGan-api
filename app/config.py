import os
from pathlib import Path

# Base paths
BASE_DIR = Path(os.getenv("BASE_DIR", "/app"))
HAIRFASTGAN_DIR = Path(os.getenv("HAIRFASTGAN_DIR", "/app/HairFastGAN"))
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "/app/uploads"))
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "/app/outputs"))

# Ensure directories exist
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# API settings
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "10"))
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

# Model settings
ALIGN_FACES = os.getenv("ALIGN_FACES", "true").lower() == "true"
DEFAULT_SEED = int(os.getenv("DEFAULT_SEED", "3407"))
