import os
import pandas as pd

from src.utils.paths import DATA_PROCESSED


def run_feature_engineering(verbose: bool = True):
    os.makedirs(DATA_PROCESSED, exist_ok=True)

    df = pd.read_csv(DATA_PROCESSED / "historico_clean.csv")
    df["fecha"] = pd.to_datetime(df["fecha"])

    required_cols = {"fecha", "equipo1", "equipo2", "x", "z"}
    if not required_cols.issubset(df.columns):
        raise ValueError(f"Faltan columnas requeridas para feature engineering: {required_cols}")

    df = df.dropna(subset=["fecha", "equipo1", "equipo2", "x", "z"]).copy()

    df["year_month"] = df["fecha"].dt.to_period("M")

    df_monthly = (
        df.groupby("year_month")[["equipo1", "equipo2", "x", "z"]]
        .mean()
        .reset_index()
    )

    df_monthly["fecha"] = df_monthly["year_month"].dt.to_timestamp()
    df_monthly = df_monthly[["fecha", "equipo1", "equipo2", "x", "z"]]

    output_path = DATA_PROCESSED / "dataset_modelo.csv"
    df_monthly.to_csv(output_path, index=False)

    summary = {
        "rows": len(df_monthly),
        "columns": list(df_monthly.columns),
        "output_path": str(output_path)
    }

    if verbose:
        print("Feature engineering completado")
        print(summary)
        print(df_monthly.head())

    return df_monthly


if __name__ == "__main__":
    run_feature_engineering()