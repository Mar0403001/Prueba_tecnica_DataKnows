from src.data.data_prep import run_data_prep
from src.data.feature_engineering import run_feature_engineering
from src.models.train_model import run_training
from src.models.forecast import run_forecast


def run_pipeline_full():
    print("Iniciando pipeline completo...")

    run_data_prep(verbose=True)
    run_feature_engineering(verbose=True)
    run_training(plot=False, verbose=True)
    run_forecast(forecast_horizon=6, plot=False, verbose=True)

    print("Pipeline completo completado")


if __name__ == "__main__":
    run_pipeline_full()