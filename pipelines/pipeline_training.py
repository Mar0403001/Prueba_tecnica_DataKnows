from src.data.data_prep import run_data_prep
from src.data.feature_engineering import run_feature_engineering
from src.models.train_model import run_training


def run_pipeline_training():
    print("Iniciando pipeline de entrenamiento...")
    run_data_prep(verbose=True)
    run_feature_engineering(verbose=True)
    run_training(plot=False, verbose=True)
    print("Pipeline de entrenamiento completado")


if __name__ == "__main__":
    run_pipeline_training()