import os
from pathlib import Path

BASE_DIR = Path(os.getenv("BASE_DIR", ".")).resolve()

DATA_DIR = BASE_DIR / "data"
DATA_RAW = DATA_DIR / "raw"
DATA_PROCESSED = DATA_DIR / "processed"

OUTPUTS = BASE_DIR / "outputs"
OUTPUT_MODELS = OUTPUTS / "models"
OUTPUT_METRICS = OUTPUTS / "metrics"
OUTPUT_METADATA = OUTPUTS / "metadata"
OUTPUT_FORECASTS = OUTPUTS / "forecasts"