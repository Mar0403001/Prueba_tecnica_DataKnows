import os
from typing import Dict, List, Any

from agent.data_loader import build_internal_context


def get_internal_context() -> Dict[str, Any]:
    return build_internal_context()


def summarize_case_findings() -> str:
    return """
Hallazgos clave del caso:
- Se modeló el costo de dos equipos usando materias primas X, Y y Z.
- Y fue descartada por riesgo de leakage / redundancia.
- Para ambos equipos se comparó Linear Regression vs Random Forest.
- El modelo final seleccionado fue regresión lineal por interpretabilidad y consistencia.
- Equipo 2 mostró un desempeño predictivo fuerte y estable.
- Equipo 1 mostró mayor incertidumbre y menor capacidad explicativa.
- El forecast se construyó con promedio móvil de 3 meses sobre X y Z.
- Se añadieron intervalos de confianza basados en residuales históricos del modelo.
""".strip()


def get_methodology_summary() -> str:
    return """
Metodología:
1. Limpieza y homologación de datos históricos.
2. Agregación mensual para reducir ruido y alinear con planeación financiera.
3. Exclusión de la variable Y del modelado final por redundancia / posible leakage.
4. Comparación de modelos interpretables y no lineales.
5. Selección del modelo final con base en interpretabilidad y desempeño.
6. Forecast de X y Z mediante promedio móvil de 3 meses.
7. Estimación futura del costo de equipos usando los modelos entrenados.
8. Construcción de intervalos de confianza con residuales históricos.
""".strip()


def search_external_context(query: str, max_results: int = 5) -> List[Dict[str, Any]]:
    """
    Búsqueda externa de mercado con Tavily.
    Requiere TAVILY_API_KEY en variables de entorno.
    """
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return [{
            "title": "Sin API key",
            "url": "",
            "content": "No se encontró TAVILY_API_KEY. La búsqueda externa no está habilitada."
        }]

    try:
        from tavily import TavilyClient

        client = TavilyClient(api_key=api_key)
        response = client.search(
            query=query,
            max_results=max_results,
            search_depth="advanced",
            include_answer=True
        )

        results = response.get("results", [])
        parsed = []
        for item in results:
            parsed.append({
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": item.get("content", "")
            })

        answer = response.get("answer")
        if answer:
            parsed.insert(0, {
                "title": "Resumen Tavily",
                "url": "",
                "content": answer
            })

        return parsed

    except Exception as e:
        return [{
            "title": "Error búsqueda externa",
            "url": "",
            "content": f"No fue posible consultar contexto externo: {str(e)}"
        }]