from src.models.forecast import run_forecast


def run_pipeline_forecast():
    print("Iniciando pipeline de forecast...")
    run_forecast(forecast_horizon=6, plot=False, verbose=True)
    print("Pipeline de forecast completado")


if __name__ == "__main__":
    run_pipeline_forecast()