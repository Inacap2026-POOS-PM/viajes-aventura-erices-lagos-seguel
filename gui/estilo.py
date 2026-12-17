"""Colores, letras y formatos de la interfaz gráfica.

Hay dos temas: "noche" (oscuro) y "mapa" (claro). Las pantallas leen los colores de
este módulo cuando se construyen; por eso, al cambiar de tema, se vuelven a construir.
"""
import unicodedata
from datetime import date

TEMAS = {
    "noche": {  # atardecer en la Patagonia
        "FONDO": "#0E1A24",
        "PANEL": "#142532",
        "PANEL_2": "#1C3142",
        "BORDE": "#29445A",
        "TEXTO": "#EAF2F7",
        "TEXTO_SUAVE": "#8CA3B5",
        "ACENTO": "#FF8A3D",
        "ACENTO_HOVER": "#FFA266",
        "TEXTO_SOBRE_ACENTO": "#1A1206",
        "EXITO": "#3DDC97",
        "ERROR": "#FF5D73",
        "AVISO": "#FFC857",
        "INFO": "#5AB0FF",
        "MONTANA_1": "#1F3A4F",
        "MONTANA_2": "#183041",
    },
    "mapa": {  # papel de mapa antiguo
        "FONDO": "#F4EFE6",
        "PANEL": "#FFFFFF",
        "PANEL_2": "#F7F2E9",
        "BORDE": "#E0D5C1",
        "TEXTO": "#1E2A33",
        "TEXTO_SUAVE": "#6B7A86",
        "ACENTO": "#E4572E",
        "ACENTO_HOVER": "#F0704B",
        "TEXTO_SOBRE_ACENTO": "#FFFFFF",
        "EXITO": "#138A5E",
        "ERROR": "#C8243A",
        "AVISO": "#B07800",
        "INFO": "#1F6FB2",
        "MONTANA_1": "#D9CDB6",
        "MONTANA_2": "#E8DFCF",
    },
}

tema_actual = "noche"


def usar_tema(nombre):
    """Cambia los colores de este módulo (FONDO, PANEL, ACENTO...)."""
    global tema_actual
    tema_actual = nombre
    globals().update(TEMAS[nombre])


usar_tema("noche")

# Zoom de Windows (100 % = 1.0, 150 % = 1.5). Las letras crecen solas con el zoom,
# pero los tamaños en píxeles (anchos de paneles, dibujos) hay que multiplicarlos.
ESCALA = 1.0


def px(pixeles):
    return int(round(pixeles * ESCALA))


LETRA = "Segoe UI"
LETRA_TICKET = "Consolas"


def letra(tamano=10, grosor="normal"):
    return (LETRA, tamano, grosor)


MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


def pesos(monto):
    """1234567 -> "$1.234.567" (como se escribe en Chile)."""
    return "$" + f"{monto:,}".replace(",", ".")


def fecha_corta(texto):
    """"2027-03-12" -> "12/03/2027". Si trae hora ("2026-12-17 10:30"), la conserva."""
    fecha, _, hora = texto.partition(" ")
    anio, mes, dia = fecha.split("-")
    return f"{dia}/{mes}/{anio}" + (f" {hora}" if hora else "")


def fecha_larga(dia):
    return f"{DIAS[dia.weekday()]} {dia.day} de {MESES[dia.month - 1]} de {dia.year}"


def dias_de_viaje(inicio, termino):
    return (date.fromisoformat(termino) - date.fromisoformat(inicio)).days + 1


def sin_tildes(texto):
    """Para buscar sin importar tildes ni mayúsculas: "Chiloé" -> "chiloe"."""
    descompuesto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in descompuesto if unicodedata.category(c) != "Mn")


def cortar(texto, largo):
    return texto if len(texto) <= largo else texto[: largo - 1] + "…"
