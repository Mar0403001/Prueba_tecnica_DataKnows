import os
import json
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from src.utils.paths import DATA_PROCESSED, OUTPUT_MODELS, OUTPUT_METRICS, OUTPUT_METADATA


def mean_absolute_percentage_error(y_true, y_pred):
    y_true = np.array(y_true)
    y_pred = np.array(y_pred)

    mask = y_true != 0
    y_true = y_true[mask]
    y_pred = y_pred[mask]

    return np.mean(np.abs((y_true - y_pred) / y_true)) * 100


def evaluate_model(y_true, y_pred, model_name, target_name):
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    r2 = r2_score(y_true, y_pred)
    mape = mean_absolute_percentage_error(y_true, y_pred)

    return {
        "target": target_name,
        "model": model_name,
        "MAE": round(mae, 4),
        "RMSE": round(rmse, 4),
        "R2": round(r2, 4),
        "MAPE_pct": round(mape, 4)
    }


def temporal_train_test_split(df, test_size=0.2):
    split_idx = int(len(df) * (1 - test_size))
    train_df = df.iloc[:split_idx].copy()
    test_df = df.iloc[split_idx:].copy()
    return train_df, test_df


def train_and_compare_models(df, features, target, random_state=42):
    train_df, test_df = temporal_train_test_split(df, test_size=0.2)

    X_train = train_df[features]
    X_test = test_df[features]
    y_train = train_df[target]
    y_test = test_df[target]

    models = {
        "LinearRegression": LinearRegression(),
        "RandomForest": RandomForestRegressor(
            n_estimators=300,
            max_depth=6,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=random_state
        )
    }

    results = []
    fitted_models = {}

    for model_name, model in models.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        metrics = evaluate_model(y_test, y_pred, model_name, target)
        results.append(metrics)

        fitted_models[model_name] = {
            "model": model,
            "y_test": y_test,
            "y_pred": y_pred,
            "train_df": train_df,
            "test_df": test_df
        }

    results_df = pd.DataFrame(results).sort_values(by=["R2", "RMSE"], ascending=[False, True])
    return results_df, fitted_models


def save_results(results_df, output_path):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    results_df.to_csv(output_path, index=False)


def save_best_model(model_obj, output_path):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    joblib.dump(model_obj, output_path)


def save_metadata(metadata, output_path):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=4, ensure_ascii=False)


def plot_predictions(y_true, y_pred, title):
    plt.figure(figsize=(6, 6))
    plt.scatter(y_true, y_pred, alpha=0.7)
    plt.plot([y_true.min(), y_true.max()], [y_true.min(), y_true.max()], "r--")
    plt.xlabel("Real")
    plt.ylabel("Predicho")
    plt.title(title)
    plt.tight_layout()
    plt.show()


def extract_linear_coefficients(model, features):
    return dict(zip(features, model.coef_))


def run_training(plot: bool = False, verbose: bool = True):
    data_path = DATA_PROCESSED / "dataset_modelo.csv"
    output_metrics_path = OUTPUT_METRICS / "model_comparison.csv"
    output_models_dir = OUTPUT_MODELS
    output_metadata_dir = OUTPUT_METADATA
    output_coeffs_path = OUTPUT_METRICS / "linear_coefficients.csv"

    os.makedirs(output_models_dir, exist_ok=True)
    os.makedirs(output_metadata_dir, exist_ok=True)
    os.makedirs(OUTPUT_METRICS, exist_ok=True)

    df = pd.read_csv(data_path)
    df["fecha"] = pd.to_datetime(df["fecha"])
    df = df.sort_values("fecha").reset_index(drop=True)

    features = ["x", "z"]
    targets = ["equipo1", "equipo2"]

    all_results = []
    coeff_rows = []

    for target in targets:
        results_df, fitted_models = train_and_compare_models(df, features, target)

        best_model_name = results_df.iloc[0]["model"]
        best_model = fitted_models[best_model_name]["model"]

        model_path = output_models_dir / f"{target}_{best_model_name}.joblib"
        metadata_path = output_metadata_dir / f"{target}_{best_model_name}_metadata.json"

        save_best_model(best_model, model_path)

        metadata = {
            "target": target,
            "selected_model": best_model_name,
            "features": features,
            "train_start": str(fitted_models[best_model_name]["train_df"]["fecha"].min().date()),
            "train_end": str(fitted_models[best_model_name]["train_df"]["fecha"].max().date()),
            "test_start": str(fitted_models[best_model_name]["test_df"]["fecha"].min().date()),
            "test_end": str(fitted_models[best_model_name]["test_df"]["fecha"].max().date())
        }
        save_metadata(metadata, metadata_path)

        all_results.append(results_df)

        y_test = fitted_models[best_model_name]["y_test"]
        y_pred = fitted_models[best_model_name]["y_pred"]

        if plot:
            plot_predictions(y_test, y_pred, f"{target} - {best_model_name}")

        if best_model_name == "LinearRegression":
            coefs = extract_linear_coefficients(best_model, features)
            coeff_rows.append({
                "target": target,
                "model": best_model_name,
                **coefs
            })

            if verbose:
                print(f"\nCoeficientes {target}:")
                print(coefs)

    final_results = pd.concat(all_results, ignore_index=True)
    save_results(final_results, output_metrics_path)

    coeffs_df = pd.DataFrame(coeff_rows)
    coeffs_df.to_csv(output_coeffs_path, index=False)

    if verbose:
        print("Entrenamiento completado")
        print(final_results)

    return {
        "metrics": final_results,
        "coefficients": coeffs_df
    }


if __name__ == "__main__":
    run_training(plot=True, verbose=True)