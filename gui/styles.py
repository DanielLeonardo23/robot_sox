#!/usr/bin/env python3
"""
Estilos y paleta de colores BBVA

AUTOR: Nayely María Poma Quispe
Código: P044293
"""

# Paleta de colores BBVA profesional
BBVA_BLUE = "#014581"           # Azul principal BBVA (código oficial)
BBVA_LIGHT_BLUE = "#0d4b9c"     # Azul claro para hover
BBVA_GREEN = "#00a651"          # Verde para éxito/selección
BBVA_PURPLE = "#8b5cf6"         # Púrpura para botones especiales
BBVA_WHITE = "#ffffff"          # Blanco puro
BBVA_LIGHT_GRAY = "#f1f5f9"     # Gris claro para fondos
BBVA_LIGHTER_GRAY = "#f8fafc"   # Gris muy claro para fondo principal
BBVA_GRAY = "#64748b"           # Gris para texto secundario

# Fuentes
FONT_TITLE = ("Tahoma", 20, "bold")
FONT_HEADER = ("Tahoma", 16, "bold")
FONT_SUBHEADER = ("Tahoma", 12, "bold")
FONT_NORMAL = ("Tahoma", 10)
FONT_SMALL = ("Tahoma", 9)
FONT_FOOTER = ("Tahoma", 6)
FONT_LOGO = ("Tahoma", 28, "bold")

# Dimensiones
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 650
HEADER_HEIGHT = 80


class BBVAStyles:
    """Clase para manejar estilos BBVA como instancia"""
    
    def __init__(self):
        self.bbva_blue = BBVA_BLUE
        self.bbva_light_blue = BBVA_LIGHT_BLUE
        self.bbva_green = BBVA_GREEN
        self.bbva_purple = BBVA_PURPLE
        self.bbva_white = BBVA_WHITE
        self.bbva_light_gray = BBVA_LIGHT_GRAY
        self.bbva_lighter_gray = BBVA_LIGHTER_GRAY
        self.bbva_gray = BBVA_GRAY
