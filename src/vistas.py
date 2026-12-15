"""HTML y CSS de la demo. Funciones puras: reciben datos y devuelven texto.

Cada fragmento va en una sola línea y sin sangría: el Markdown de Streamlit
trata las líneas con 4 espacios como código y los saltos en blanco como cortes
de bloque HTML. Todo texto del usuario pasa por `_esc`.
"""

import html

from prediccion import (ACIERTO_POR_NIVEL, MAX_PALABRAS, MIN_PALABRAS,
                        UMBRAL_CONFIANZA_ALTA, UMBRAL_CONFIANZA_MEDIA)

REPO_URL = "https://github.com/LuisLazaroMachado/analisis-sentimiento-noticias"

COLORES = {"Negativo": "#E2527A", "Neutro": "#8A97A6", "Positivo": "#35C2A3"}

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@500;700&family=DM+Mono:wght@400;500&family=Instrument+Sans:wght@400;500;600&display=swap');
:root {
  --fondo: #0F1419;
  --superficie: #171E26;
  --texto: #E6EBF0;
  --texto-2: #93A1AF;
  --linea: #2A343F;
  --retic: rgba(230,235,240,.035);
  --acento: #F2B84B;
  --neg: #E2527A;
  --neu: #8A97A6;
  --pos: #35C2A3;
  --display: 'Bricolage Grotesque', 'Segoe UI', system-ui, sans-serif;
  --cuerpo: 'Instrument Sans', 'Segoe UI', system-ui, sans-serif;
  --mono: 'DM Mono', ui-monospace, 'Cascadia Mono', Consolas, monospace;
}

.stApp {
  background-color: var(--fondo);
  background-image:
    radial-gradient(ellipse 60% 40% at 50% -10%, rgba(242,184,75,.06), transparent 70%),
    linear-gradient(var(--retic) 1px, transparent 1px),
    linear-gradient(90deg, var(--retic) 1px, transparent 1px);
  background-size: auto, 32px 32px, 32px 32px;
  font-family: var(--cuerpo);
  color: var(--texto);
}

html, body, .stApp, .stMarkdown, .stMarkdown p { font-family: var(--cuerpo); font-size: 17px; }
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { visibility: hidden; height: 0; }
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1180px; padding: 2.4rem 1.5rem 4rem; }

/* ---------- Cabecera ---------- */
.nz-mast { display: flex; flex-wrap: wrap; gap: 1.5rem 3rem; align-items: end; justify-content: space-between;
           padding-bottom: 1.6rem; border-bottom: 2px solid var(--texto); margin-bottom: 2rem; }
.nz-mast-txt { flex: 1 1 520px; }
.nz-kicker, .nz-etq, .nz-cont, .nz-stat span, .nz-terminos li, .nz-real, .nz-pie-et {
  font-family: var(--mono); font-size: 12px; letter-spacing: .09em; text-transform: uppercase; color: var(--texto-2); }
.nz-mast h1 { font-family: var(--display); font-weight: 500; font-size: clamp(2.1rem, 5vw, 3.5rem); line-height: 1.05;
              letter-spacing: -.02em; margin: .5rem 0 .9rem; padding: 0; color: var(--texto); }
.nz-mast h1 em { font-style: normal; color: var(--acento); }
.nz-lede { max-width: 56ch; color: var(--texto-2); margin: 0; line-height: 1.55; }
.nz-stat { text-align: right; }
.nz-stat b { display: block; font-family: var(--display); font-weight: 500; font-size: 3.4rem; line-height: 1; letter-spacing: -.02em; }
.nz-stat span { display: block; margin-top: .3rem; }

/* ---------- Entradas de Streamlit ---------- */
label[data-testid="stWidgetLabel"] p { font-family: var(--mono) !important; font-size: 12px !important;
  letter-spacing: .09em; text-transform: uppercase; color: var(--texto-2) !important; }
div[data-baseweb="textarea"], div[data-baseweb="base-input"], div[data-baseweb="input"] {
  background: var(--superficie) !important; border-radius: 2px !important; border-color: var(--linea) !important; }
div[data-baseweb="textarea"]:focus-within, div[data-baseweb="base-input"]:focus-within {
  border-color: var(--texto) !important; box-shadow: none !important; }
.stTextArea textarea, .stTextInput input { font-family: var(--cuerpo) !important; font-size: 17px !important;
  line-height: 1.55; color: var(--texto) !important; background: var(--superficie) !important; }
.stButton > button { font-family: var(--mono); font-size: 12px; letter-spacing: .1em; text-transform: uppercase;
  border-radius: 2px; padding: .7rem 1.1rem; width: 100%; transition: background .18s, color .18s, transform .18s, border-color .18s; }
.stButton > button[kind="primary"], .stButton > button[data-testid="stBaseButton-primary"] {
  background: var(--texto); color: var(--fondo); border: 1px solid var(--texto); }
.stButton > button[kind="primary"]:hover:not(:disabled), .stButton > button[data-testid="stBaseButton-primary"]:hover:not(:disabled) {
  background: var(--acento); border-color: var(--acento); color: var(--fondo); transform: translateY(-1px); }
.stButton > button[kind="secondary"], .stButton > button[data-testid="stBaseButton-secondary"] {
  background: transparent; color: var(--texto); border: 1px solid var(--texto); }
.stButton > button[kind="secondary"]:hover, .stButton > button[data-testid="stBaseButton-secondary"]:hover {
  background: var(--texto); color: var(--fondo); }
.stButton > button:focus-visible { outline: 2px solid var(--acento); outline-offset: 2px; }
.stButton > button:disabled { opacity: .35; cursor: not-allowed; }

/* ---------- Contador ---------- */
.nz-cont { display: flex; justify-content: space-between; gap: 1rem; margin: .2rem 0 1rem; padding-top: .5rem;
           border-top: 1px solid var(--linea); }
.nz-cont b { font-weight: 500; color: var(--texto); }
.nz-cont-ok b { color: var(--pos); }
.nz-cont-mal b { color: var(--neg); }

/* ---------- Resultado ---------- */
.nz-resultado > * { opacity: 0; transform: translateY(8px); animation: nz-in .5s ease forwards; }
.nz-resultado > *:nth-child(2) { animation-delay: .08s; }
.nz-resultado > *:nth-child(3) { animation-delay: .16s; }
.nz-resultado > *:nth-child(4) { animation-delay: .24s; }
.nz-resultado > *:nth-child(5) { animation-delay: .32s; }
@keyframes nz-in { to { opacity: 1; transform: none; } }

.nz-veredicto { border-bottom: 1px solid var(--linea); padding-bottom: 1.2rem; margin-bottom: 1.4rem; }
.nz-tono { font-family: var(--display); font-weight: 500; font-size: clamp(3rem, 7vw, 5rem);
           line-height: 1; letter-spacing: -.03em; color: var(--c); margin: .3rem 0 .6rem; }
.nz-conf { font-family: var(--mono); font-size: 13px; color: var(--texto); }
.nz-nota { margin: .8rem 0 0; padding-left: .9rem; border-left: 3px solid var(--c); color: var(--texto-2); line-height: 1.5; }

.nz-espectro { margin-bottom: 2rem; }
.nz-esp-pista { position: relative; height: 14px; border-radius: 7px; background: linear-gradient(90deg, var(--neg), var(--neu) 50%, var(--pos)); }
.nz-esp-banda { position: absolute; top: -7px; bottom: -7px; left: var(--bl); width: var(--bw); border: 1px solid var(--texto);
                border-radius: 11px; background: rgba(230,235,240,.14); animation: nz-esp-banda .9s cubic-bezier(.2,.7,.2,1) both; }
.nz-esp-marca { position: absolute; top: -11px; bottom: -11px; left: var(--x); width: 4px; margin-left: -2px; border-radius: 2px;
                background: var(--texto); box-shadow: 0 0 0 3px var(--fondo); animation: nz-esp-marca .9s cubic-bezier(.2,.7,.2,1) both; }
@keyframes nz-esp-banda { from { transform: scaleX(.15); opacity: 0; } }
@keyframes nz-esp-marca { from { opacity: 0; transform: translateY(6px); } }
.nz-esp-eje { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: .5rem; margin-top: 1.3rem; font-family: var(--mono);
              font-size: 12px; letter-spacing: .09em; text-transform: uppercase; color: var(--texto-2); }
.nz-esp-eje span:nth-child(2) { text-align: center; }
.nz-esp-eje span:nth-child(3) { text-align: right; }
.nz-esp-eje b { display: block; font-family: var(--display); font-weight: 500; font-size: 1.5rem; letter-spacing: -.01em; color: var(--c); margin-top: .15rem; }
.nz-esp-eje .nz-top { color: var(--texto); }

.nz-sec { margin: 1.8rem 0 .6rem; }
.nz-texto { background: var(--superficie); border: 1px solid var(--linea); padding: 1.1rem 1.3rem; max-height: 460px;
            overflow-y: auto; line-height: 1.75; color: var(--texto); }
.nz-texto mark { color: inherit; padding: 0 .12em; border-radius: 2px;
  background: color-mix(in srgb, var(--c) calc(var(--a) * 55%), transparent);
  box-shadow: inset 0 -2px 0 color-mix(in srgb, var(--c) calc(var(--a) * 100%), transparent); }
.nz-leyenda { color: var(--texto-2); font-size: 15px; margin: .9rem 0 0; }
.nz-terminos { list-style: none; display: flex; flex-wrap: wrap; gap: .4rem; padding: 0; margin: .9rem 0 0; }
.nz-terminos li { text-transform: none; letter-spacing: 0; font-size: 13px; color: var(--texto);
                  border: 1px solid var(--linea); padding: .15rem .5rem; border-radius: 2px; background: var(--superficie); }

.nz-comp { display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; border-top: 1px solid var(--linea); padding-top: 1rem; }
@media (max-width: 640px) { .nz-comp { grid-template-columns: 1fr; } .nz-stat { text-align: left; } }
.nz-comp-v { font-family: var(--display); font-weight: 500; font-size: 2rem; line-height: 1.1; margin: .25rem 0; color: var(--c); }
.nz-comp small { display: block; color: var(--texto-2); font-size: 15px; line-height: 1.45; }
.nz-real { margin-top: 1.3rem; padding: .7rem .9rem; border: 1px dashed var(--texto-2); text-transform: none; letter-spacing: 0; font-size: 13px; color: var(--texto); }

.nz-vacio { border: 1px dashed var(--linea); padding: 3rem 1.5rem; text-align: center; color: var(--texto-2); line-height: 1.6; }
.nz-vacio b { display: block; font-family: var(--display); font-weight: 500; font-size: 1.8rem; color: var(--texto); margin-bottom: .4rem; }

.nz-pie { margin-top: 3rem; padding-top: 1.2rem; border-top: 2px solid var(--texto); display: grid;
          grid-template-columns: 1fr 1fr; gap: 1.5rem 3rem; color: var(--texto-2); font-size: 15px; line-height: 1.55; }
@media (max-width: 760px) { .nz-pie { grid-template-columns: 1fr; } }
.nz-pie p { margin: .3rem 0 0; }
.nz-pie a { color: var(--texto); text-decoration-thickness: 1px; text-underline-offset: 3px; }
.nz-pie a:hover { color: var(--acento); }

@media (prefers-reduced-motion: reduce) {
  .nz-resultado > *, .nz-esp-banda, .nz-esp-marca { animation: none !important; opacity: 1; transform: none; }
}
"""


def _esc(texto):
    """Escapa HTML y los caracteres que el Markdown de Streamlit interpretaría ($ y `)."""
    return html.escape(str(texto), quote=True).replace("$", "&#36;").replace("`", "&#96;")


def _pct(x):
    return f"{round(x * 100)} %"


def css_html():
    return f"<style>{CSS}</style>"


def cabecera(n_train, metricas=None):
    stat = ""
    if metricas:
        f1 = metricas["modelos"]["TF-IDF + LogReg"]["f1_macro"]
        stat = (f'<div class="nz-stat"><b>{f1:.2f}</b>'
                f'<span>F1 macro en {metricas["n_test"]} noticias de test</span></div>')
    return ('<header class="nz-mast"><div class="nz-mast-txt">'
            '<div class="nz-kicker">Análisis de sentimiento · Noticias latinoamericanas</div>'
            '<h1>¿Qué <em>tono</em> tiene esta noticia?</h1>'
            f'<p class="nz-lede">Pega una noticia en español. Un modelo entrenado con {n_train} noticias '
            'etiquetadas estima si su tono es positivo, neutro o negativo, y te enseña en qué palabras se apoyó.</p>'
            f'</div>{stat}</header>')


def contador(n_palabras, estado):
    if estado == "ok":
        clase, msg = "nz-cont-ok", f"rango válido {MIN_PALABRAS}–{MAX_PALABRAS}"
    elif estado == "vacio":
        clase, msg = "nz-cont-mal", f"mínimo {MIN_PALABRAS} palabras"
    elif estado == "corto":
        clase, msg = "nz-cont-mal", f"faltan {MIN_PALABRAS - n_palabras} para el mínimo ({MIN_PALABRAS})"
    else:
        clase, msg = "nz-cont-mal", f"sobran {n_palabras - MAX_PALABRAS} (máximo {MAX_PALABRAS})"
    return f'<div class="nz-cont {clase}"><span><b>{n_palabras}</b> palabras</span><span>{msg}</span></div>'


def vacio():
    return ('<div class="nz-vacio"><b>Aquí aparecerá el análisis</b>'
            'Pega una noticia de 250 a 1000 palabras y pulsa «Analizar», '
            'o carga un ejemplo del conjunto de test.</div>')


def veredicto(resultado):
    etq = resultado["etiqueta"]
    p = resultado["probabilidades"][etq]
    nivel = resultado["confianza"]
    acierto = ACIERTO_POR_NIVEL[nivel]
    if nivel == "baja":
        nota = (f"El modelo duda: ninguna clase supera el {round(UMBRAL_CONFIANZA_MEDIA * 100)} %. "
                f"Con probabilidades así acertó solo el {round(acierto * 100)} % de las veces "
                "en validación cruzada. Trata este resultado como una pista, no como una conclusión.")
    else:
        nota = (f"Con probabilidades de este nivel, el modelo acertó el {round(acierto * 100)} % "
                "de las veces en validación cruzada.")
    return (f'<section class="nz-veredicto" style="--c:{COLORES[etq]}">'
            '<div class="nz-etq">Tono estimado</div>'
            f'<div class="nz-tono">{_esc(etq)}</div>'
            f'<div class="nz-conf">Probabilidad {_pct(p)} · confianza {nivel}</div>'
            f'<p class="nz-nota">{_esc(nota)}</p></section>')


def espectro(resultado):
    """Escala de Negativo a Positivo con un marcador y una franja que crece cuando el modelo duda."""
    p = resultado["probabilidades"]
    posicion = (p["Positivo"] - p["Negativo"] + 1) / 2 * 100
    ancho = 6 + 70 * (1 - max(p.values()))
    izquierda = min(max(posicion - ancho / 2, 0), 100 - ancho)
    columnas = []
    for clase in ("Negativo", "Neutro", "Positivo"):
        top = ' class="nz-top"' if clase == resultado["etiqueta"] else ""
        columnas.append(f'<span{top} style="--c:{COLORES[clase]}">{clase}<b>{_pct(p[clase])}</b></span>')
    return (f'<div class="nz-espectro" style="--x:{posicion:.1f}%;--bl:{izquierda:.1f}%;--bw:{ancho:.1f}%">'
            '<div class="nz-etq nz-sec">Posici\u00f3n en la escala de tono</div>'
            '<div class="nz-esp-pista"><i class="nz-esp-banda"></i><i class="nz-esp-marca"></i></div>'
            f'<div class="nz-esp-eje">{"".join(columnas)}</div>'
            '<p class="nz-leyenda">El marcador sit\u00faa la noticia entre negativo y positivo. '
            'La franja se ensancha cuando el modelo duda.</p></div>')


def texto_resaltado(resultado):
    etq = resultado["etiqueta"]
    partes = []
    for fragmento, intensidad in resultado["segmentos"]:
        seguro = _esc(fragmento).replace("\r\n", "\n").replace("\n", "<br>")
        if intensidad is None:
            partes.append(seguro)
        else:
            partes.append(f'<mark style="--a:{intensidad:.2f}">{seguro}</mark>')
    terminos = "".join(f"<li>{_esc(t)}</li>" for t, _ in resultado["terminos"])
    return ('<div class="nz-etq nz-sec">Por qué: palabras que empujaron hacia esta clase</div>'
            f'<div class="nz-texto" style="--c:{COLORES[etq]}">{"".join(partes)}</div>'
            f'<p class="nz-leyenda">Cuanto más intenso el subrayado, más pesó la palabra hacia «{_esc(etq)}». '
            'El modelo no descarta palabras vacías («no», «es»), así que también pueden pesar. '
            'Abajo, los términos (palabras y pares de palabras) con más peso.</p>'
            f'<ul class="nz-terminos">{terminos}</ul>')


def comparacion(resultado, metricas=None):
    lex = resultado["lexico"]
    f1_modelo = f1_lexico = ""
    if metricas:
        f1_modelo = f" · F1 {metricas['modelos']['TF-IDF + LogReg']['f1_macro']:.3f}"
        f1_lexico = f" · F1 {metricas['modelos']['Léxico (umbral 0.5)']['f1_macro']:.3f}"
    if lex["palabras_encontradas"]:
        detalle = "Palabras del diccionario halladas: " + ", ".join(_esc(p) for p in lex["palabras_encontradas"][:8])
    else:
        detalle = "No encontró ninguna palabra de su diccionario (le pasa a cerca de 1 de cada 7 noticias)."
    return ('<div class="nz-etq nz-sec">Comparación con el baseline</div><div class="nz-comp">'
            f'<div style="--c:{COLORES[resultado["etiqueta"]]}"><div class="nz-etq">Modelo supervisado</div>'
            f'<div class="nz-comp-v">{_esc(resultado["etiqueta"])}</div>'
            f'<small>TF-IDF + regresión logística{f1_modelo}</small></div>'
            f'<div style="--c:{COLORES[lex["etiqueta"]]}"><div class="nz-etq">Léxico</div>'
            f'<div class="nz-comp-v">{_esc(lex["etiqueta"])}</div>'
            f'<small>Diccionario de ~70 palabras{f1_lexico}. {detalle}</small></div></div>')


def etiqueta_real(real, predicha):
    coincide = "el modelo coincide" if real == predicha else "el modelo no coincide"
    return f'<div class="nz-real">Etiqueta asignada por el docente: <b>{_esc(real)}</b> — {coincide}.</div>'


def pie(rango_entrenamiento, n_train):
    minimo, maximo = rango_entrenamiento
    return ('<div class="nz-pie"><div><div class="nz-pie-et">Limitaciones</div>'
            f'<p>Entrenado con {n_train} noticias de 8 países, etiquetadas por un solo docente sin criterios documentados. '
            f'Solo conoce artículos de {minimo} a {maximo} palabras. Es una demostración de análisis, '
            'no una herramienta para decisiones reales.</p></div>'
            '<div><div class="nz-pie-et">Código y método</div>'
            f'<p>Metodología, resultados y tests en <a href="{REPO_URL}" target="_blank" rel="noopener">'
            'el repositorio de GitHub</a>. Los ejemplos son noticias del conjunto de test, '
            'que el modelo no vio al entrenar.</p></div></div>')


def resultado_completo(resultado, metricas=None, real=None):
    """Todo el panel de resultados en un único bloque HTML (permite animarlo en conjunto)."""
    partes = [veredicto(resultado), espectro(resultado), texto_resaltado(resultado),
              comparacion(resultado, metricas)]
    if real:
        partes.append(etiqueta_real(real, resultado["etiqueta"]))
    return f'<div class="nz-resultado">{"".join(partes)}</div>'