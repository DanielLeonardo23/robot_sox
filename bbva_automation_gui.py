#!/usr/bin/env python3
"""
Interfaz gráfica para el sistema de automatización BBVA

AUTOR: Nayely María Poma Quispe
Código: P044293

Este archivo es el punto de entrada principal.
Los módulos están organizados en la carpeta gui/
"""

from gui import run_gui
from gui.utils import get_application_root, get_relative_path

# Re-exportar clases principales para compatibilidad
from gui.main_window import BBVAAutomationGUI
from gui.config_editor import ConfigurationEditor, AdvancedConfigDialog


if __name__ == "__main__":
    run_gui()
