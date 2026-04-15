import streamlit as st
from agent.agent_core import answer_question

st.set_page_config(
    page_title="Agente IA - Caso DataKnows",
    layout="wide"
)

st.title("Agente de IA - Análisis de costos operativos")
st.caption("Consulta metodología, métricas, forecast, incertidumbre y contexto externo de mercado.")

with st.sidebar:
    st.header("Configuración")
    model_name = st.selectbox(
        "Modelo LLM",
        options=["gemini-2.5-flash", "gemini-2.5-pro"],
        index=0
    )
    use_external = st.toggle("Complementar con contexto externo de mercado", value=True)
    show_debug = st.toggle("Mostrar detalle técnico", value=False)

tab_chat, tab_concepts = st.tabs(["Agente conversacional", "Modelo IA vs Agente IA"])

with tab_chat:
    st.subheader("Preguntas sugeridas")

    suggested_questions = [
        "Resume los hallazgos principales del caso.",
        "¿Qué variables explican mejor el costo del Equipo 2?",
        "¿Por qué el forecast del Equipo 1 tiene más incertidumbre?",
        "¿Qué modelo fue seleccionado y por qué?",
        "¿Qué implicaciones de negocio tienen estos resultados?",
        "¿Qué riesgos externos podrían afectar el forecast?"
    ]

    cols = st.columns(2)
    for i, q in enumerate(suggested_questions):
        with cols[i % 2]:
            if st.button(q, key=f"suggested_{i}"):
                st.session_state["question"] = q

    question = st.text_area(
        "Escribe tu pregunta",
        value=st.session_state.get("question", ""),
        height=120,
        placeholder="Ejemplo: ¿Qué explica la diferencia de incertidumbre entre ambos equipos?"
    )

    if st.button("Consultar agente", type="primary"):
        if not question.strip():
            st.warning("Escribe una pregunta antes de consultar.")
        else:
            try:
                with st.spinner("Analizando resultados del proyecto..."):
                    result = answer_question(
                        question=question,
                        model_name=model_name,
                        force_external=use_external
                    )

                st.subheader("Respuesta del agente")
                st.write(result["answer"])

                if show_debug:
                    st.markdown("**Detalle técnico**")
                    st.write({
                        "used_external_context": result["used_external_context"],
                        "model_name": model_name
                    })

            except Exception as e:
                st.error(f"Ocurrió un error al consultar el agente: {str(e)}")

with tab_concepts:
    st.subheader("Modelo IA tradicional vs Agente IA")

    st.markdown("""
### Modelo de IA tradicional
Un modelo de IA tradicional recibe datos de entrada y genera una salida.
Ejemplos en este caso:
- regresión lineal para estimar el costo de los equipos,
- forecast por promedio móvil para proyectar materias primas.

Su comportamiento es acotado: predice, clasifica o genera, pero no decide por sí mismo qué información consultar.

### Agente de IA
Un agente de IA va más allá del modelo:
- interpreta una pregunta u objetivo,
- decide qué herramientas usar,
- consulta resultados internos del proyecto,
- puede complementar con contexto externo,
- integra evidencia y genera una respuesta útil para la toma de decisiones.

### Aplicado a este caso
En esta solución:
- el modelo predictivo estima costos y genera pronósticos,
- el agente consulta métricas, coeficientes, metadata, forecast y contexto externo de mercado para responder preguntas del evaluador de forma más autónoma.

### Capacidades clave del agente
- **Autonomía:** decide cuándo usar contexto externo.
- **Uso de herramientas:** consulta CSV, JSON y búsqueda web.
- **Memoria contextual:** responde según la conversación y la pregunta formulada.
- **Capacidad de acción:** sintetiza hallazgos y los traduce a lenguaje de negocio.
""")