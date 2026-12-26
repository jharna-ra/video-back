
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "outputs"
TEMP_DIR = BASE_DIR / "temp"

for folder in (UPLOAD_DIR, OUTPUT_DIR, TEMP_DIR):
    folder.mkdir(parents=True, exist_ok=True)

MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "300"))
MAX_VIDEO_SECONDS = int(os.getenv("MAX_VIDEO_SECONDS", "30"))

FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "*")

# Set these after installing the official AI repositories.
SAM2_CHECKPOINT = os.getenv("SAM2_CHECKPOINT", "")
SAM2_CONFIG = os.getenv("SAM2_CONFIG", "")

PROPAINTER_DIR = os.getenv("PROPAINTER_DIR", "")
