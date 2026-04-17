import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import joblib

from src.utils.paths import DATA_PROCESSED, OUTPUT_MODELS, OUTPUT_FORECASTS


def moving_average_forecast(series, window=3, steps=6):
    forecast = []
    data = list(series)

    for _ in range(steps):
        value = sum(data[-window:]) / window
        forecast.append(value)
        data.append(value)

    return forecast


def compute_confidence_intervals_from_residuals(model, df_hist, features, target, df_future, z=1.96):
    y_hist = df_hist[target]
    y_pred_hist = model.predict(df_hist[features])

    residuals = y_hist - y_pred_hist
    std_error = np.std(residuals)

    future_pred = df_future[f"{target}_pred"]
    lower = future_pred - z * std_error
    upper = future_pred + z * std_error

    return lower, upper, std_error


def plot_forecast(df_hist, df_future, var_hist, var_future, title):
    plt.figure(figsize=(10, 5))
    plt.plot(df_hist["fecha"], df_hist[var_hist], label="Histórico")
    plt.plot(df_future["fecha"], df_future[var_future], label="Forecast", linestyle="--")
    plt.title(title)
    plt.legend()
    plt.tight_layout()
    plt.show()


def plot_forecast_with_ci(df_hist, df_future, hist_var, pred_var, lower_var, upper_var, title):
    plt.figure(figsize=(10, 5))
    plt.plot(df_hist["fecha"], df_hist[hist_var], label="Histórico")
    plt.plot(df_future["fecha"], df_future[pred_var], label="Forecast", linestyle="--")
    plt.fill_between(
        df_future["fecha"],
        df_future[lower_var],
        df_future[upper_var],
        alpha=0.2,
        label="IC 95%"
    )
    plt.title(title)
    plt.legend()
    plt.tight_layout()
    plt.show()


def run_forecast(forecast_horizon: int = 6, plot: bool = False, verbose: bool = True):
    df = pd.read_csv(DATA_PROCESSED / "dataset_modelo.csv")
    df["fecha"] = pd.to_datetime(df["fecha"])
    df = df.sort_values("fecha").reset_index(drop=True)

    features = ["x", "z"]

    x_forecast = moving_average_forecast(df["x"], window=3, steps=forecast_horizon)
    z_forecast = moving_average_forecast(df["z"], window=3, steps=forecast_horizon)

    last_date = df["fecha"].max()
    future_dates = pd.date_range(
        start=last_date,
        periods=forecast_horizon + 1,
        freq="ME"
    )[1:]

    df_future = pd.DataFrame({
        "fecha": future_dates,
        "x": x_forecast,
        "z": z_forecast
    })

    model_e1 = joblib.load(OUTPUT_MODELS / "equipo1_LinearRegression.joblib")
    model_e2 = joblib.load(OUTPUT_MODELS / "equipo2_LinearRegression.joblib")

    df_future["equipo1_pred"] = model_e1.predict(df_future[features])
    df_future["equipo2_pred"] = model_e2.predict(df_future[features])

    lower_e1, upper_e1, std_e1 = compute_confidence_intervals_from_residuals(
        model=model_e1,
        df_hist=df,
        features=features,
        target="equipo1",
        df_future=df_future,
        z=1.96
    )

    lower_e2, upper_e2, std_e2 = compute_confidence_intervals_from_residuals(
        model=model_e2,
        df_hist=df,
        features=features,
        target="equipo2",
        df_future=df_future,
        z=1.96
    )

    df_future["equipo1_lower"] = lower_e1
    df_future["equipo1_upper"] = upper_e1
    df_future["equipo2_lower"] = lower_e2
    df_future["equipo2_upper"] = upper_e2

    os.makedirs(OUTPUT_FORECASTS, exist_ok=True)
    output_path = OUTPUT_FORECASTS / f"forecast_{forecast_horizon}m.csv"
    df_future.to_csv(output_path, index=False)

    if verbose:
        print("Forecast completado")
        print(df_future)
        print(f"\nStd error equipo1: {std_e1:.2f}")
        print(f"Std error equipo2: {std_e2:.2f}")

    if plot:
        plot_forecast(df, df_future, "x", "x", "Forecast X")
        plot_forecast(df, df_future, "z", "z", "Forecast Z")

        plot_forecast_with_ci(
            df_hist=df,
            df_future=df_future,
            hist_var="equipo1",
            pred_var="equipo1_pred",
            lower_var="equipo1_lower",
            upper_var="equipo1_upper",
            title="Forecast Equipo 1 con IC 95%"
        )

        plot_forecast_with_ci(
            df_hist=df,
            df_future=df_future,
            hist_var="equipo2",
            pred_var="equipo2_pred",
            lower_var="equipo2_lower",
            upper_var="equipo2_upper",
            title="Forecast Equipo 2 con IC 95%"
        )

    return df_future


if __name__ == "__main__":
    run_forecast(forecast_horizon=6, plot=True, verbose=True)