#!/usr/bin/env python3
"""
Paquete GUI para BBVA Control SOX

AUTOR: Nayely María Poma Quispe
Código: P044293
"""

# Estilos y constantes
from gui.styles import (
    BBVA_BLUE, BBVA_LIGHT_BLUE, BBVA_GREEN, BBVA_PURPLE,
    BBVA_WHITE, BBVA_LIGHT_GRAY, BBVA_LIGHTER_GRAY, BBVA_GRAY,
    FONT_TITLE, FONT_HEADER, FONT_NORMAL, FONT_SMALL, FONT_FOOTER,
    WINDOW_WIDTH, WINDOW_HEIGHT, HEADER_HEIGHT,
    BBVAStyles
)

# Funciones utilitarias
from gui.utils import get_application_root, get_relative_path

__all__ = [
    # Estilos
    'BBVA_BLUE', 'BBVA_LIGHT_BLUE', 'BBVA_GREEN', 'BBVA_PURPLE',
    'BBVA_WHITE', 'BBVA_LIGHT_GRAY', 'BBVA_LIGHTER_GRAY', 'BBVA_GRAY',
    'FONT_TITLE', 'FONT_HEADER', 'FONT_NORMAL', 'FONT_SMALL', 'FONT_FOOTER',
    'WINDOW_WIDTH', 'WINDOW_HEIGHT', 'HEADER_HEIGHT',
    'BBVAStyles',
    # Utils
    'get_application_root', 'get_relative_path',
]


def run_gui():
    """Función principal para ejecutar la GUI"""
    import tkinter as tk
    from gui.main_window import BBVAAutomationGUI
    
    root = tk.Tk()
    app = BBVAAutomationGUI(root)
    root.mainloop()
