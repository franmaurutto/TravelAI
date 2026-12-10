import re


def extraer_preferencias(consulta):

    texto = consulta.lower()

    preferencias = {
        "destino": None,
        "dias": None,
        "personas": None,
        "presupuesto": None,
        "intereses": [],
        "transporte": None,
        "max_actividades_dia": None
    }

    destinos = {
        "buenos aires": "Buenos Aires",
        "rosario": "Rosario",
        "córdoba": "Córdoba",
        "cordoba": "Córdoba",
        "mendoza": "Mendoza",
        "bariloche": "Bariloche",
        "salta": "Salta",
        "mar del plata": "Mar del Plata",
        "mardel": "Mar del Plata",
        "ushuaia": "Ushuaia"
    }

    for nombre, destino in destinos.items():
        if nombre in texto:
            preferencias["destino"] = destino
            break

    match = re.search(
        r"(\d+)\s*d[ií]as?",
        texto
    )

    if match:
        preferencias["dias"] = int(match.group(1))

    match = re.search(
        r"\b(\d+)\s*personas?\b",
        texto
    )

    if match:
        preferencias["personas"] = int(match.group(1))

    else:

        numeros_personas = {
            "una": 1,
            "uno": 1,
            "dos": 2,
            "tres": 3,
            "cuatro": 4,
            "cinco": 5,
            "seis": 6,
            "siete": 7,
            "ocho": 8,
            "nueve": 9,
            "diez": 10
        }

        for palabra, numero in numeros_personas.items():

            patron = rf"\b{palabra}\s+personas?\b"

            if re.search(patron, texto):
                preferencias["personas"] = numero
                break

    if re.search(r"\bpresupuesto\s+bajo\b", texto):
        preferencias["presupuesto"] = "bajo"

    elif re.search(r"\bpresupuesto\s+medio\b", texto):
        preferencias["presupuesto"] = "medio"

    elif re.search(r"\bpresupuesto\s+alto\b", texto):
        preferencias["presupuesto"] = "alto"

    elif re.search(r"\bpresupuesto\s+moderado\b", texto):
        preferencias["presupuesto"] = "medio"

    intereses_disponibles = {
        "gastronomía": [
            "gastronomía",
            "gastronomia",
            "comida",
            "comer",
            "restaurantes"
        ],

        "cultura": [
            "cultura",
            "cultural"
        ],

        "historia": [
            "historia",
            "histórico",
            "historico"
        ],

        "naturaleza": [
            "naturaleza",
            "parques",
            "aire libre"
        ],

        
        "aventura": [
            "aventura",
            "trekking",
            "senderismo",
            "rafting",
            "kayak",
            "escalada",
            "esquí",
            "esqui"
        ],

        "playa": [
            "playa",
            "balneario",
            "descanso",
            "relax"
        ],

        "vinos": [
            "vino",
            "bodega",
            "enoturismo",
            "vendimia"
        ]
    }

    for interes, palabras in intereses_disponibles.items():

        for palabra in palabras:

            if palabra in texto:
                preferencias["intereses"].append(interes)
                break

    if re.search(
        r"\b(caminar|caminando|a pie|pie)\b",
        texto
    ):
        preferencias["transporte"] = "caminar"

    elif "transporte público" in texto:
        preferencias["transporte"] = "transporte público"

    elif re.search(
        r"\b(auto|automóvil|coche)\b",
        texto
    ):
        preferencias["transporte"] = "auto"

    match = re.search(
    r"(?:m[aá]ximo|max|m[aá]s de|hasta)"
    r"(?:\s+\w+){0,4}\s+(\d+)\s*actividades?",
    texto
)

    if match:
        preferencias["max_actividades_dia"] = int(
            match.group(1)
        )

    return preferencias