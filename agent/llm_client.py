import os
from google import genai


def get_client():
    """
    Requiere:
    - GOOGLE_CLOUD_PROJECT
    - GOOGLE_CLOUD_LOCATION
    - GOOGLE_GENAI_USE_VERTEXAI=True
    - ADC configurado localmente o service account en Cloud Run
    """
    project = os.getenv("GOOGLE_CLOUD_PROJECT")
    location = os.getenv("GOOGLE_CLOUD_LOCATION", "global")
    use_vertexai = os.getenv("GOOGLE_GENAI_USE_VERTEXAI", "False").lower() == "true"

    if not use_vertexai:
        raise ValueError(
            "GOOGLE_GENAI_USE_VERTEXAI no está en True. "
            "Para este proyecto usaremos Vertex AI."
        )

    if not project:
        raise ValueError("Falta GOOGLE_CLOUD_PROJECT en variables de entorno.")

    if not location:
        raise ValueError("Falta GOOGLE_CLOUD_LOCATION en variables de entorno.")

    return genai.Client(
        vertexai=True,
        project=project,
        location=location
    )


def generate_text(prompt: str, model_name: str = "gemini-2.5-flash") -> str:
    try:
        client = get_client()
        response = client.models.generate_content(
            model=model_name,
            contents=prompt
        )

        text = getattr(response, "text", None)
        if text:
            return text

        return "No fue posible generar una respuesta del modelo."

    except Exception as e:
        return f"Error al generar respuesta con el modelo: {str(e)}"