import pytest

import vistas
from prediccion import MAX_PALABRAS, MIN_PALABRAS, nivel_confianza


def resultado(etiqueta="Positivo", confianza="media", segmentos=None):
    return {
        "etiqueta": etiqueta,
        "confianza": confianza,
        "probabilidades": {"Negativo": 0.2, "Neutro": 0.26, "Positivo": 0.54},
        "terminos": [("obras", 0.03), ("no solo", 0.01)],
        "segmentos": segmentos or [("hola ", None), ("obras", 1.0), (" fin", None)],
        "n_palabras": 300,
        "lexico": {"etiqueta": "Neutro", "balance": 0.0, "palabras_encontradas": []},
    }


@pytest.mark.parametrize("p, esperado", [
    (0.33, "baja"), (0.449, "baja"), (0.45, "media"), (0.549, "media"), (0.55, "alta"), (0.9, "alta"),
])
def test_nivel_confianza(p, esperado):
    assert nivel_confianza(p) == esperado


def test_el_html_del_usuario_se_escapa():
    r = resultado(segmentos=[("<script>alert(1)</script>", None), (" $5 `x`", None)])
    html = vistas.texto_resaltado(r)
    assert "<script>" not in html
    assert "&lt;script&gt;" in html
    assert "$" not in html and "`" not in html  # el Markdown de Streamlit los interpretaría


def test_los_saltos_de_linea_del_texto_no_rompen_el_bloque_html():
    r = resultado(segmentos=[("párrafo uno\n\npárrafo dos", None)])
    html = vistas.resultado_completo(r)
    assert "\n" not in html  # una línea en blanco cortaría el bloque HTML en Markdown
    assert "párrafo uno<br><br>párrafo dos" in html


@pytest.mark.parametrize("fragmento", [
    vistas.cabecera(792),
    vistas.contador(300, "ok"),
    vistas.vacio(),
    vistas.pie((295, 844), 792),
])
def test_los_fragmentos_son_de_una_linea_sin_sangria(fragmento):
    assert "\n" not in fragmento and not fragmento.startswith(" ")


def test_aviso_de_baja_confianza():
    assert "El modelo duda" in vistas.veredicto(resultado(confianza="baja"))
    assert "El modelo duda" not in vistas.veredicto(resultado(confianza="alta"))


def test_etiqueta_real_indica_si_coincide():
    assert "el modelo coincide" in vistas.etiqueta_real("Positivo", "Positivo")
    assert "no coincide" in vistas.etiqueta_real("Neutro", "Positivo")


@pytest.mark.parametrize("n, estado, texto", [
    (0, "vacio", str(MIN_PALABRAS)),
    (100, "corto", "faltan 150"),
    (MAX_PALABRAS + 7, "largo", "sobran 7"),
    (400, "ok", "rango válido"),
])
def test_contador_mensajes(n, estado, texto):
    assert texto in vistas.contador(n, estado)


def test_el_footer_propio_no_usa_la_etiqueta_footer():
    # El CSS oculta <footer> para quitar el de Streamlit; usar esa etiqueta ocultaría nuestro pie.
    assert "<footer" not in vistas.pie((295, 844), 792)

def test_el_espectro_ubica_el_marcador_y_es_una_linea():
    html = vistas.espectro(resultado(etiqueta="Positivo"))
    assert "\n" not in html
    assert "--x:67.0%" in html  # (0.54 - 0.20 + 1) / 2