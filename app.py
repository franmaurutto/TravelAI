"""
Interfaz web de TravelAI con Gradio.

Ejecutar desde la raíz del proyecto:

    python app.py

y abrir en el navegador http://127.0.0.1:7860
"""

import gradio as gr

from src.travel_ai import planificar_viaje
from src import historial as db


# --------------------------------------------------
# Textos fijos de la interfaz
# --------------------------------------------------

ENCABEZADO = """
<div class="encabezado">
  <h1>TravelAI</h1>
  <p>Asistente de planificación de viajes. Contanos destino, días, cantidad de
  personas, intereses, presupuesto, transporte y cuántas actividades por día
  querés hacer, y armamos un itinerario a tu medida.</p>
</div>
"""

PLACEHOLDER_CHAT = """
<div class="chat-vacio">
  <strong>¿A dónde querés viajar?</strong><br>
  Escribí tu consulta abajo o elegí uno de los ejemplos.
</div>
"""

EJEMPLOS = [
    "Quiero viajar a Buenos Aires por 3 días. Somos 2 personas. "
    "Me interesa la gastronomía y la cultura. Prefiero caminar, "
    "con presupuesto medio y no hacer más de 3 actividades por día.",

    "Vamos a Córdoba 2 días, somos cuatro personas. Nos gusta la "
    "naturaleza y la historia. Vamos en auto, presupuesto bajo, "
    "máximo 2 actividades por día.",

    "Quiero conocer Rosario en 1 día, viajo solo (1 persona), me interesa "
    "la cultura, presupuesto alto, a pie y hasta 4 actividades.",
]

NOMBRES_PREFERENCIAS = {
    "destino": "Destino",
    "dias": "Días",
    "personas": "Personas",
    "presupuesto": "Presupuesto",
    "intereses": "Intereses",
    "transporte": "Transporte",
    "max_actividades_dia": "Máx. actividades por día",
}

RESUMEN_VACIO = '<p class="vacio">Todavía no hay consultas.</p>'


# --------------------------------------------------
# Estilos
# --------------------------------------------------

TEMA = gr.themes.Soft(
    primary_hue="teal",
    neutral_hue="slate",
    radius_size="lg",
    font=[gr.themes.GoogleFont("Inter"), "system-ui", "sans-serif"],
)

CSS = """
.gradio-container { max-width: 1200px !important; margin: 0 auto !important; }

.encabezado h1 {
    font-size: 2rem; font-weight: 700; margin: 0 0 .25rem 0;
    color: var(--color-accent);
}
.encabezado p { margin: 0; color: var(--body-text-color-subdued); max-width: 760px; }

.chat-vacio { text-align: center; color: var(--body-text-color-subdued); line-height: 1.7; }
.chat-vacio strong { color: var(--body-text-color); font-size: 1.1rem; }

.panel {
    border: 1px solid var(--border-color-primary);
    border-radius: var(--radius-lg);
    padding: 1rem 1.25rem;
    background: var(--block-background-fill);
}
.panel h3 {
    font-size: .8rem; text-transform: uppercase; letter-spacing: .06em;
    color: var(--body-text-color-subdued); margin: 0 0 .75rem 0;
}
.fila {
    display: flex; justify-content: space-between; gap: 1rem;
    padding: .45rem 0; border-bottom: 1px solid var(--border-color-primary);
}
.fila:last-child { border-bottom: none; }
.fila .clave { color: var(--body-text-color-subdued); }
.fila .valor { font-weight: 600; text-align: right; }
.fila .falta { font-weight: 400; color: var(--body-text-color-subdued); font-style: italic; }

.estado { padding: .6rem .8rem; border-radius: var(--radius-md); font-weight: 600; }
.estado.ok  { background: rgba(20, 184, 166, .12); color: var(--color-accent); }
.estado.mal { background: rgba(245, 158, 11, .14); color: #b45309; }
.dark .estado.mal { color: #fbbf24; }
.estado ul { margin: .4rem 0 0 1.1rem; font-weight: 400; }

.caja-historial {
    border: 1px solid var(--border-color-primary) !important;
    border-radius: var(--radius-lg) !important;
    padding: 1rem 1.25rem !important;
    background: var(--block-background-fill) !important;
    gap: .6rem !important;
}
.lista-historial { max-height: 260px; overflow-y: auto; }
.lista-historial .wrap { display: flex !important; flex-direction: column !important; gap: .35rem !important; }
.lista-historial label {
    width: 100% !important; margin: 0 !important; cursor: pointer;
    padding: .55rem .75rem !important; border-radius: var(--radius-md) !important;
    border: 1px solid var(--border-color-primary) !important;
    background: var(--background-fill-primary) !important;
    font-size: .9rem;
}
.lista-historial label:hover { border-color: var(--color-accent) !important; }
.lista-historial label.selected {
    border-color: var(--color-accent) !important;
    background: rgba(20, 184, 166, .12) !important;
}
.lista-historial label.selected, .lista-historial label.selected * { color: var(--body-text-color) !important; }
.lista-historial input[type="radio"] { display: none !important; }

.caja-historial h3 {
    font-size: .8rem !important; text-transform: uppercase; letter-spacing: .06em;
    color: var(--body-text-color-subdued) !important; margin: 0 !important; font-weight: 600;
}

.vacio { color: var(--body-text-color-subdued); font-style: italic; margin: 0; }

footer { display: none !important; }
"""


# --------------------------------------------------
# Formateo del panel lateral
# --------------------------------------------------

def formatear_preferencias(preferencias):

    filas = ""

    for clave, nombre in NOMBRES_PREFERENCIAS.items():

        valor = preferencias.get(clave)

        if isinstance(valor, list):
            valor = ", ".join(valor) if valor else None

        if valor is None:
            valor_html = '<span class="valor falta">no indicado</span>'
        else:
            valor_html = f'<span class="valor">{valor}</span>'

        filas += f'<div class="fila"><span class="clave">{nombre}</span>{valor_html}</div>'

    return filas


def formatear_validacion(validacion):

    if validacion["valido"]:
        return '<div class="estado ok">El itinerario cumple las reglas de días y actividades.</div>'

    errores = "".join(f"<li>{error}</li>" for error in validacion["errores"])

    return f'<div class="estado mal">El itinerario no cumple todas las reglas:<ul>{errores}</ul></div>'


def armar_panel(preferencias_html, validacion_html):

    return f"""
<div class="panel">
  <h3>Resumen del viaje</h3>
  {preferencias_html}
</div>
<div class="panel" style="margin-top: 1rem;">
  <h3>Validación del itinerario</h3>
  {validacion_html}
</div>
"""


PANEL_INICIAL = armar_panel(RESUMEN_VACIO, RESUMEN_VACIO)


# --------------------------------------------------
# Historial (base de datos)
# --------------------------------------------------

def opciones_historial():
    """
    Arma la lista de conversaciones guardadas para el desplegable:
    se muestra la fecha y el título, y el valor es el id.
    """

    opciones = []

    for conversacion in db.listar_conversaciones():

        # "2026-12-10 10:49:22" -> "10/12 10:49"
        fecha = conversacion["creada_en"]
        fecha = f"{fecha[8:10]}/{fecha[5:7]} {fecha[11:16]}"
        opciones.append((f"{fecha}  ·  {conversacion['titulo']}", conversacion["id"]))

    return opciones


def actualizar_selector(valor=None):

    return gr.update(choices=opciones_historial(), value=valor)


# --------------------------------------------------
# Lógica del chat
# --------------------------------------------------

def responder(mensaje, historial, conversacion_id):

    mensaje = (mensaje or "").strip()

    if not mensaje:
        return historial, "", gr.update(), conversacion_id, gr.update()

    historial = historial + [{"role": "user", "content": mensaje}]

    historial_previo = []
    preferencias_previas = None

    if conversacion_id is not None:

        mensajes_previos = db.obtener_mensajes(conversacion_id)

        historial_previo = [
            (m["rol"], m["contenido"]) for m in mensajes_previos
        ]

        for m in reversed(mensajes_previos):
            if m["rol"] == "assistant" and m["datos"]:
                preferencias_previas = m["datos"]["preferencias"]
                break

    try:

        resultado = planificar_viaje(mensaje, historial_previo, preferencias_previas)

    except Exception as e:

        historial = historial + [{
            "role": "assistant",
            "content": f"No se pudo generar el itinerario: {e}"
        }]

        return historial, "", PANEL_INICIAL, conversacion_id, gr.update()

    historial = historial + [
        {"role": "assistant", "content": resultado["itinerario"]}
    ]

    panel = armar_panel(
        formatear_preferencias(resultado["preferencias"]),
        formatear_validacion(resultado["validacion"])
    )

    if conversacion_id is None:
        conversacion_id = db.crear_conversacion(mensaje)

    db.guardar_mensaje(conversacion_id, "user", mensaje)
    db.guardar_mensaje(
        conversacion_id,
        "assistant",
        resultado["itinerario"],
        datos={
            "preferencias": resultado["preferencias"],
            "validacion": resultado["validacion"]
        }
    )
    db.actualizar_titulo(conversacion_id)

    return historial, "", panel, conversacion_id, actualizar_selector(conversacion_id)

def nueva_conversacion():

    return [], "", PANEL_INICIAL, None, actualizar_selector(None)


def abrir_conversacion(conversacion_id):
    """
    Recupera una conversación guardada y la muestra en el chat,
    junto con el resumen de la última respuesta.
    """

    if conversacion_id is None:
        return gr.update(), gr.update(), gr.update()

    mensajes = db.obtener_mensajes(conversacion_id)

    historial = [
        {"role": m["rol"], "content": m["contenido"]}
        for m in mensajes
    ]

    panel = PANEL_INICIAL

    for m in reversed(mensajes):

        if m["rol"] == "assistant" and m["datos"]:

            panel = armar_panel(
                formatear_preferencias(m["datos"]["preferencias"]),
                formatear_validacion(m["datos"]["validacion"])
            )
            break

    return historial, panel, conversacion_id


def eliminar_conversacion(seleccionada, conversacion_actual):

    if seleccionada is None:
        return gr.update(), gr.update(), conversacion_actual, gr.update()

    db.eliminar_conversacion(seleccionada)

    # Si se borró la conversación que estaba abierta, se limpia el chat
    if seleccionada == conversacion_actual:
        return [], PANEL_INICIAL, None, actualizar_selector(None)

    return gr.update(), gr.update(), conversacion_actual, actualizar_selector(conversacion_actual)


# --------------------------------------------------
# Armado de la interfaz
# --------------------------------------------------

def crear_interfaz():

    with gr.Blocks(title="TravelAI") as demo:

        gr.HTML(ENCABEZADO)

        conversacion_id = gr.State(None)

        with gr.Row(equal_height=False):

            with gr.Column(scale=3):

                chatbot = gr.Chatbot(
                    show_label=False,
                    height=520,
                    placeholder=PLACEHOLDER_CHAT,
                )

                with gr.Row():

                    entrada = gr.Textbox(
                        placeholder="Ej: Quiero viajar a Rosario por 2 días con presupuesto medio...",
                        show_label=False,
                        scale=5,
                        lines=2,
                        max_lines=6,
                    )

                    with gr.Column(scale=1, min_width=140):
                        boton_enviar = gr.Button("Planificar", variant="primary")
                        boton_limpiar = gr.Button("Nueva conversación", variant="secondary")

                gr.Examples(
                    examples=EJEMPLOS,
                    inputs=entrada,
                    label="Probá con un ejemplo",
                )

            with gr.Column(scale=2):

                with gr.Column(elem_classes="panel caja-historial"):

                    gr.HTML("<h3>Conversaciones guardadas</h3>")

                    selector = gr.Radio(
                        choices=[],
                        value=None,
                        show_label=False,
                        container=False,
                        elem_classes="lista-historial",
                    )

                    boton_eliminar = gr.Button(
                        "Eliminar conversación seleccionada",
                        size="sm",
                        variant="secondary",
                    )

                panel = gr.HTML(PANEL_INICIAL)

        salidas_chat = [chatbot, entrada, panel, conversacion_id, selector]

        boton_enviar.click(responder, inputs=[entrada, chatbot, conversacion_id], outputs=salidas_chat)
        entrada.submit(responder, inputs=[entrada, chatbot, conversacion_id], outputs=salidas_chat)
        boton_limpiar.click(nueva_conversacion, outputs=salidas_chat)

        # Al hacer clic en una conversación de la lista, se abre
        selector.input(
            abrir_conversacion,
            inputs=selector,
            outputs=[chatbot, panel, conversacion_id]
        )

        boton_eliminar.click(
            eliminar_conversacion,
            inputs=[selector, conversacion_id],
            outputs=[chatbot, panel, conversacion_id, selector]
        )

        # Al abrir o recargar la página se carga la lista de conversaciones
        demo.load(actualizar_selector, outputs=selector)

    return demo


if __name__ == "__main__":

    crear_interfaz().launch(theme=TEMA, css=CSS)