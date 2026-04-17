# Manual técnico de implementación del proyecto en GCP

## 1. Objetivo del documento

Este manual técnico describe la implementación end-to-end de la solución analítica desarrollada para el caso de pronóstico de costos operativos, incluyendo:

- organización del proyecto en repositorio GitHub,
- preparación de datos,
- entrenamiento y forecast,
- despliegue batch en GCP,
- despliegue del agente de IA,
- integración con Vertex AI, Secret Manager y Cloud Storage.

El objetivo es dejar documentado de manera clara cómo se construyó la solución, qué servicios se utilizaron, por qué se eligieron y cómo interactúan entre sí.

---

## 2. Estructura general de la solución

La solución fue diseñada bajo una arquitectura modular con cuatro capas principales:

1. **Capa de almacenamiento**
   - Cloud Storage para datos raw, procesados y outputs.

2. **Capa de procesamiento batch**
   - Cloud Run Jobs para:
     - pipeline de entrenamiento,
     - pipeline de forecast.

3. **Capa de serving / interacción**
   - Cloud Run Service para el agente de IA.

4. **Capa de inteligencia y contexto**
   - Vertex AI (Gemini) para respuestas generativas,
   - Tavily para contexto externo de mercado,
   - Secret Manager para resguardar credenciales.

---

## 3. Repositorio y versionamiento

Todo el proyecto fue organizado y versionado en un repositorio GitHub. Esto permitió:

- trazabilidad de cambios,
- portabilidad del proyecto,
- facilidad de clonación en Cloud Shell,
- reproducibilidad de builds y despliegues.

### Estructura general del repositorio

- `agent/`: lógica del agente conversacional
- `architecture/`: diagramas y documentación de arquitectura
- `data/`: datos raw y procesados
- `outputs/`: métricas, modelos, metadata y forecasts
- `pipelines/`: orquestación de training y forecast
- `src/`: lógica principal de preparación, modelado y utilidades
- `run_training.py`: entrypoint del training job
- `run_forecast.py`: entrypoint del forecast job
- `run_agent.sh`: entrypoint del servicio del agente
- `Dockerfile`: contenedor principal batch
- `Dockerfile.agent`: contenedor del agente
- `requirements.txt`: dependencias del pipeline batch
- `requirements_agent.txt`: dependencias del agente

---

## 4. Diseño de rutas y portabilidad entre local y cloud

Uno de los objetivos técnicos fue permitir que el mismo código funcionara tanto en local como en GCP.

Para ello se creó un archivo de utilidades de rutas (`src/utils/paths.py`) basado en la variable de entorno `BASE_DIR`.

### Lógica de diseño

- En local:
  - `BASE_DIR=.`

- En GCP:
  - `BASE_DIR=/mnt/gcs`

A partir de esa base se definieron las rutas a:

- `data/raw`
- `data/processed`
- `outputs/models`
- `outputs/metrics`
- `outputs/metadata`
- `outputs/forecasts`

Este diseño permitió desacoplar el código del filesystem local y reutilizarlo directamente sobre un bucket montado en Cloud Run.

---

## 5. Preparación de datos

### 5.1 Ingesta de datos
Se partió de cuatro archivos principales:
- `historico_equipos.csv`
- `X.csv`
- `Y.csv`
- `Z.csv`

### 5.2 Proceso de limpieza
Dentro de `data_prep.py` se realizó:

- estandarización de nombres de columnas,
- parseo de fechas,
- transformación numérica de `Y`,
- selección de columnas relevantes,
- ordenamiento por fecha,
- exportación de archivos limpios.

### 5.3 Feature engineering
Dentro de `feature_engineering.py` se realizó:

- unión lógica sobre la base histórica ya limpia,
- agregación mensual,
- selección de variables finales para modelado,
- generación de `dataset_modelo.csv`.

---

## 6. Decisiones metodológicas clave

### 6.1 Exclusión de Y
Durante el análisis exploratorio se detectó una correlación prácticamente perfecta entre `equipo1` y `Y`, acompañada de una relación lineal casi exacta en el scatter plot.

Esto se interpretó como:
- redundancia severa,
- posible fuga de información,
- riesgo de leakage.

Por este motivo, `Y` fue excluida del modelo final.

### 6.2 Elección del modelo
Se compararon:
- Regresión Lineal
- Random Forest

La Regresión Lineal fue seleccionada por:
- mejor desempeño en ambos equipos,
- mayor interpretabilidad,
- estabilidad,
- mejor defensa frente a negocio.

### 6.3 Forecast
Se eligió promedio móvil de 3 periodos para `X` y `Z`, debido a:
- comportamiento reciente estable,
- ausencia de tendencia fuerte,
- ausencia de estacionalidad clara,
- falta de mejora material con modelos más complejos.

### 6.4 Intervalos de confianza
Se construyeron a partir de la desviación estándar de los residuales históricos del modelo y un factor aproximado de 95%.

---

## 7. Entrenamiento y outputs generados

El pipeline de entrenamiento produce:

### Data processed
- `historico_clean.csv`
- `x_clean.csv`
- `y_clean.csv`
- `z_clean.csv`
- `dataset_modelo.csv`

### Outputs de modelado
- `outputs/models/*.joblib`
- `outputs/metrics/model_comparison.csv`
- `outputs/metrics/linear_coefficients.csv`
- `outputs/metadata/*.json`

Estos artefactos son utilizados posteriormente por el pipeline de forecast y por el agente de IA.

---

## 8. Forecast y outputs generados

El pipeline de forecast utiliza:
- `dataset_modelo.csv`
- modelos `.joblib`

Y genera:
- `outputs/forecasts/forecast_6m.csv`

Este archivo contiene:
- proyección central por mes,
- bandas inferior y superior de confianza para ambos equipos.

---

## 9. Servicios utilizados en GCP

### 9.1 Cloud Storage
Se utilizó para almacenar:
- datos raw,
- datos procesados,
- outputs del pipeline.

#### Razón de uso
Cloud Storage es una capa persistente simple y adecuada para archivos CSV, JSON, joblib y demás artefactos del proyecto.

### 9.2 Cloud Build
Se utilizó para construir imágenes de contenedor a partir del repositorio clonado en Cloud Shell.

#### Razón de uso
Permite construir imágenes reproducibles y publicarlas en Artifact Registry sin depender de Docker local.

### 9.3 Artifact Registry
Se utilizó como repositorio de imágenes de contenedor.

#### Razón de uso
Permite almacenar y versionar las imágenes que luego usa Cloud Run.

### 9.4 Cloud Run Jobs
Se utilizaron para desplegar:
- `training-job`
- `forecast-job`

#### Razón de uso
Ambos son procesos batch que deben ejecutar una tarea, generar resultados y finalizar.

### 9.5 Cloud Run Service
Se utilizó para desplegar:
- `agent-service`

#### Razón de uso
El agente requiere una aplicación web interactiva accesible por URL.

### 9.6 Vertex AI
Se utilizó para acceder a Gemini como modelo generativo del agente.

#### Razón de uso
Permite respuestas naturales, integradas con el ecosistema GCP y con autenticación vía service account.

### 9.7 Secret Manager
Se utilizó para almacenar la API key de Tavily.

#### Razón de uso
Evita exponer la credencial en el código o en el comando de despliegue.

### 9.8 Tavily
Se utilizó como API de búsqueda externa para enriquecer respuestas con contexto de mercado.

#### Razón de uso
Permite complementar el forecast con noticias, tendencias y riesgos externos relevantes.

---

## 10. Despliegue batch en GCP

### 10.1 Training job
Se construyó la imagen del pipeline batch y se desplegó un Cloud Run Job con:
- bucket montado como volumen,
- `BASE_DIR=/mnt/gcs`,
- service account con permisos sobre Storage.

El job ejecuta:
- `run_training.py`

### 10.2 Forecast job
Se reutilizó la misma lógica de contenedor batch y se desplegó otro job que ejecuta:
- `run_forecast.py`

Ambos jobs escriben directamente en Cloud Storage.

---

## 11. Despliegue del agente de IA

### 11.1 Interfaz
Se utilizó Streamlit para la UI.

#### Razón de uso
Permite construir una demo funcional e interactiva rápidamente, ideal para presentar resultados y responder preguntas.

### 11.2 Servicio
Se desplegó como Cloud Run Service con:
- acceso al bucket montado,
- variables de entorno,
- secreto de Tavily,
- service account con permisos a Vertex AI, Secret Manager y Cloud Storage.

### 11.3 Imports y packaging
Para asegurar funcionamiento correcto en el contenedor:
- se agregó `agent/__init__.py`,
- se ajustó `run_agent.sh`,
- se forzó `PYTHONPATH=/app`.

---

## 12. Seguridad y credenciales

### En local
- Vertex AI se autenticó mediante ADC (`gcloud auth application-default login`)
- Tavily se probó con variable de entorno local

### En GCP
- Vertex AI se autenticó vía service account del servicio
- Tavily se leyó desde Secret Manager
- Cloud Storage se consumió con permisos IAM sobre el bucket

---

## 13. Flujo operativo final

### Flujo batch
1. Datos raw en Cloud Storage
2. `training-job` genera modelos y métricas
3. `forecast-job` genera forecast e intervalos

### Flujo interactivo
1. Usuario abre `agent-service`
2. El agente lee outputs desde el bucket
3. Consulta Gemini vía Vertex AI
4. Opcionalmente consulta Tavily
5. Responde en lenguaje natural

---

## 14. Lecciones técnicas del proyecto

- desacoplar rutas con `BASE_DIR` fue esencial para portabilidad,
- separar Dockerfiles por tipo de workload evitó mezclar batch y serving,
- usar Cloud Run Jobs y Cloud Run Service fue más adecuado que una sola pieza monolítica,
- la capa de agente agrega valor real al análisis y no es solo una UI.

