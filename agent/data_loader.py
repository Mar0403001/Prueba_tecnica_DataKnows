import json
import glob
import pandas as pd

from src.utils.paths import OUTPUT_METRICS, OUTPUT_FORECASTS, OUTPUT_METADATA


def load_metrics():
    return pd.read_csv(OUTPUT_METRICS / "model_comparison.csv")


def load_coefficients():
    return pd.read_csv(OUTPUT_METRICS / "linear_coefficients.csv")


def load_forecast():
    return pd.read_csv(OUTPUT_FORECASTS / "forecast_6m.csv")


def load_metadata():
    metadata_files = glob.glob(str(OUTPUT_METADATA / "*.json"))
    metadata = {}

    for path in metadata_files:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            metadata[data["target"]] = data

    return metadata


def build_internal_context():
    metrics = load_metrics()
    coeffs = load_coefficients()
    forecast = load_forecast()
    metadata = load_metadata()

    metrics_records = metrics.to_dict(orient="records")
    coeffs_records = coeffs.to_dict(orient="records")
    forecast_records = forecast.to_dict(orient="records")

    return {
        "metrics": metrics_records,
        "coefficients": coeffs_records,
        "forecast": forecast_records,
        "metadata": metadata
    }