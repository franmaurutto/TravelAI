import re

from .rules import validar_max_actividades, validar_dias


def contar_dias(itinerario):
    """
    Cuenta los días diferentes del itinerario.

    Busca formatos como:
    Día 1
    Día 2
    Día 3

    Se utiliza el número del día para evitar contar
    nuevamente las menciones que aparecen en consejos
    o explicaciones posteriores.
    """

    patron = r"\bDía\s+(\d+)\b"

    coincidencias = re.findall(
        patron,
        itinerario,
        flags=re.IGNORECASE
    )

    dias = {int(numero) for numero in coincidencias}

    return len(dias)

ETIQUETAS_ACTIVIDAD = [
    "nombre del lugar",
    "qué hacer",
    "por qué se recomienda"
]

def contar_actividades_por_dia(itinerario):
    """
    Cuenta aproximadamente las actividades de cada día.

    Gemini suele escribir los encabezados con formato Markdown o
    emojis (por ejemplo "**Día 1**" o "### 🗓️ Día 1"), por eso se
    ignoran esos símbolos al buscar el encabezado.

    Como el prompt pide indicar para cada parada "Nombre del lugar",
    "Qué hacer" y "Por qué se recomienda", se cuenta cuántas veces
    aparece cada etiqueta en el día y se toma la mayor. Si el día no
    tiene etiquetas, se cuentan las líneas que empiezan con guion
    o viñeta, como en la versión original.
    """

    lineas = itinerario.splitlines()

    etiquetas_por_dia = {}
    vinetas_por_dia = {}
    dia_actual = None

    for linea in lineas:
        linea = linea.strip()

        match = re.match(
            r"^[\W_]*Día\s+(\d+)",
            linea,
            flags=re.IGNORECASE
        )

        if match:
            dia_actual = int(match.group(1))
            etiquetas_por_dia.setdefault(
                dia_actual,
                {etiqueta: 0 for etiqueta in ETIQUETAS_ACTIVIDAD}
            )
            vinetas_por_dia.setdefault(dia_actual, 0)
            continue

        if dia_actual is None:
            continue

        linea_minuscula = linea.lower()

        for etiqueta in ETIQUETAS_ACTIVIDAD:
            if etiqueta in linea_minuscula:
                etiquetas_por_dia[dia_actual][etiqueta] += 1

        if linea.startswith("-") or linea.startswith("•"):
            vinetas_por_dia[dia_actual] += 1

    actividades_por_dia = {}

    for dia, conteos in etiquetas_por_dia.items():

        maximo_etiquetas = max(conteos.values())

        if maximo_etiquetas > 0:
            actividades_por_dia[dia] = maximo_etiquetas
        else:
            actividades_por_dia[dia] = vinetas_por_dia[dia]

    return actividades_por_dia


def validar_itinerario(itinerario, preferencias):
    """
    Valida que el itinerario generado respete
    las restricciones principales del usuario.
    """

    errores = []

    dias_generados = contar_dias(itinerario)
    dias_solicitados = preferencias.get("dias")

    if not validar_dias(dias_generados, dias_solicitados):
        errores.append(
            f"Se solicitaron {dias_solicitados} días, "
            f"pero se generaron {dias_generados}."
        )

    actividades_por_dia = contar_actividades_por_dia(itinerario)

    max_actividades = preferencias.get(
        "max_actividades_dia"
    )

    if max_actividades is not None:

        for dia, cantidad in actividades_por_dia.items():

            if not validar_max_actividades(
                cantidad,
                max_actividades
            ):
                errores.append(
                    f"El día {dia} tiene {cantidad} actividades "
                    f"y el máximo permitido es "
                    f"{max_actividades}."
                )

    if errores:
        return {
            "valido": False,
            "errores": errores
        }

    return {
        "valido": True,
        "errores": []
    }