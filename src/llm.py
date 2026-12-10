import concurrent.futures
from google import genai

from .config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    GEMINI_MODEL_RESPALDO,
    GEMINI_TIEMPO_MAXIMO
)


client = genai.Client(
    api_key=GEMINI_API_KEY,
    http_options={
        "timeout": GEMINI_TIEMPO_MAXIMO * 1000
    }
)

ejecutor = concurrent.futures.ThreadPoolExecutor(max_workers=4)

def generar_respuesta(prompt):
    """
    Llama a Gemini con el modelo principal. Si falla o no responde en
    GEMINI_TIEMPO_MAXIMO segundos, reintenta con el modelo de respaldo.
    """

    ultimo_error = None

    for modelo in [GEMINI_MODEL, GEMINI_MODEL_RESPALDO]:

        print(f"      → Llamando a Gemini ({modelo})...")

        tarea = ejecutor.submit(
            client.interactions.create,
            model=modelo,
            input=prompt
        )

        try:

            respuesta = tarea.result(timeout=GEMINI_TIEMPO_MAXIMO)

            print("      → Respuesta recibida de Gemini.")

            return respuesta.output_text

        except concurrent.futures.TimeoutError:

            print(f"\n      ⏱ El modelo {modelo} no respondió en {GEMINI_TIEMPO_MAXIMO} segundos.")
            ultimo_error = TimeoutError(f"{modelo} superó el tiempo máximo")

        except Exception as e:

            print(f"\n      ❌ Error con el modelo {modelo}:")
            print(f"      {e}")
            ultimo_error = e

    raise RuntimeError(
        "No se pudo obtener una respuesta de Gemini. "
        "Revisá la cuota, la API key y el estado del servicio."
    ) from ultimo_error