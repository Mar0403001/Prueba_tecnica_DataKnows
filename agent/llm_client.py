import os
from typing import Optional

from google import genai

try:
    from google.genai.types import HttpOptions
except Exception:
    HttpOptions = None


def get_client():
    """
    Requiere:
    - GOOGLE_CLOUD_PROJECT
    - GOOGLE_CLOUD_LOCATION
    - GOOGLE_GENAI_USE_VERTEXAI=True

    Y autenticación a GCP mediante ADC o mecanismo equivalente.
    """
    if HttpOptions is not None:
        return genai.Client(http_options=HttpOptions(api_version="v1"))
    return genai.Client()


def generate_text(prompt: str, model_name: str = "gemini-2.5-flash") -> str:
    client = get_client()
    response = client.models.generate_content(
        model=model_name,
        contents=prompt
    )

    text = getattr(response, "text", None)
    if text:
        return text

    return "No fue posible generar una respuesta del modelo."