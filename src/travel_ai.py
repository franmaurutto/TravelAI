from .retriever import crear_retriever
from .llm import generar_respuesta
from .planner import generar_plan
from .user_preferences import extraer_preferencias
from .validator import validar_itinerario


retriever = crear_retriever(k=4)

DESTINOS_DISPONIBLES = (
    "Buenos Aires, Córdoba, Rosario, Mendoza, Bariloche, "
    "Salta, Mar del Plata y Ushuaia"
)

def combinar_preferencias(previas, nuevas):
    """
    Combina las preferencias de la conversación con las del mensaje nuevo.
    Si el mensaje nombra OTRO destino, se toma como un viaje nuevo.
    Si no, se mantienen las anteriores y se cambian solo las indicadas ahora.
    Devuelve las preferencias combinadas y si es una continuación.
    """

    if not previas:
        return nuevas, False

    destino_nuevo = nuevas.get("destino")

    if destino_nuevo and destino_nuevo != previas.get("destino"):
        return nuevas, False

    combinadas = dict(previas)

    for clave, valor in nuevas.items():

        if clave == "intereses":
            combinadas["intereses"] = list(dict.fromkeys(
                (previas.get("intereses") or []) + valor
            ))

        elif valor is not None:
            combinadas[clave] = valor

    return combinadas, True

def planificar_viaje(consulta, historial=None, preferencias_previas=None):

    print("\n3. Extrayendo preferencias...")

    preferencias_nuevas = extraer_preferencias(consulta)

    preferencias, es_continuacion = combinar_preferencias(
        preferencias_previas,
        preferencias_nuevas
    )

    if es_continuacion:
        print("   → Continuación del viaje anterior: se mantienen sus preferencias.")

    print("\n4. Preferencias extraídas:")

    for clave, valor in preferencias.items():
        print(f"   {clave}: {valor}")

    if not preferencias.get("destino"):

        print("   → No se reconoció el destino.")

        return {
            "itinerario": (
                "No pude reconocer el destino de tu viaje. "
                f"Por ahora puedo planificar viajes a {DESTINOS_DISPONIBLES}. "
                "¿A cuál de estos destinos te gustaría ir?"
            ),
            "preferencias": preferencias,
            "validacion": {
                "valido": False,
                "errores": ["No se generó un itinerario porque no se reconoció el destino."]
            }
        }

    print("\n5. Generando plan...")

    respuesta = generar_plan(
        consulta,
        preferencias,
        retriever,
        generar_respuesta,
        historial=historial if es_continuacion else None
    )

    print("   → Validando itinerario...")

    validacion = validar_itinerario(
        respuesta,
        preferencias
    )

    if validacion["valido"]:

        print("   → ✓ Itinerario válido.")

    else:

        print("   → ⚠ El itinerario no cumple todas las reglas.")

        for error in validacion["errores"]:
            print(f"      - {error}")

    
    return {
        "itinerario": respuesta,
        "preferencias": preferencias,
        "validacion": validacion
    }


def travel_ai(consulta):
    """
    Versión original: devuelve solo el texto del itinerario
    (la usan main.py y los notebooks).
    """

    return planificar_viaje(consulta)["itinerario"]