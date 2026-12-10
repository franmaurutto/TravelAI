# TravelAI ✈️

Asistente inteligente de planificación de viajes por Argentina. A partir de una consulta en lenguaje natural ("Quiero ir a Mendoza 3 días, somos 2 personas, nos gustan los vinos, en auto"), TravelAI detecta las preferencias del viajero y genera un itinerario personalizado día por día, combinando:

- **RAG** (Retrieval-Augmented Generation) sobre una base de conocimiento propia de destinos, intereses y reglas de planificación.
- **Gemini** como modelo de lenguaje para redactar el itinerario.
- **Geoapify** para obtener lugares reales y estimar tiempos de traslado.
- **Validación** automática de que el itinerario respete los días y el máximo de actividades pedidos.

---

## Datos académicos

- **Materia:** Inteligencia Artificial
- **Trabajo:** Trabajo Práctico 2
- **Carrera:** Ingeniería en Sistemas de Información
- **Institución:** Universidad Tecnológica Nacional, Facultad Regional Rosario (UTN FRRo)
- **Comisión:** K502

### Integrantes

| Apellido y nombre | Legajo |
|---|---|
| Arfuso, María de los Ángeles | 51454 |
| Consiglio, Micaela | 52049 |
| Diodati, Regina | 50473 |
| Mansilla, Delfina | 50353 |
| Maurutto, Francesca | 51752 |

---

## Funcionalidades

- Interfaz web en el navegador (Gradio).
- Extracción automática de preferencias: destino, días, personas, presupuesto, intereses, transporte y máximo de actividades por día.
- Itinerarios organizados por día y por turno (mañana, tarde y noche).
- Panel con el resumen del viaje y el resultado de la validación.
- Historial de conversaciones guardado en una base de datos SQLite, que se puede recuperar después de cerrar la aplicación.
- Memoria dentro de la conversación: se pueden pedir cambios sobre el itinerario anterior (por ejemplo, "cambialo a 2 días").

### Cobertura de la base de conocimiento

| Categoría | Contenido |
|---|---|
| Destinos | Buenos Aires, Córdoba, Rosario, Mendoza, Bariloche, Salta, Mar del Plata, Ushuaia |
| Intereses | Gastronomía, cultura, historia, naturaleza, aventura, playa, vinos |
| Planificación | Presupuesto, restricciones, reglas del itinerario, alojamiento, transporte |

Las fuentes de los documentos agregados están en [`docs/fuentes_rag.md`](docs/fuentes_rag.md).

---

## Cómo funciona

```
Consulta del usuario
      │
      ▼
1. Extracción de preferencias (src/user_preferences.py)
      │   + preferencias previas de la conversación, si es el mismo viaje
      ▼
2. Búsqueda en la base de conocimiento (RAG con Chroma + embeddings de Gemini)
      ▼
3. Lugares reales y rutas (API de Geoapify)
      ▼
4. Generación del itinerario (Gemini)
      ▼
5. Validación de días y actividades (src/validator.py)
      ▼
Respuesta en la interfaz + guardado en el historial (SQLite)
```

---

## Estructura del proyecto

```
TravelAI/
├── app.py                  # Interfaz web (Gradio)
├── main.py                 # Ejecución por consola con una consulta de ejemplo
├── indexar.py              # Regenera el vectorstore a partir de rag/
├── requirements.txt
├── rag/                    # Base de conocimiento (documentos .md)
│   ├── destinos/
│   ├── intereses/
│   └── planificacion/
├── vectorstore/            # Índice de Chroma ya generado
├── docs/
│   └── fuentes_rag.md      # Fuentes de los documentos del RAG
├── notebooks/              # Notebooks de desarrollo y demo
├── src/
│   ├── config.py           # Rutas, variables de entorno y modelo de Gemini
│   ├── travel_ai.py        # Pipeline principal
│   ├── user_preferences.py # Extracción de preferencias
│   ├── planner.py          # Armado del prompt y generación del plan
│   ├── llm.py              # Conexión con Gemini
│   ├── embeddings.py       # Embeddings de Gemini
│   ├── vectorstore.py      # Carga de Chroma
│   ├── retriever.py        # Búsqueda en la base de conocimiento
│   ├── geoapify_service.py # Lugares y rutas (Geoapify)
│   ├── validator.py        # Validación del itinerario
│   ├── rules.py            # Reglas de validación
│   └── historial.py        # Historial de conversaciones (SQLite)
└── test_*.py               # Pruebas de cada módulo
```

---

## Instalación

Requisitos: **Python 3.10 o superior** y **Git**.

1. Clonar el repositorio:
   ```
   git clone https://github.com/franmaurutto/TravelAI.git
   cd TravelAI
   ```

2. Crear y activar un entorno virtual:
   ```
   python -m venv .venv
   ```
   - Windows (PowerShell): `.venv\Scripts\activate`
   - Git Bash: `source .venv/Scripts/activate`
   - Mac / Linux: `source .venv/bin/activate`

3. Instalar las dependencias:
   ```
   pip install -r requirements.txt
   ```

4. Crear un archivo `.env` en la raíz del proyecto con las claves de las APIs:
   ```
   GEMINI_API_KEY=tu_clave_de_gemini
   GEOAPIFY_API_KEY=tu_clave_de_geoapify
   ```
   - Clave de Gemini: [Google AI Studio](https://aistudio.google.com)
   - Clave de Geoapify: [Geoapify](https://myprojects.geoapify.com)

   El archivo `.env` no se sube al repositorio.

---

## Uso

### Interfaz web

```
python app.py
```

Abrir en el navegador la dirección que aparece en la terminal (por defecto http://127.0.0.1:7860).

Ejemplo de consulta:

> Quiero viajar a Buenos Aires por 3 días. Somos 2 personas. Me interesa la gastronomía y la cultura. Prefiero caminar, con presupuesto medio y no hacer más de 3 actividades por día.

- **Nueva conversación** empieza un chat nuevo.
- En **Conversaciones guardadas** se puede hacer clic en una conversación anterior para recuperarla.
- Dentro de una conversación se pueden pedir cambios sobre el itinerario ("cambialo a 2 días", "agregale gastronomía"). Si se nombra otro destino, se toma como un viaje nuevo.

El historial se guarda en `historial.db`, que se crea solo la primera vez. Es local de cada computadora y no se sube al repositorio.

### Por consola

```
python main.py
```

Ejecuta una consulta de ejemplo y muestra el itinerario en la terminal.

### Regenerar la base de conocimiento

Si se agregan o modifican documentos en `rag/`, hay que regenerar el índice (con la aplicación cerrada):

```
python indexar.py
```

Tarda unos minutos porque envía los documentos en lotes, para respetar el límite de la cuota gratuita de Gemini. No hace falta correrlo para usar la aplicación: el índice ya está generado en `vectorstore/`.

### Pruebas

Cada módulo tiene un script de prueba que se ejecuta directamente. Por ejemplo:

```
python test_rules.py
python test_preferences.py
python test_validator.py
```

### Posibles errores

- **`503 ... high demand`**: el modelo de Gemini está saturado temporalmente. Esperar unos minutos y volver a intentar. Si persiste, se puede cambiar el modelo en `GEMINI_MODEL` (`src/config.py`).
- **`429 RESOURCE_EXHAUSTED`**: se superó la cuota gratuita de la API de Gemini. Esperar un minuto y volver a intentar.

---

## Correcciones implementadas

| Corrección | Implementación |
|---|---|
| 1. Interfaz web en Gradio o Streamlit | `app.py`: interfaz en Gradio con chat, panel de resumen del viaje y validación del itinerario. |
| 2. Historial de conversaciones en una base de datos | `src/historial.py`: base SQLite con tablas `conversaciones` y `mensajes`. Las conversaciones se listan en la interfaz y se recuperan con un clic, incluso después de cerrar la aplicación. |
| 3. Ampliar la base de información | 5 destinos nuevos, 3 intereses nuevos y 2 documentos de planificación en `rag/`; reconocimiento de los nuevos destinos e intereses en `src/user_preferences.py`; coordenadas y categorías en `src/geoapify_service.py`; script `indexar.py` para regenerar el índice. |

Además, se agregó memoria dentro de la conversación, para que el asistente tenga en cuenta los mensajes anteriores del mismo viaje.

---

## Tecnologías

Python · Gradio · LangChain · Chroma · Google Gemini · Geoapify · SQLite