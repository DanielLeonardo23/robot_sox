#!/usr/bin/env python3
"""
Funciones utilitarias para la GUI

AUTOR: Nayely María Poma Quispe
Código: P044293
"""

import os
import sys


def get_application_root():
    """
    Obtener la ruta raíz de la aplicación (compatible con .exe y .py)
    
    AUTOR: Nayely María Poma Quispe - Código: P044293
    """
    if getattr(sys, 'frozen', False):
        # Si es un ejecutable (.exe)
        exe_dir = os.path.dirname(sys.executable)
        # Nueva estructura: ejecutable está directamente en "1. Robot_Control_Sox"
        # Estructura antigua: ejecutable está en "1. Robot" dentro de "Robot_Control_Sox"
        if os.path.basename(exe_dir) == "1. Robot":
            # Estructura antigua: subir un nivel
            return os.path.dirname(exe_dir)
        # Nueva estructura: el directorio del ejecutable es la raíz
        return exe_dir
    else:
        # Si es un script Python - subir un nivel desde gui/
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get_relative_path(relative_path):
    """
    Obtener ruta absoluta basada en la ubicación del ejecutable
    
    AUTOR: Nayely María Poma Quispe - Código: P044293
    """
    root = get_application_root()
    return os.path.join(root, relative_path)
