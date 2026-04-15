from typing import Dict, Any, List

from agent.tools import (
    get_internal_context,
    summarize_case_findings,
    get_methodology_summary,
    search_external_context
)
from agent.prompts import SYSTEM_PROMPT, EXECUTIVE_TEMPLATE
from agent.llm_client import generate_text


def should_use_external_context(question: str, force_external: bool = False) -> bool:
    q = question.lower()

    external_keywords = [
        "noticia", "noticias", "mercado", "commodities", "commodity",
        "precio internacional", "contexto externo", "macroeconom",
        "inflación", "tasas", "economía", "riesgo externo", "tendencia"
    ]

    return force_external or any(k in q for k in external_keywords)


def format_external_context(results: List[Dict[str, Any]]) -> str:
    if not results:
        return "No se encontró contexto externo relevante."

    lines = []
    for i, item in enumerate(results[:5], start=1):
        title = item.get("title", "Sin título")
        content = item.get("content", "")
        url = item.get("url", "")
        lines.append(f"{i}. {title}\nResumen: {content}\nFuente: {url}")
    return "\n\n".join(lines)


def build_prompt(question: str, use_external_context: bool = False) -> str:
    internal_context = get_internal_context()
    case_findings = summarize_case_findings()
    methodology = get_methodology_summary()

    external_context = "No solicitado."
    if use_external_context:
        market_query = (
            "commodity prices raw materials industrial equipment costs "
            "market trends inflation macroeconomic context"
        )
        external_results = search_external_context(market_query, max_results=5)
        external_context = format_external_context(external_results)

    prompt = f"""
{SYSTEM_PROMPT}

{EXECUTIVE_TEMPLATE}

Pregunta del usuario:
{question}

Resumen fijo del caso:
{case_findings}

Resumen metodológico:
{methodology}

Outputs internos del proyecto:
{internal_context}

Contexto externo de mercado:
{external_context}

Instrucciones adicionales:
- Usa primero la evidencia interna del proyecto.
- Si usas contexto externo, sepáralo claramente como complemento.
- Si la pregunta es sobre diferencias entre modelo IA y agente IA, responde de forma conceptual y aplicada al caso.
- Si la pregunta es sobre negocio, traduce los resultados a decisiones de planeación financiera.
"""
    return prompt


def answer_question(question: str, model_name: str = "gemini-2.5-flash", force_external: bool = False) -> Dict[str, Any]:
    use_external = should_use_external_context(question, force_external=force_external)
    prompt = build_prompt(question, use_external_context=use_external)

    answer = generate_text(prompt=prompt, model_name=model_name)

    return {
        "answer": answer,
        "used_external_context": use_external
    }