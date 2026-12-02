"""
Genera assets/banner_cv.svg a partir de los archivos de la carpeta cv/.

Uso:  python generar_banner.py
Si cambias un dato en cv/*.json y vuelves a ejecutarlo, el banner se actualiza.
"""

import json
import textwrap
from html import escape
from pathlib import Path

# =====================================================================
# CONFIGURACIÓN
# =====================================================================

RAIZ = Path(__file__).parent
CARPETA_CV = RAIZ / "cv"
ARCHIVO_SALIDA = RAIZ / "assets" / "banner_cv.svg"

ARCHIVOS_ORIGEN = ["perfil.json", "experiencia.json", "habilidades.json", "cargos.json"]

DURACION_CICLO = 16          # segundos que dura una vuelta completa de la animación
FUENTE = "Segoe UI, Helvetica, Arial, sans-serif"

# Colores (estilo oscuro de GitHub)
FONDO, PANEL, BORDE = "#0d1117", "#161b22", "#30363d"
TEXTO, TEXTO_SUAVE, AZUL, VERDE = "#e6edf3", "#8b949e", "#58a6ff", "#3fb950"

# Posición del panel del CV (a la derecha)
PANEL_X, PANEL_ANCHO = 400, 470
INTERIOR_X = PANEL_X + 24
INTERIOR_ANCHO = PANEL_ANCHO - 48


# =====================================================================
# AYUDAS
# =====================================================================

def leer(nombre):
    with open(CARPETA_CV / nombre, encoding="utf-8") as f:
        return json.load(f)


def con_aparicion(inicio, contenido):
    """Envuelve el contenido en un grupo que aparece en el momento `inicio`
    (de 0 a 1 dentro del ciclo) y se desvanece al final para reiniciar."""
    fin = inicio + 0.03
    animacion = (
        f'<animate attributeName="opacity" values="0;0;1;1;0" '
        f'keyTimes="0;{inicio:.3f};{fin:.3f};0.94;1" '
        f'dur="{DURACION_CICLO}s" repeatCount="indefinite"/>'
    )
    return f"<g>{animacion}{contenido}</g>"


def texto(x, y, contenido, tamano=12, color=TEXTO, peso="400", ancla="start", fuente=FUENTE):
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fuente}" font-size="{tamano}" '
        f'font-weight="{peso}" fill="{color}" text-anchor="{ancla}">{escape(contenido)}</text>'
    )


# =====================================================================
# LECTURA DE LOS DATOS
# =====================================================================

perfil = leer("perfil.json")
experiencia = leer("experiencia.json")
habilidades = leer("habilidades.json")
cargos = leer("cargos.json")

# Contamos las herramientas que ya dominas (las "aprendiendo" no se cuentan)
total_herramientas = 0
for grupo in habilidades["grupos"]:
    for item in grupo["items"]:
        if isinstance(item, dict) and item.get("aprendiendo"):
            continue
        total_herramientas += 1


# =====================================================================
# PANEL DEL CV (derecha): se va armando por partes
# =====================================================================

panel = []
y = 30   # arriba del panel

# --- Encabezado ---
panel.append(con_aparicion(0.08,
    texto(INTERIOR_X, y + 40, perfil["nombre"], 22, TEXTO, "700")
    + texto(INTERIOR_X, y + 62, perfil["titular"], 13, AZUL)
))

# --- Tres indicadores ---
y_tarjetas = y + 82
ancho_tarjeta, separacion = 132, 13
indicadores = [
    (educacion["ciclo"], "Estudios en curso"),
    (experiencia["rubro"], "Rubro de trabajo"),
    (str(total_herramientas), "Herramientas"),
]
for i, (valor, etiqueta) in enumerate(indicadores):
    x = INTERIOR_X + i * (ancho_tarjeta + separacion)
    tarjeta = (
        f'<rect x="{x}" y="{y_tarjetas}" width="{ancho_tarjeta}" height="62" rx="8" fill="{FONDO}" stroke="{BORDE}"/>'
        + texto(x + 14, y_tarjetas + 28, valor, 18, TEXTO, "700")
        + texto(x + 14, y_tarjetas + 48, etiqueta, 11, TEXTO_SUAVE)
    )
    panel.append(con_aparicion(0.16 + i * 0.04, tarjeta))

# --- Habilidades (etiquetas que van apareciendo) ---
y = y_tarjetas + 62 + 30
panel.append(con_aparicion(0.30, texto(INTERIOR_X, y, "Habilidades", 12, TEXTO_SUAVE, "700")))
y += 14

total_chips = sum(len(g["items"]) for g in habilidades["grupos"])
numero_chip = 0
x_chips_inicio = INTERIOR_X + 100

for grupo in habilidades["grupos"]:
    x = x_chips_inicio
    y_fila = y
    for item in grupo["items"]:
        nombre = item["nombre"] if isinstance(item, dict) else item
        aprendiendo = isinstance(item, dict) and item.get("aprendiendo")
        ancho = len(nombre) * 6.4 + 18

        # Si no cabe en la línea, pasamos a la siguiente
        if x + ancho > INTERIOR_X + INTERIOR_ANCHO:
            x = x_chips_inicio
            y_fila += 28

        borde = f'stroke="{grupo["color"]}"' + (' stroke-dasharray="3 2"' if aprendiendo else "")
        chip = (
            f'<rect x="{x:.1f}" y="{y_fila}" width="{ancho:.1f}" height="22" rx="6" fill="{FONDO}" {borde}/>'
            + texto(x + ancho / 2, y_fila + 15, nombre, 11, TEXTO, ancla="middle")
        )
        # La etiqueta del grupo aparece junto con su primer chip
        if x == x_chips_inicio and y_fila == y:
            chip += texto(INTERIOR_X, y_fila + 15, grupo["nombre"], 11, grupo["color"], "700")

        inicio = 0.34 + 0.26 * numero_chip / total_chips
        panel.append(con_aparicion(inicio, chip))
        numero_chip += 1
        x += ancho + 6

    y = y_fila + 22 + 12

# --- Trayectoria (línea de tiempo) ---
y += 14
panel.append(con_aparicion(0.62, texto(INTERIOR_X, y, "Trayectoria", 12, TEXTO_SUAVE, "700")))
y_linea = y + 28

pasos = experiencia["trayectoria"]
espacio = INTERIOR_ANCHO / len(pasos)
ultima_linea_y = y_linea

for i, paso in enumerate(pasos):
    cx = INTERIOR_X + espacio * (i + 0.5)
    actual = paso.get("actual", False)
    color = VERDE if actual else AZUL

    contenido = ""
    if i > 0:
        cx_anterior = INTERIOR_X + espacio * (i - 0.5)
        contenido += f'<line x1="{cx_anterior + 7:.1f}" y1="{y_linea}" x2="{cx - 7:.1f}" y2="{y_linea}" stroke="{BORDE}" stroke-width="2"/>'

    contenido += f'<circle cx="{cx:.1f}" cy="{y_linea}" r="6" fill="{color}">'
    if actual:
        contenido += '<animate attributeName="opacity" values="1;0.35;1" dur="2s" repeatCount="indefinite"/>'
    contenido += "</circle>"

    lineas = textwrap.wrap(paso["texto"], 14)
    for n, linea in enumerate(lineas):
        contenido += texto(cx, y_linea + 24 + n * 14, linea, 11, TEXTO if actual else TEXTO_SUAVE, ancla="middle")
        ultima_linea_y = max(ultima_linea_y, y_linea + 24 + n * 14)

    panel.append(con_aparicion(0.66 + i * 0.045, contenido))

PANEL_BASE = ultima_linea_y + 26
PANEL_ALTO = PANEL_BASE - 30
ALTO_TOTAL = PANEL_BASE + 30
centro = 30 + PANEL_ALTO / 2


# =====================================================================
# LADO IZQUIERDO: archivos de origen -> Python -> panel
# =====================================================================

izquierda = []
ALTO_ARCHIVO, SEP_ARCHIVO = 44, 18
bloque = len(ARCHIVOS_ORIGEN) * ALTO_ARCHIVO + (len(ARCHIVOS_ORIGEN) - 1) * SEP_ARCHIVO
y_primer_archivo = centro - bloque / 2

NODO_X, NODO_ANCHO = 250, 100

izquierda.append(texto(30, y_primer_archivo - 14, "cv/  ·  datos de origen", 11, TEXTO_SUAVE, "700"))

for i, nombre_archivo in enumerate(ARCHIVOS_ORIGEN):
    ya = y_primer_archivo + i * (ALTO_ARCHIVO + SEP_ARCHIVO)
    cy = ya + ALTO_ARCHIVO / 2
    izquierda.append(f'<path d="M200 {cy:.1f} L{NODO_X} {centro:.1f}" stroke="{BORDE}" stroke-width="1.5" fill="none"/>')
    izquierda.append(
        f'<rect x="30" y="{ya:.1f}" width="170" height="{ALTO_ARCHIVO}" rx="8" fill="{PANEL}" stroke="{BORDE}"/>'
        f'<rect x="30" y="{ya + 10:.1f}" width="3" height="{ALTO_ARCHIVO - 20}" fill="{AZUL}"/>'
        + texto(46, cy + 4, nombre_archivo, 13, TEXTO, fuente="Consolas, Menlo, monospace")
    )
    # Un "paquete de datos" viaja del archivo al nodo de Python
    izquierda.append(
        f'<circle r="4" fill="{AZUL}"><animateMotion path="M200 {cy:.1f} L{NODO_X} {centro:.1f}" '
        f'dur="2.4s" begin="{i * 0.6}s" repeatCount="indefinite"/></circle>'
    )

# Nodo de Python
izquierda.append(
    f'<rect x="{NODO_X}" y="{centro - 32:.1f}" width="{NODO_ANCHO}" height="64" rx="10" fill="{PANEL}" stroke="{BORDE}" stroke-width="2">'
    f'<animate attributeName="stroke" values="{BORDE};{VERDE};{BORDE}" dur="2.4s" repeatCount="indefinite"/></rect>'
    + texto(NODO_X + NODO_ANCHO / 2, centro - 4, "Python", 15, TEXTO, "700", "middle")
    + texto(NODO_X + NODO_ANCHO / 2, centro + 16, "generar_banner.py", 10, TEXTO_SUAVE, ancla="middle")
)

# Flecha del nodo al panel, con paquete verde
izquierda.append(f'<line x1="{NODO_X + NODO_ANCHO}" y1="{centro:.1f}" x2="{PANEL_X}" y2="{centro:.1f}" stroke="{BORDE}" stroke-width="1.5"/>')
izquierda.append(
    f'<circle r="4" fill="{VERDE}"><animateMotion path="M{NODO_X + NODO_ANCHO} {centro:.1f} L{PANEL_X} {centro:.1f}" '
    f'dur="1.2s" repeatCount="indefinite"/></circle>'
)

# Nota de estado
y_nota = y_primer_archivo + bloque + 34
izquierda.append(
    f'<circle cx="38" cy="{y_nota - 4:.1f}" r="4" fill="{VERDE}"><animate attributeName="opacity" values="1;0.2;1" dur="2s" repeatCount="indefinite"/></circle>'
    + texto(50, y_nota, "se regenera al editar los datos", 12, TEXTO_SUAVE)
)


# =====================================================================
# ARMAR EL SVG
# =====================================================================

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{ALTO_TOTAL:.0f}" viewBox="0 0 900 {ALTO_TOTAL:.0f}" role="img" aria-labelledby="t d">
  <title id="t">CV en formato dashboard</title>
  <desc id="d">Archivos del CV pasan por un script de Python y arman un panel con indicadores, habilidades y trayectoria.</desc>
  <rect x="1" y="1" width="898" height="{ALTO_TOTAL - 2:.0f}" rx="14" fill="{FONDO}" stroke="{BORDE}"/>
  {"".join(izquierda)}
  <rect x="{PANEL_X}" y="30" width="{PANEL_ANCHO}" height="{PANEL_ALTO:.0f}" rx="12" fill="{PANEL}" stroke="{BORDE}"/>
  {"".join(panel)}
</svg>
"""

ARCHIVO_SALIDA.parent.mkdir(exist_ok=True)
ARCHIVO_SALIDA.write_text(svg, encoding="utf-8")
print(f"Banner generado: {ARCHIVO_SALIDA}")
