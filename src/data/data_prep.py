import os
import pandas as pd

from src.utils.paths import DATA_RAW, DATA_PROCESSED


def run_data_prep(verbose: bool = True):
    os.makedirs(DATA_PROCESSED, exist_ok=True)

    # 1. Cargar archivos
    df_hist = pd.read_csv(DATA_RAW / "historico_equipos.csv")
    df_x = pd.read_csv(DATA_RAW / "X.csv")
    df_y = pd.read_csv(DATA_RAW / "Y.csv", sep=";")
    df_z = pd.read_csv(DATA_RAW / "Z.csv")

    # 2. Estandarizar nombres
    df_hist.columns = df_hist.columns.str.lower()
    df_x.columns = df_x.columns.str.lower()
    df_y.columns = df_y.columns.str.lower()
    df_z.columns = df_z.columns.str.lower()

    # 3. Renombrar columnas
    df_hist.rename(columns={
        "date": "fecha",
        "price_x": "x",
        "price_y": "y",
        "price_z": "z",
        "price_equipo1": "equipo1",
        "price_equipo2": "equipo2"
    }, inplace=True)

    df_x.rename(columns={"date": "fecha", "price": "x"}, inplace=True)
    df_y.rename(columns={"date": "fecha", "price": "y"}, inplace=True)
    df_z.rename(columns={"date": "fecha", "price": "z"}, inplace=True)

    expected_hist = {"fecha", "x", "y", "z", "equipo1", "equipo2"}
    expected_single = {"fecha"}

    if not expected_hist.issubset(df_hist.columns):
        raise ValueError(f"historico_equipos.csv no contiene las columnas esperadas: {expected_hist}")

    if not expected_single.issubset(df_x.columns):
        raise ValueError("X.csv no contiene columna fecha")
    if not expected_single.issubset(df_y.columns):
        raise ValueError("Y.csv no contiene columna fecha")
    if not expected_single.issubset(df_z.columns):
        raise ValueError("Z.csv no contiene columna fecha")

    # 4. Parseo de fechas
    df_hist["fecha"] = pd.to_datetime(df_hist["fecha"])
    df_x["fecha"] = pd.to_datetime(df_x["fecha"])
    df_z["fecha"] = pd.to_datetime(df_z["fecha"])
    df_y["fecha"] = pd.to_datetime(df_y["fecha"], dayfirst=True)

    # 5. Corrección numérica Y
    df_y["y"] = (
        df_y["y"]
        .astype(str)
        .str.replace(",", ".", regex=False)
        .astype(float)
    )

    # 6. Selección mínima
    df_x = df_x[["fecha", "x"]].sort_values("fecha").drop_duplicates()
    df_y = df_y[["fecha", "y"]].sort_values("fecha").drop_duplicates()
    df_z = df_z[["fecha", "z"]].sort_values("fecha").drop_duplicates()
    df_hist = df_hist[["fecha", "equipo1", "equipo2", "x", "y", "z"]].sort_values("fecha").drop_duplicates()

    # 7. Guardar
    df_hist.to_csv(DATA_PROCESSED / "historico_clean.csv", index=False)
    df_x.to_csv(DATA_PROCESSED / "x_clean.csv", index=False)
    df_y.to_csv(DATA_PROCESSED / "y_clean.csv", index=False)
    df_z.to_csv(DATA_PROCESSED / "z_clean.csv", index=False)

    summary = {
        "historico_rows": len(df_hist),
        "x_rows": len(df_x),
        "y_rows": len(df_y),
        "z_rows": len(df_z),
        "processed_dir": str(DATA_PROCESSED)
    }

    if verbose:
        print("Data prep completado")
        print(summary)

    return summary


if __name__ == "__main__":
    run_data_prep()