#!/usr/bin/env python3

"""
Ventana principal de la GUI BBVA Control SOX

AUTOR: Nayely Maria Poma Quispe
Codigo: P044293
"""

import tkinter as tk
import shutil
from tkinter import ttk, messagebox, filedialog
import json
import logging
import threading
import time
from datetime import datetime
import os
import sys
import ctypes

from gui.styles import *
from gui.utils import get_application_root, get_relative_path
from web_screenshot_robot import WebScreenshotRobot


class BBVAAutomationGUI:


    """


    Interfaz gráfica principal del sistema de automatización BBVA Control SOX


    


    AUTOR: Nayely María Poma Quispe


    Código: P044293


    """


    


    # Información del autor (no eliminar)


    __AUTHOR__ = "Nayely María Poma Quispe"


    __AUTHOR_CODE__ = "P044293"


    


    def __init__(self, root):


        self.root = root


        


        # AUTOR: Nayely María Poma Quispe - Código: P044293


        


        # Configurar DPI scaling para nitidez


        try:


            ctypes.windll.shcore.SetProcessDpiAwareness(1)  # Per-monitor DPI awareness


        except:


            pass


        


        self.root.title("BBVA - Control SOX - Automatización de Captura de Pantalla")


        self.root.geometry("1200x650")  # Ventana más ancha para botones horizontales


        self.root.resizable(True, True)  # Permitir redimensionar


        


        # AUTOR: Nayely María Poma Quispe - Código: P044293


        # Variables


        self.selected_template = tk.StringVar(value="checklist_ipe_ird")


        self.selected_year = tk.IntVar(value=2025)


        self.selected_month = tk.StringVar()


        self.robot = None


        self.is_running = False


        self.visible_mode_var = tk.BooleanVar(value=False)  # Por defecto headless (no visible)


        


        # Paleta de colores BBVA profesional


        self.bbva_blue = "#014581"          # Azul principal BBVA (código oficial)


        self.bbva_light_blue = "#0d4b9c"    # Azul claro para hover


        self.bbva_green = "#00a651"         # Verde para éxito/selección


        self.bbva_purple = "#8b5cf6"        # Púrpura para botones especiales


        self.bbva_white = "#ffffff"         # Blanco puro


        self.bbva_light_gray = "#f1f5f9"    # Gris claro para fondos


        self.bbva_lighter_gray = "#f8fafc"  # Gris muy claro para fondo principal


        self.bbva_gray = "#64748b"          # Gris para texto secundario


        


        # Configurar logging


        # Configurar logging con archivo
        log_filename = "robot_execution.log"
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_filename, mode='w', encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )


        self.logger = logging.getLogger(__name__)


        


        # Cargar configuración


        self.load_config()


        


        # Crear interfaz


        self.create_widgets()


        


    def load_config(self):


        """Cargar configuración de plantillas"""


        # Configuración por defecto vacía


        default_config = {


            'templates': {},


            'url_mappings': {},


            'apps_script_config': {


                'web_app_url': ''


            },


            'email_config': {


                'smtp_server': '',


                'smtp_port': 587,


                'smtp_user': '',


                'smtp_password': '',


                'recipients': []


            },


            'chat_webhook_config': {


                'webhook_url': '',


                'enabled': False


            }


        }


        


        try:


            # Usar ruta relativa para el archivo de configuración


            config_path = get_relative_path("3. Configuracion/template_config.json")


            


            # Verificar si el archivo existe


            if not os.path.exists(config_path):


                self.logger.warning(f"Archivo de configuración no encontrado: {config_path}. Usando configuración por defecto.")


                self.config = default_config


                return


            


            # Leer el archivo


            with open(config_path, 'r', encoding='utf-8') as f:


                content = f.read().strip()


                


                # Si el archivo está vacío, usar configuración por defecto


                if not content:


                    self.logger.warning("Archivo de configuración está vacío. Usando configuración por defecto.")


                    self.config = default_config


                    return


                


                # Intentar parsear JSON


                try:


                    self.config = json.loads(content)


                    # Validar que sea un diccionario


                    if not isinstance(self.config, dict):


                        self.logger.warning("Configuración no es un objeto válido. Usando configuración por defecto.")


                        self.config = default_config


                        return


                    


                    # Asegurar que tenga las claves principales


                    for key in default_config.keys():


                        if key not in self.config:


                            self.config[key] = default_config[key]


                    


                    self.logger.info(f"Configuración de plantillas cargada: {config_path}")


                except json.JSONDecodeError as json_err:


                    self.logger.warning(f"Error al parsear JSON: {json_err}. Usando configuración por defecto.")


                    self.config = default_config


                    return


                    


        except Exception as e:


            self.logger.warning(f"Error al cargar configuración: {e}. Usando configuración por defecto.")


            self.config = default_config


    


    def create_widgets(self):


        """Crear todos los widgets de la interfaz"""


        # Frame principal con fondo moderno


        main_frame = tk.Frame(self.root, bg=self.bbva_lighter_gray)


        main_frame.pack(fill=tk.BOTH, expand=True)


        


        # Header corporativo


        self.create_header(main_frame)


        


        # Frame para título (sin botón de correos)


        title_frame = tk.Frame(main_frame, bg=self.bbva_white)


        title_frame.pack(fill=tk.X, padx=20, pady=(20, 10))


        


        # Título principal con tipografía mejorada


        title_label = tk.Label(


            title_frame, 


            text="Automatización de Captura de Pantalla",


            font=("Tahoma", 20, "bold"),


            fg=self.bbva_blue,


            bg=self.bbva_white


        )


        title_label.pack(side=tk.LEFT, pady=15)


        


        # Frame para las dos secciones principales


        content_frame = tk.Frame(main_frame, bg=self.bbva_white)


        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)


        


        # Configurar grid responsivo con espacio mínimo entre columnas


        content_frame.columnconfigure(0, weight=4)  # Más espacio para plantillas


        content_frame.columnconfigure(1, weight=3)  # Menos espacio para controles


        


        # Sección izquierda: Selección de Plantillas


        self.create_template_section(content_frame)


        


        # Sección derecha: Controles de Ejecución


        self.create_controls_section(content_frame)


        


        # Estado con estilo mejorado


        self.status_label = tk.Label(


            main_frame,


            text="Estado: Listo",


            font=("Tahoma", 10),


            fg=self.bbva_gray,


            bg=self.bbva_lighter_gray


        )


        self.status_label.pack(pady=(10, 5))


        


        # Footer discreto con información del autor (muy discreto)


        author_footer = tk.Label(


            main_frame,


            text="Cod: P044293",


            font=("Tahoma", 6),


            fg="#e0e0e0",


            bg=self.bbva_lighter_gray


        )


        author_footer.pack(pady=(0, 10))


    


    def create_header(self, parent):


        """Crear header corporativo BBVA completo"""


        header_frame = tk.Frame(parent, bg=self.bbva_blue, height=80)


        header_frame.pack(fill=tk.X)


        header_frame.pack_propagate(False)


        


        # Frame izquierdo para BBVA


        left_frame = tk.Frame(header_frame, bg=self.bbva_blue)


        left_frame.pack(side=tk.LEFT, padx=20, pady=15)


        


        # Logo BBVA


        logo_label = tk.Label(


            left_frame,


            text="BBVA",


            font=("Tahoma", 28, "bold"),


            fg=self.bbva_white,


            bg=self.bbva_blue


        )


        logo_label.pack(anchor=tk.W)


        


        # Frame central para títulos


        center_frame = tk.Frame(header_frame, bg=self.bbva_blue)


        center_frame.pack(side=tk.LEFT, padx=(30, 0), pady=15, fill=tk.BOTH, expand=True)


        


        # Título principal


        main_title = tk.Label(


            center_frame,


            text="Control SOX",


            font=("Tahoma", 16, "bold"),


            fg=self.bbva_white,


            bg=self.bbva_blue


        )


        main_title.pack(anchor=tk.W)


        


        # Subtítulo


        subtitle_label = tk.Label(


            center_frame,


            text="Sistema de Monitoreo y Reporte Automatizado",


            font=("Tahoma", 12),


            fg=self.bbva_white,


            bg=self.bbva_blue


        )


        subtitle_label.pack(anchor=tk.W, pady=(5, 0))


        


        # Frame derecho para estado del sistema


        right_frame = tk.Frame(header_frame, bg=self.bbva_blue)


        right_frame.pack(side=tk.RIGHT, padx=20, pady=15)


        


        # Indicador de sistema activo


        status_frame = tk.Frame(right_frame, bg=self.bbva_blue)


        status_frame.pack()


        


        # Cuadrado verde de estado


        status_indicator = tk.Frame(status_frame, width=12, height=12, bg=self.bbva_green)


        status_indicator.pack(side=tk.LEFT, padx=(0, 8))


        


        # Texto "Sistema Activo"


        status_text = tk.Label(


            status_frame,


            text="Sistema Activo",


            font=("Tahoma", 11, "bold"),


            fg=self.bbva_white,


            bg=self.bbva_blue


        )


        status_text.pack(side=tk.LEFT)


    


    def create_template_section(self, parent):


        """Crear sección de selección de plantillas"""


        # Frame izquierdo con estilo moderno


        left_frame = tk.Frame(parent, bg=self.bbva_white)


        left_frame.grid(row=0, column=0, padx=(0, 2), pady=10, sticky="nsew")


        


        # Título de la sección con ícono


        template_title = tk.Label(


            left_frame,


            text="📋 Selección de Plantilla",


            font=("Tahoma", 18, "bold"),


            fg=self.bbva_blue,


            bg=self.bbva_white


        )


        template_title.pack(pady=(20, 10), anchor=tk.W, padx=20)


        


        # Línea horizontal debajo del título


        separator = tk.Frame(left_frame, height=2, bg=self.bbva_blue)


        separator.pack(fill=tk.X, padx=20, pady=(0, 20))


        


        # Frame para botones de plantillas


        templates_frame = tk.Frame(left_frame, bg=self.bbva_white)


        templates_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))


        


        # Crear botones de plantillas grandes con descripciones


        self.template_buttons = {}


        template_configs = [


            ("checklist_ipe_ird", "IRD", "Plantilla para Checklist de IPE IRD mensual"),


            ("checklist_ipe_irc", "IRC", "Plantilla para Checklist de IPE IRC mensual"),


            ("checklist_ipe_pac", "PAC", "Plantilla para Checklist de IPE PAC mensual"),


            ("checklist_ipe_ciniif23", "C. Fiscales", "Plantilla para Checklist de IPE C. Fiscales mensual")


        ]


        


        for i, (template_key, template_name, description) in enumerate(template_configs):


            # Frame principal para cada plantilla


            template_frame = tk.Frame(templates_frame, bg=self.bbva_white, relief=tk.FLAT, bd=0)


            template_frame.grid(row=i//2, column=i%2, padx=5, pady=5, sticky="nsew")


            


            # Configurar grid para que los botones se expandan


            template_frame.columnconfigure(0, weight=1)


            template_frame.rowconfigure(0, weight=1)


            


            # Botón principal


            btn = tk.Button(


                template_frame,


                text=template_name,


                font=("Tahoma", 12, "bold"),


                width=15,


                height=2,


                bg=self.bbva_blue,


                fg=self.bbva_white,


                relief=tk.FLAT,


                bd=0,


                cursor="hand2",


                command=lambda key=template_key: self.select_template(key)


            )


            btn.grid(row=0, column=0, sticky="nsew", padx=3, pady=3)


            


            # Descripción debajo del botón


            desc_label = tk.Label(


                template_frame,


                text=description,


                font=("Tahoma", 8),


                fg=self.bbva_gray,


                bg=self.bbva_white,


                wraplength=150,


                justify=tk.CENTER


            )


            desc_label.grid(row=1, column=0, sticky="ew", padx=3, pady=(0, 3))


            


            # Efectos hover


            def on_enter(e, button=btn, frame=template_frame):


                if button.cget('bg') != self.bbva_green:  # No cambiar si está seleccionado


                    button.configure(bg=self.bbva_light_blue)


            


            def on_leave(e, button=btn, frame=template_frame):


                if button.cget('bg') != self.bbva_green:  # No cambiar si está seleccionado


                    button.configure(bg=self.bbva_blue)


            


            btn.bind("<Enter>", on_enter)


            btn.bind("<Leave>", on_leave)


            


            self.template_buttons[template_key] = btn


        


        # Seleccionar plantilla por defecto


        self.select_template("checklist_ipe_ird")


    


    def open_log_viewer(self):
        """Abre una ventana para ver los logs en tiempo real"""
        log_window = tk.Toplevel(self.root)
        log_window.title("📜 Ejecución en Tiempo Real - Robot SOX")
        log_window.geometry("900x600")
        
        # Frame de controles del log
        controls_frame = tk.Frame(log_window, bg=self.bbva_light_gray, padx=10, pady=5)
        controls_frame.pack(fill=tk.X)
        
        tk.Label(controls_frame, text="Monitor de Ejecución", font=("Arial", 12, "bold"), bg=self.bbva_light_gray).pack(side=tk.LEFT)
        
        status_label = tk.Label(controls_frame, text="✅ Actualizando...", fg="green", bg=self.bbva_light_gray)
        status_label.pack(side=tk.RIGHT)
        
        # Área de texto con scroll
        text_frame = tk.Frame(log_window)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        log_text = tk.Text(text_frame, height=20, width=80, font=("Consolas", 10), bg="#1e1e1e", fg="#ffffff")
        scrollbar = tk.Scrollbar(text_frame, command=log_text.yview)
        log_text.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Configurar tags de colores
        log_text.tag_config("INFO", foreground="#4caf50")    # Verde
        log_text.tag_config("WARNING", foreground="#ff9800") # Naranja
        log_text.tag_config("ERROR", foreground="#f44336")   # Rojo
        log_text.tag_config("DEBUG", foreground="#808080")   # Gris
        
        log_filename = "robot_execution.log"
        self.last_pos = 0
        
        def update_log():
            if not log_window.winfo_exists():
                return
                
            if os.path.exists(log_filename):
                try:
                    with open(log_filename, "r", encoding='utf-8', errors='replace') as f:
                        f.seek(self.last_pos)
                        new_content = f.read()
                        if new_content:
                            self.last_pos = f.tell()
                            
                            # Insertar contenido con colores
                            for line in new_content.splitlines():
                                tag = "DEBUG"
                                if "INFO" in line: tag = "INFO"
                                elif "WARNING" in line: tag = "WARNING"
                                elif "ERROR" in line: tag = "ERROR"
                                
                                log_text.insert(tk.END, line + "\n", tag)
                            
                            log_text.see(tk.END)
                            status_label.config(text="✅ Actualizando...", fg="green")
                except Exception as e:
                    status_label.config(text=f"❌ Error leyendo log: {e}", fg="red")
            
            # Programar siguiente actualización
            log_window.after(1000, update_log)
            
        # Iniciar loop
        update_log()

    def create_controls_section(self, parent):


        """Crear sección de controles de ejecución"""


        # Frame derecho con estilo moderno


        right_frame = tk.Frame(parent, bg=self.bbva_white)


        right_frame.grid(row=0, column=1, padx=(2, 0), pady=10, sticky="nsew")


        


        # Título de la sección con ícono


        controls_title = tk.Label(


            right_frame,


            text="🎮 Controles de Ejecución",


            font=("Tahoma", 18, "bold"),


            fg=self.bbva_blue,


            bg=self.bbva_white


        )


        controls_title.pack(pady=(20, 10), anchor=tk.W, padx=20)


        


        # Línea horizontal debajo del título


        separator = tk.Frame(right_frame, height=2, bg=self.bbva_blue)


        separator.pack(fill=tk.X, padx=20, pady=(0, 20))


        


        # Sección de configuración de fecha


        date_section = tk.Frame(right_frame, bg=self.bbva_white)


        date_section.pack(fill=tk.X, padx=20, pady=(0, 25))


        


        date_title = tk.Label(


            date_section,


            text="Configuración de Fecha",


            font=("Tahoma", 14, "bold"),


            fg=self.bbva_blue,


            bg=self.bbva_white


        )


        date_title.pack(anchor=tk.W, pady=(0, 15))


        


        # Frame para controles de fecha en línea


        date_controls_frame = tk.Frame(date_section, bg=self.bbva_white)


        date_controls_frame.pack(fill=tk.X)


        


        # Año


        year_frame = tk.Frame(date_controls_frame, bg=self.bbva_white)


        year_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)


        


        year_label = tk.Label(


            year_frame,


            text="Año:",


            font=("Tahoma", 12, "bold"),


            fg=self.bbva_blue,


            bg=self.bbva_white


        )


        year_label.pack(side=tk.LEFT)


        


        year_spinbox = tk.Spinbox(


            year_frame,


            from_=2020,


            to=2030,


            textvariable=self.selected_year,


            width=8,


            font=("Tahoma", 12),


            state="readonly",


            relief=tk.FLAT,


            bd=1,


            bg=self.bbva_white,


            fg=self.bbva_blue


        )


        year_spinbox.pack(side=tk.LEFT, padx=(10, 0))


        


        # Espaciador


        spacer = tk.Frame(date_controls_frame, width=20, bg=self.bbva_white)


        spacer.pack(side=tk.LEFT)


        


        # Mes


        month_frame = tk.Frame(date_controls_frame, bg=self.bbva_white)


        month_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)


        


        month_label = tk.Label(


            month_frame,


            text="Mes:",


            font=("Tahoma", 12, "bold"),


            fg=self.bbva_blue,


            bg=self.bbva_white


        )


        month_label.pack(side=tk.LEFT)


        


        months = [


            "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",


            "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"


        ]


        


        month_combobox = ttk.Combobox(


            month_frame,


            textvariable=self.selected_month,


            values=months,


            width=15,


            font=("Tahoma", 12),


            state="readonly"


        )


        month_combobox.pack(side=tk.LEFT, padx=(10, 0))


        month_combobox.set("Julio")  # Valor por defecto


        


        # Botones de acción horizontales


        action_frame = tk.Frame(right_frame, bg=self.bbva_white)
        action_frame.pack(fill=tk.BOTH, expand=True, padx=20)
        
        # Botón para Limpiar Sesión (Nuevo)
        clean_btn = getattr(self, 'create_styled_button', None)
        if clean_btn: # Si existe el método helper (no standard en este archivo pero por si acaso)
             # Fallback a creación manual si no
             pass
             
        clean_session_btn = tk.Button(
            action_frame,
            text="🧹 Limpiar Sesión",
            font=("Arial", 10),
            bg="#f8f9fa",
            fg="#dc3545", # Rojo para indicar acción destructiva
            relief=tk.FLAT,
            command=self.clear_session_data
        )
        clean_session_btn.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))


        


        # Frame para botones principales (3 botones horizontales)


        main_buttons_frame = tk.Frame(action_frame, bg=self.bbva_white)


        


        # Checkbox para modo visible (Debug) - Arriba de los botones


        debug_frame = tk.Frame(action_frame, bg=self.bbva_white)


        debug_frame.pack(pady=(0, 10))


        


        debug_check = tk.Checkbutton(


            debug_frame,


            text="👁️ Modo Visible (Ver lo que hace el robot)",


            variable=self.visible_mode_var,


            font=("Tahoma", 10),


            bg=self.bbva_white,


            fg=self.bbva_blue,


            selectcolor=self.bbva_white,


            activebackground=self.bbva_white


        )


        debug_check.pack(side=tk.LEFT, padx=(0, 10))
        
        # Botón Ver Logs
        logs_btn = tk.Button(
            debug_frame,
            text="📜 Ver Logs en Vivo",
            font=("Tahoma", 9, "bold"),
            bg="#333333",
            fg="white",
            relief=tk.FLAT,
            command=self.open_log_viewer
        )
        logs_btn.pack(side=tk.LEFT)





        main_buttons_frame.pack(pady=(0, 20))


        


        # Botón Iniciar Automatización


        self.start_btn = tk.Button(


            main_buttons_frame,


            text="▶️ Iniciar Automatización",


            font=("Tahoma", 11, "bold"),


            bg=self.bbva_green,


            fg=self.bbva_white,


            relief=tk.FLAT,


            bd=0,


            cursor="hand2",


            command=self.start_automation,


            width=25,


            height=2,


            padx=10,


            pady=8


        )


        self.start_btn.pack(side=tk.LEFT, padx=(0, 10))


        


        # Botón Editar Configuración


        config_btn = tk.Button(


            main_buttons_frame,


            text="⚙️ Editar Configuración",


            font=("Tahoma", 11, "bold"),


            bg=self.bbva_blue,


            fg=self.bbva_white,


            relief=tk.FLAT,


            bd=0,


            cursor="hand2",


            command=self.edit_configuration,


            width=20,


            height=2,


            padx=10,


            pady=8


        )


        config_btn.pack(side=tk.LEFT, padx=(0, 10))


        


        # Botón Iniciar Sesión


        session_btn = tk.Button(


            main_buttons_frame,


            text="🔐 Iniciar Sesión",


            font=("Tahoma", 11, "bold"),


            bg=self.bbva_purple,


            fg=self.bbva_white,


            relief=tk.FLAT,


            bd=0,


            cursor="hand2",


            command=self.init_selenium_session,


            width=18,


            height=2,


            padx=10,


            pady=8


        )


        session_btn.pack(side=tk.LEFT)


        


        # Frame para botones de gestión (más visible y moderno)
        management_frame = tk.Frame(action_frame, bg=self.bbva_light_gray, relief=tk.FLAT, bd=0)
        management_frame.pack(fill=tk.X, pady=(15, 0))
        
        # Título de la sección
        mgmt_title = tk.Label(
            management_frame,
            text="🔧 Herramientas de Gestión",
            font=("Tahoma", 10, "bold"),
            fg=self.bbva_blue,
            bg=self.bbva_light_gray
        )
        mgmt_title.pack(pady=(10, 5))
        
        # Separador decorativo
        separator_top = tk.Frame(management_frame, height=2, bg=self.bbva_blue)
        separator_top.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        # Frame para los dos botones lado a lado
        buttons_row = tk.Frame(management_frame, bg=self.bbva_light_gray)
        buttons_row.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # Botón de gestión de correos (izquierda)
        email_btn = tk.Button(
            buttons_row,
            text="📧\nGestionar\nCorreos",
            font=("Tahoma", 10, "bold"),
            fg=self.bbva_white,
            bg=self.bbva_blue,
            activebackground=self.bbva_light_blue,
            activeforeground=self.bbva_white,
            relief=tk.FLAT,
            bd=0,
            cursor="hand2",
            command=self.open_email_manager,
            width=15,
            height=4,
            padx=10,
            pady=10
        )
        email_btn.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 2))
        
        # Efecto hover para email_btn
        def email_hover_enter(e):
            email_btn.configure(bg=self.bbva_light_blue)
        def email_hover_leave(e):
            email_btn.configure(bg=self.bbva_blue)
        email_btn.bind("<Enter>", email_hover_enter)
        email_btn.bind("<Leave>", email_hover_leave)
        
        # Botón de gestión de archivos (derecha)
        file_mgmt_btn = tk.Button(
            buttons_row,
            text="📁\nGestión de\nArchivos",
            font=("Tahoma", 10, "bold"),
            fg=self.bbva_white,
            bg=self.bbva_green,
            activebackground="#00a651",
            activeforeground=self.bbva_white,
            relief=tk.FLAT,
            bd=0,
            cursor="hand2",
            command=self.open_file_manager,
            width=15,
            height=4,
            padx=10,
            pady=10
        )
        file_mgmt_btn.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(2, 5))
        
        # Efecto hover para file_mgmt_btn
        def file_hover_enter(e):
            file_mgmt_btn.configure(bg="#00b359")
        def file_hover_leave(e):
            file_mgmt_btn.configure(bg=self.bbva_green)
        file_mgmt_btn.bind("<Enter>", file_hover_enter)
        file_mgmt_btn.bind("<Leave>", file_hover_leave)


    


    def create_email_button_section(self, parent):


        """Crear sección con botón para gestión de correos"""


        # Frame central


        center_frame = tk.Frame(parent, bg="white", width=300)


        center_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))


        center_frame.pack_propagate(False)


        


        # Título de la sección


        email_title = tk.Label(


            center_frame,


            text="📧 Gestión de Correos",


            font=("Arial", 14, "bold"),


            fg=self.bbva_blue,


            bg="white"


        )


        email_title.pack(pady=(0, 20))


        


        # Botón para abrir gestión de correos


        email_btn = tk.Button(


            center_frame,


            text="⚙️ Gestionar Destinatarios",


            font=("Arial", 12, "bold"),


            fg="white",


            bg=self.bbva_blue,


            activebackground=self.bbva_light_blue,


            activeforeground="white",


            relief=tk.FLAT,


            cursor="hand2",


            command=self.open_email_manager


        )


        email_btn.pack(pady=20)


        


        # Información de destinatarios actuales


        self.email_info_label = tk.Label(


            center_frame,


            text="",


            font=("Arial", 10),


            fg=self.bbva_blue,


            bg="white",


            wraplength=250


        )


        self.email_info_label.pack(pady=(10, 0))


        


        # Actualizar información de correos


        self.update_email_info()


    


    def open_email_manager(self):


        """Abrir ventana de gestión de correos"""


        email_window = tk.Toplevel(self.root)


        email_window.title("Gestión de Correos - BBVA Automatización")


        email_window.geometry("500x600")


        email_window.configure(bg="white")


        email_window.resizable(False, False)


        


        # Centrar ventana


        email_window.transient(self.root)


        email_window.grab_set()


        


        # Crear contenido de la ventana


        self.create_email_manager_content(email_window)


    
    
    def open_file_manager(self):
    
    
        """Abrir ventana de gestión de archivos"""
        
        
        from gui.file_management_window import open_file_management_window
        
        
        config_path = get_relative_path("3. Configuracion/template_config.json")
        
        
        open_file_management_window(self.root, config_path, self)


    


    def create_email_manager_content(self, parent):


        """Crear contenido de la ventana de gestión de correos"""


        # Frame principal


        main_frame = tk.Frame(parent, bg="white")


        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)


        


        # Título


        title_label = tk.Label(


            main_frame,


            text="📧 Gestión de Correos de Confirmación",


            font=("Arial", 16, "bold"),


            fg=self.bbva_blue,


            bg="white"


        )


        title_label.pack(pady=(0, 20))


        


        # Descripción


        desc_label = tk.Label(


            main_frame,


            text="Gestiona los destinatarios que recibirán correos de confirmación\ncuando se ejecute la automatización.",


            font=("Arial", 10),


            fg="#666",


            bg="white",


            justify=tk.CENTER


        )


        desc_label.pack(pady=(0, 20))


        


        # Frame para lista de correos


        list_frame = tk.Frame(main_frame, bg="white")


        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))


        


        # Etiqueta


        list_label = tk.Label(


            list_frame,


            text="Destinatarios actuales:",


            font=("Arial", 12, "bold"),


            fg=self.bbva_blue,


            bg="white"


        )


        list_label.pack(anchor=tk.W, pady=(0, 10))


        


        # Lista de correos


        self.email_listbox = tk.Listbox(


            list_frame,


            font=("Arial", 10),


            bg="white",


            fg="#333",


            selectbackground=self.bbva_blue,


            selectforeground="white",


            height=8


        )


        self.email_listbox.pack(fill=tk.BOTH, expand=True, pady=(0, 10))


        


        # Scrollbar para la lista


        scrollbar = tk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.email_listbox.yview)


        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)


        self.email_listbox.config(yscrollcommand=scrollbar.set)


        


        # Frame para agregar correos


        add_frame = tk.Frame(main_frame, bg="white")


        add_frame.pack(fill=tk.X, pady=(0, 20))


        


        # Etiqueta


        add_label = tk.Label(


            add_frame,


            text="Nuevo correo:",


            font=("Arial", 10, "bold"),


            fg=self.bbva_blue,


            bg="white"


        )


        add_label.pack(anchor=tk.W, pady=(0, 5))


        


        # Entry para nuevo correo


        self.new_email_var = tk.StringVar()


        self.new_email_entry = tk.Entry(


            add_frame,


            textvariable=self.new_email_var,


            font=("Arial", 10),


            bg="white",


            fg="#333",


            relief=tk.SOLID,


            bd=1


        )


        self.new_email_entry.pack(fill=tk.X, pady=(0, 10))


        


        # Frame para botones


        buttons_frame = tk.Frame(main_frame, bg="white")


        buttons_frame.pack(fill=tk.X, pady=(0, 20))


        


        # Botón agregar


        add_btn = tk.Button(


            buttons_frame,


            text="➕ Agregar",


            font=("Arial", 10, "bold"),


            fg="white",


            bg="#10b981",


            activebackground="#059669",


            activeforeground="white",


            relief=tk.FLAT,


            cursor="hand2",


            command=self.add_email_from_manager


        )


        add_btn.pack(side=tk.LEFT, padx=(0, 10))


        


        # Botón eliminar


        remove_btn = tk.Button(


            buttons_frame,


            text="➖ Eliminar",


            font=("Arial", 10, "bold"),


            fg="white",


            bg="#ef4444",


            activebackground="#dc2626",


            activeforeground="white",


            relief=tk.FLAT,


            cursor="hand2",


            command=self.remove_email_from_manager


        )


        remove_btn.pack(side=tk.LEFT, padx=(0, 10))


        


        # Botón guardar


        save_btn = tk.Button(


            buttons_frame,


            text="💾 Guardar",


            font=("Arial", 10, "bold"),


            fg="white",


            bg=self.bbva_blue,


            activebackground=self.bbva_light_blue,


            activeforeground="white",


            relief=tk.FLAT,


            cursor="hand2",


            command=self.save_emails_from_manager


        )


        save_btn.pack(side=tk.LEFT)


        


        # Botón cerrar


        close_btn = tk.Button(


            main_frame,


            text="❌ Cerrar",


            font=("Arial", 10, "bold"),


            fg="white",


            bg="#6b7280",


            activebackground="#4b5563",


            activeforeground="white",


            relief=tk.FLAT,


            cursor="hand2",


            command=parent.destroy


        )


        close_btn.pack(pady=(10, 0))


        


        # Cargar correos existentes


        self.load_emails_to_manager()


    


    def load_emails_to_manager(self):


        """Cargar correos en la ventana de gestión"""


        self.email_listbox.delete(0, tk.END)


        recipients = self.config.get('email_config', {}).get('recipients', [])


        for email in recipients:


            self.email_listbox.insert(tk.END, email)


    


    def add_email_from_manager(self):


        """Agregar correo desde la ventana de gestión"""


        email = self.new_email_var.get().strip()


        if not email:


            messagebox.showwarning("Advertencia", "Por favor ingresa un correo electrónico")


            return


        


        # Validar formato de correo


        if '@' not in email or '.' not in email:


            messagebox.showwarning("Advertencia", "Por favor ingresa un correo electrónico válido")


            return


        


        # Verificar si ya existe


        existing_emails = list(self.email_listbox.get(0, tk.END))


        if email in existing_emails:


            messagebox.showwarning("Advertencia", "Este correo ya está en la lista")


            return


        


        # Agregar a la lista


        self.email_listbox.insert(tk.END, email)


        self.new_email_var.set("")


        self.new_email_entry.focus()


    


    def remove_email_from_manager(self):


        """Eliminar correo desde la ventana de gestión"""


        selection = self.email_listbox.curselection()


        if not selection:


            messagebox.showwarning("Advertencia", "Por favor selecciona un correo para eliminar")


            return


        


        index = selection[0]


        email = self.email_listbox.get(index)


        


        if messagebox.askyesno("Confirmar", f"¿Eliminar el correo '{email}'?"):


            self.email_listbox.delete(index)


    


    def save_emails_from_manager(self):


        """Guardar correos desde la ventana de gestión"""


        try:


            # Obtener correos de la lista


            emails = list(self.email_listbox.get(0, tk.END))


            


            # Actualizar configuración


            if 'email_config' not in self.config:


                self.config['email_config'] = {}


            


            self.config['email_config']['recipients'] = emails


            


            # Usar ruta relativa (compatible con cualquier nombre de carpeta)


            config_path = get_relative_path('3. Configuracion/template_config.json')


            with open(config_path, 'w', encoding='utf-8') as f:


                json.dump(self.config, f, indent=2, ensure_ascii=False)


            


            # Actualizar información en la ventana principal si existe


            if hasattr(self, 'email_info_label'):


                self.update_email_info()


            


            messagebox.showinfo("Éxito", f"Se guardaron {len(emails)} correos exitosamente")


            


        except Exception as e:


            messagebox.showerror("Error", f"Error al guardar correos: {e}")


    


    def update_email_info(self):


        """Actualizar información de correos en la ventana principal"""


        recipients = self.config.get('email_config', {}).get('recipients', [])


        count = len(recipients)


        


        if count == 0:


            info_text = "No hay destinatarios configurados"


        elif count == 1:


            info_text = f"1 destinatario configurado:\n{recipients[0]}"


        else:


            info_text = f"{count} destinatarios configurados:\n{', '.join(recipients[:2])}"


            if count > 2:


                info_text += f"\ny {count-2} más..."


        


        # Verificar si el label existe antes de actualizarlo


        if hasattr(self, 'email_info_label'):


            self.email_info_label.config(text=info_text)


    


    def create_email_section(self, parent):


        """Crear sección de gestión de correos"""


        # Frame central


        center_frame = tk.Frame(parent, bg="white", width=300)


        center_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))


        center_frame.pack_propagate(False)


        


        # Título de la sección


        email_title = tk.Label(


            center_frame,


            text="📧 Gestión de Correos",


            font=("Arial", 14, "bold"),


            fg=self.bbva_blue,


            bg="white"


        )


        email_title.pack(pady=(0, 20))


        


        # Frame para lista de correos


        email_list_frame = tk.Frame(center_frame, bg="white")


        email_list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))


        


        # Título de la lista


        list_title = tk.Label(


            email_list_frame,


            text="Destinatarios de Confirmación:",


            font=("Arial", 11, "bold"),


            fg=self.bbva_blue,


            bg="white"


        )


        list_title.pack(pady=(0, 10))


        


        # Frame para la lista con scrollbar


        list_container = tk.Frame(email_list_frame, bg="white")


        list_container.pack(fill=tk.BOTH, expand=True)


        


        # Listbox para correos


        self.email_listbox = tk.Listbox(


            list_container,


            font=("Arial", 10),


            selectmode=tk.SINGLE,


            height=8,


            relief=tk.SUNKEN,


            borderwidth=1


        )


        self.email_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)


        


        # Scrollbar para la lista


        email_scrollbar = tk.Scrollbar(list_container, orient=tk.VERTICAL)


        email_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)


        


        # Conectar scrollbar con listbox


        self.email_listbox.config(yscrollcommand=email_scrollbar.set)


        email_scrollbar.config(command=self.email_listbox.yview)


        


        # Frame para controles de correo


        email_controls_frame = tk.Frame(center_frame, bg="white")


        email_controls_frame.pack(fill=tk.X, pady=(0, 20))


        


        # Campo de entrada para nuevo correo


        email_entry_frame = tk.Frame(email_controls_frame, bg="white")


        email_entry_frame.pack(fill=tk.X, pady=(0, 10))


        


        email_label = tk.Label(


            email_entry_frame,


            text="Nuevo correo:",


            font=("Arial", 10),


            fg=self.bbva_blue,


            bg="white"


        )


        email_label.pack(side=tk.LEFT)


        


        self.email_entry = tk.Entry(


            email_entry_frame,


            font=("Arial", 10),


            width=25


        )


        self.email_entry.pack(side=tk.LEFT, padx=(10, 0), fill=tk.X, expand=True)


        


        # Botones de gestión de correos


        email_buttons_frame = tk.Frame(email_controls_frame, bg="white")


        email_buttons_frame.pack(fill=tk.X)


        


        # Botón agregar correo


        add_email_button = tk.Button(


            email_buttons_frame,


            text="➕ Agregar",


            command=self.add_email,


            bg="#28a745",


            fg="white",


            font=("Arial", 9),


            width=8,


            height=1,


            relief=tk.FLAT,


            cursor="hand2"


        )


        add_email_button.pack(side=tk.LEFT, padx=(0, 5))


        


        # Botón eliminar correo


        remove_email_button = tk.Button(


            email_buttons_frame,


            text="➖ Eliminar",


            command=self.remove_email,


            bg="#dc3545",


            fg="white",


            font=("Arial", 9),


            width=8,


            height=1,


            relief=tk.FLAT,


            cursor="hand2"


        )


        remove_email_button.pack(side=tk.LEFT, padx=(0, 5))


        


        # Botón guardar correos


        save_emails_button = tk.Button(


            email_buttons_frame,


            text="💾 Guardar",


            command=self.save_emails,


            bg=self.bbva_blue,


            fg="white",


            font=("Arial", 9),


            width=8,


            height=1,


            relief=tk.FLAT,


            cursor="hand2"


        )


        save_emails_button.pack(side=tk.LEFT)


        


        # Cargar correos existentes


        self.load_emails()


    


    def select_template(self, template_key):


        """Seleccionar una plantilla"""


        self.selected_template.set(template_key)


        


        # Actualizar colores de botones


        for key, btn in self.template_buttons.items():


            if key == template_key:


                btn.config(bg=self.bbva_green)


            else:


                btn.config(bg=self.bbva_blue)


        


        self.log_message(f"📋 Plantilla seleccionada: {template_key}")


    


    def init_selenium_session(self):


        """Abrir ventana de Chrome, iniciar sesión y guardar cookies"""
        
        # Perfil persistente: Chrome gestionará la sesión automáticamente.
        pass


        def run_session_init():
            def kill_chrome_processes():
                """
                Forzar cierre de procesos de Chrome.
                MODIFICADO: Ya NO cierra chrome.exe para evitar afectar al usuario.
                Solo limpia chromedriver.exe huérfanos.
                """
                try:
                    import subprocess
                    # [SEGURIDAD] Comentado para no cerrar ventanas del usuario
                    # subprocess.run(["taskkill", "/F", "/IM", "chrome.exe"], 
                    #              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    
                    # [MODIFICADO] También desactivamos limpieza de chromedriver para evitar quejas
                    # subprocess.run(["taskkill", "/F", "/IM", "chromedriver.exe"], 
                    #              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    return True
                except:
                    return False

            try:
                self.log_message("🔐 Iniciando proceso de autenticación...")
                
                # Crear robot en modo visible (no headless)
                self.robot = WebScreenshotRobot()
                
                # Intentar inicializar el driver
                try:
                    self.robot._setup_driver(headless=False)
                except Exception as e:
                    if "session not created" in str(e).lower() or "devtoolsactiveport" in str(e).lower() or "chrome instance exited" in str(e).lower():
                        self.log_message("⚠️ Detectado bloqueo de Chrome. Intentando liberar procesos...")
                        kill_chrome_processes()
                        time.sleep(2)
                        
                        try:
                            # Reintentar una vez
                            self.log_message("🔄 Reintentando abrir Chrome...")
                            self.robot._setup_driver(headless=False)
                        except Exception as e2:
                            # Si falla de nuevo, el perfil probablemente está corrupto
                            self.log_message("❌ El reintento falló. El perfil parece corrupto.")
                            if messagebox.askyesno("Error de Sesión", 
                                "Chrome sigue fallando al iniciar. Es probable que tu perfil de sesión esté corrupto.\n\n"
                                "¿Quieres resetear el perfil e intentar de nuevo?\n(Tendrás que loguearte otra vez)"):
                                
                                self.log_message("🧹 Borrando perfil corrupto...")
                                kill_chrome_processes()
                                time.sleep(1)
                                profile_path = get_relative_path("chrome_selenium_profile")
                                if os.path.exists(profile_path):
                                    shutil.rmtree(profile_path, ignore_errors=True)
                                
                                self.log_message("🔄 Tercer intento (Perfil limpio)...")
                                self.robot._setup_driver(headless=False)
                            else:
                                raise e2
                    else:
                        raise e
                
                if not self.robot.driver:
                    raise Exception("No se pudo abrir el driver de Chrome")
                
                # Navegar a Google Drive para iniciar sesión
                self.log_message("🌐 Navegando a Google Drive...")
                self.robot.driver.get("https://drive.google.com")
                
                # -------------------------------------------------------------
                # NUEVO: Abrir también la URL del Apps Script para autorizar
                # -------------------------------------------------------------
                apps_script_url = self.config.get('apps_script_config', {}).get('web_app_url', '')
                if apps_script_url:
                    self.log_message("⏳ Abriendo pestaña de autorización (Apps Script)...")
                    time.sleep(3) # Dar tiempo a que cargue Drive un poco
                    try:
                        self.robot.driver.execute_script(f"window.open('{apps_script_url}', '_blank');")
                        self.log_message("✅ Pestaña de autorización abierta.")
                    except Exception as e:
                        self.log_message(f"⚠️ No se pudo abrir pestaña de auth: {e}")

                # Esperar a que el usuario inicie sesión y cierre la ventana manualmente
                self.log_message("⏳ Esperando que inicies sesión y autorices...")
                self.log_message("   1. Inicia sesión en Google Drive.")
                self.log_message("   2. En la OTRA PESTAÑA, si te pide permisos, DÁSELOS.")
                self.log_message("   3. Cuando termines, CIERRA EL NAVEGADOR.")
                self.log_message("   La sesión se guardará automáticamente.")
                
                
                max_wait = 1800  # 30 minutos máximo
                start_time = time.time()
                check_count = 0
                window_closed = False
                
                # Monitorear continuamente hasta que el usuario cierre la ventana
                while time.time() - start_time < max_wait and not window_closed:
                    try:
                        check_count += 1
                        # Verificar si la ventana sigue abierta intentando acceder a title o url
                        _ = self.robot.driver.title
                        
                        # Mostrar progreso
                        if check_count % 10 == 0:
                            elapsed = int(time.time() - start_time)
                            self.log_message(f"   Esperando cierre de ventana... ({elapsed}s)")
                        
                        time.sleep(2)
                        
                    except Exception as e:
                        # Si hay una excepción al acceder al driver, probablemente la ventana se cerró
                        if 'no such window' in str(e).lower() or 'invalid session id' in str(e).lower():
                            window_closed = True
                            self.log_message("🔒 Ventana cerrada por el usuario")
                            break
                        else:
                            # Otros errores, esperar y reintentar
                            time.sleep(2)
                
                # Asegurar que el driver esté cerrado
                if self.robot and self.robot.driver:
                    try:
                        self.robot.close()
                    except:
                        pass
                self.robot = None
                
                # Mensaje de éxito
                self.log_message("✅ Proceso de autenticación completado")
                self.root.after(0, lambda: messagebox.showinfo(
                    "✅ Sesión Iniciada",
                    "Autenticación completada.\n\n"
                    "Google Chrome ha guardado tu sesión en el perfil.\n"
                    "Ya puedes ejecutar la automatización."
                ))
                
            except Exception as e:
                error_msg = str(e)
                self.log_message(f"❌ Error durante la autenticación: {error_msg}")
                if self.robot:
                    try:
                        self.robot.close()
                    except:
                        pass
                    self.robot = None
                
                # Sugerir solución si es error de sesión
                extra_help = ""
                if "session not created" in error_msg.lower():
                    extra_help = "\n\n💡 Sugerencia: Intenta usar el botón 'Limpiar Sesión' primero."
                
                self.root.after(0, lambda: messagebox.showerror(
                    "❌ Error",
                    f"Ocurrió un error al iniciar sesión:\n{error_msg}{extra_help}"
                ))

        # Iniciar el proceso en un hilo separado para no bloquear la GUI
        import threading
        t = threading.Thread(target=run_session_init)
        t.daemon = True
        t.start()
    def start_automation(self):


        """Iniciar automatización"""


        if self.is_running:


            messagebox.showwarning("Advertencia", "La automatización ya está en ejecución")


            return


        


        # Validar selecciones


        if not self.selected_month.get():


            messagebox.showerror("Error", "Por favor selecciona un mes")


            return


        


        # Confirmar ejecución


        template_name = self.selected_template.get()


        year = self.selected_year.get()


        month = self.selected_month.get()


        


        confirm = messagebox.askyesno(


            "Confirmar Ejecución",


            f"¿Ejecutar automatización para:\n\n"


            f"Plantilla: {template_name}\n"


            f"Período: {month} {year}\n\n"


            f"¿Continuar?"


        )


        


        if not confirm:


            return


        


        # Ejecutar en hilo separado


        self.is_running = True


        self.start_btn.config(state=tk.DISABLED, text="⏳ Ejecutando...")


        self.status_label.config(text="Estado: Ejecutando")


        


        thread = threading.Thread(target=self.run_automation_thread)


        thread.daemon = True


        thread.start()


    


    def run_automation_thread(self):


        """Ejecutar automatización en hilo separado"""


        try:


            template_key = self.selected_template.get()


            year = self.selected_year.get()


            month = self.selected_month.get()


            


            # Convertir mes a formato MM


            months_map = {


                "Enero": "01", "Febrero": "02", "Marzo": "03", "Abril": "04",


                "Mayo": "05", "Junio": "06", "Julio": "07", "Agosto": "08",


                "Septiembre": "09", "Octubre": "10", "Noviembre": "11", "Diciembre": "12"


            }


            month_num = months_map[month]


            month_year = f"{month_num}.{year}"


            


            self.log_message(f"🚀 Iniciando automatización para {template_key}")


            self.log_message(f"📅 Período: {month} {year} ({month_year})")


            





            


            # Crear robot si no existe o reconfigurar si ya existe


            config_path = get_relative_path("3. Configuracion/template_config.json")


            if not self.robot:


                self.log_message("🔧 Inicializando robot...")


                self.robot = WebScreenshotRobot(config_path)


            else:


                self.log_message("🔧 Recargando configuración...")


                self.robot.load_config(config_path)


                self.robot.setup_integrations() # Re-inicializar integraciones con nueva config


                


                self.log_message("🔧 Reconfigurando driver en modo headless...")


                # Cerrar driver anterior si existe


                if self.robot.driver:


                    try:


                        self.robot.driver.quit()


                    except:


                        pass


                # Reconfigurar driver en modo headless o visible según selección


                is_headless = not self.visible_mode_var.get()


                self.robot._setup_driver(headless=is_headless)


            


            # Obtener URLs de la plantilla seleccionada


            template_config = self.config.get('templates', {}).get(template_key, {})


            if not template_config:


                raise Exception(f"No se encontró configuración para la plantilla: {template_key}")


            


            # [MODIFICADO] Obtener TAREAS directamente de la estructura del template
            # Esto corrige el problema de "No se encontraron URLs" y soporta múltiples tareas por URL
            tasks_to_process = []
            skipped_count = 0 
            
            sheets_config = template_config.get('sheets', {})
            for sheet_name, sheet_data in sheets_config.items():
                image_positions = sheet_data.get('image_positions', {})
                for task_name, task_data in image_positions.items():
                    # Reconstruir objeto tarea completo para el robot
                    task = {
                        'name': task_name,
                        'url': task_data.get('url'),
                        'functionality_type': task_data.get('functionality_type', 'simple'),
                        'focus_target': task_data.get('focus_target', ''),
                        'filename': task_data.get('filename'),
                        'sheet': sheet_name,
                        'cell': task_data.get('cell'),
                        'description': task_data.get('description', ''),
                        'is_dynamic': task_data.get('is_dynamic', False),
                        'dynamic_parent_folder': task_data.get('dynamic_parent_folder', ''),
                        'dynamic_folder_prefix': task_data.get('dynamic_folder_prefix', ''),
                        'dynamic_folder_format': task_data.get('dynamic_folder_format', ''),
                        'dynamic_filename_prefix': task_data.get('dynamic_filename_prefix', ''),
                        'dynamic_filename_format': task_data.get('dynamic_filename_format', ''),
                        'dynamic_path_steps': task_data.get('dynamic_path_steps', []),
                        'target_sheet_name': task_data.get('target_sheet_name', ''),  # [AGREGADO] Para focus_photo
                        'active': task_data.get('active', True)
                    }
                    if task['url']: # Solo agregar si tiene URL
                        tasks_to_process.append(task)
                    else:
                        skipped_count += 1
            
            if not tasks_to_process:
                if skipped_count > 0:
                     raise Exception(f"No se encontraron tareas VÁLIDAS para la plantilla: {template_key}.\n\n"
                                     f"⚠️ Se detectaron {skipped_count} tareas configuradas pero SIN ENLACE (URL).\n"
                                     f"Por favor, vaya a 'Editar Configuración', edite las tareas y agregue el 'Enlace de la Carpeta Drive'.")
                else:
                     raise Exception(f"No se encontraron tareas configuradas para la plantilla: {template_key}")
            
            
            self.log_message(f"📋 Tareas a procesar: {len(tasks_to_process)}")
            
            # Procesar Tareas
            template_display_name = template_config.get('base_template_name', template_key)
            is_headless = not self.visible_mode_var.get()
            
            # Usar el nuevo método process_tasks
            results = self.robot.process_tasks(tasks_to_process, f"gui_{template_key}", template_display_name, headless=is_headless, year=year, month=month_num)


            


            # Mostrar resultados


            successful = sum(1 for r in results if r['success'])


            self.log_message(f"📸 Capturas exitosas: {successful}/{len(tasks_to_process)}")


            


            # Enviar a Google Sheets


            if successful > 0:


                self.log_message("📤 Enviando a Google Sheets...")


                base_template_name = template_config.get('base_template_name', '')


                result = self.robot.send_to_google_sheets(base_template_name, results, month_year, template_key)


                


                if result and result.get('success'):


                    self.log_message("✅ Envío exitoso a Google Sheets")


                    self.log_message(f"📊 URL: {result.get('spreadsheet_url', 'N/A')}")


                    self.log_message(f"📄 Nombre: {result.get('spreadsheet_name', 'N/A')}")


                    


                    # Mostrar resultados de inserción


                    for res in result.get('results', []):


                        if res.get('success'):


                            self.log_message(f"✅ {res.get('sheet_name')} - {res.get('cell_position')}")


                else:


                    self.log_message("❌ Error al enviar a Google Sheets")


                    error_msg = result.get('error', 'Desconocido') if result else "La integración no devolvió resultados (posiblemente no inicializada)"


                    self.log_message(f"   Error: {error_msg}")


            


            self.log_message("🎉 Automatización completada")


            


            # Limpiar capturas después de ejecución exitosa


            if successful > 0 and result and result.get('success'):


                self.cleanup_screenshots()


            


            # Mostrar mensaje de éxito en la interfaz


            if successful > 0 and result and result.get('success'):


                self.root.after(0, lambda *a: messagebox.showinfo(


                    "✅ Automatización Exitosa", 


                    f"¡Proceso completado exitosamente!\n\n"


                    f"📊 Plantilla: {template_display_name}\n"


                    f"📅 Período: {month} {year}\n"


                    f"📸 Capturas: {successful}/{len(tasks_to_process)}\n"


                    f"📄 Google Sheets: {result.get('spreadsheet_name', 'N/A')}\n"


                    f"📧 Correo enviado a {len(self.config.get('email_config', {}).get('recipients', []))} destinatarios\n"


                    f"🤖 Notificación enviada al Chat\n"


                    f"🧹 Capturas limpiadas automáticamente"


                ))


            


        except Exception as e:


            self.log_message(f"❌ Error en automatización: {e}")


            messagebox.showerror("Error", f"Error en automatización: {e}")


        


        finally:


            # Restaurar interfaz


            self.root.after(0, self.restore_interface)


    


    def restore_interface(self):


        """Restaurar interfaz después de la ejecución"""


        self.is_running = False


        self.start_btn.config(state=tk.NORMAL, text="▶️ Iniciar")


        self.status_label.config(text="Estado: Listo")


    


    def log_message(self, message):


        """Agregar mensaje al log (ahora solo imprime en consola)"""


        timestamp = datetime.now().strftime("%H:%M:%S")


        log_entry = f"[{timestamp}] {message}"


        print(log_entry)


    


    def cleanup_screenshots(self):


        """Limpiar capturas de pantalla después de ejecución exitosa"""


        try:


            import os


            import glob


            


            # Usar ruta relativa (compatible con cualquier nombre de carpeta)


            images_folder = get_relative_path("4. Images")


            screenshot_pattern = os.path.join(images_folder, "*.png")


            screenshot_files = glob.glob(screenshot_pattern)


            


            if screenshot_files:


                # Eliminar cada archivo


                for file_path in screenshot_files:


                    try:


                        os.remove(file_path)


                        self.log_message(f"🧹 Eliminado: {os.path.basename(file_path)}")


                    except Exception as e:


                        self.log_message(f"⚠️ Error al eliminar {os.path.basename(file_path)}: {e}")


                


                self.log_message(f"🧹 Limpieza completada: {len(screenshot_files)} archivos eliminados")


            else:


                self.log_message("🧹 No se encontraron capturas para limpiar")


                


        except Exception as e:


            self.log_message(f"❌ Error en limpieza de capturas: {e}")


    


    def clear_session_data(self):
        """
        Elimina el perfil de Chrome para forzar un reinicio total.
        MATA PROCESOS y borra la carpeta.
        """
        if not messagebox.askyesno("⚠️ RESET TOTAL DE SESIÓN", 
            "¿Confirmas el REINICIO TOTAL del navegador?\n\n"
            "1. Se cerrarán a la fuerza todos los Chrome/Chromedriver.\n"
            "2. Se borrará COMPLETAMENTE el perfil de sesión.\n"
            "3. Tendrás que loguearte de nuevo.\n\n"
            "Úsalo si tienes errores de 'Session not created'."):
            return
            
        try:
            self.log_message("🧹 Iniciando limpieza profunda...")
            
            # 1. Matar procesos
            import subprocess
            self.log_message("🔪 Matando procesos de Chrome...")
            subprocess.run(["taskkill", "/F", "/IM", "chrome.exe"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(["taskkill", "/F", "/IM", "chromedriver.exe"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(1)
            
            # 2. Borrar carpeta del perfil
            profile_path = get_relative_path("chrome_selenium_profile")
            self.log_message(f"🗑️ Eliminando perfil: {profile_path}")
            
            if os.path.exists(profile_path):
                def remove_readonly(func, path, _):
                    "Helper para borrar archivos de solo lectura"
                    try:
                        os.chmod(path, 0o777)
                        func(path)
                    except Exception as e:
                        print(f"Error borrando {path}: {e}")

                try:
                    shutil.rmtree(profile_path, onerror=remove_readonly)
                    self.log_message("✅ Perfil eliminado correctamente.")
                    
                    messagebox.showinfo("Limpieza Completada", 
                        "✅ RESET TOTAL COMPLETADO.\n\n"
                        "El navegador ha sido reiniciado de fábrica.\n"
                        "Por favor, intenta iniciar sesión de nuevo via el botón 'Iniciar Sesión'.")
                except Exception as e:
                    self.log_message(f"⚠️ Error parcial al borrar: {e}")
                    messagebox.showerror("Advertencia", f"No se pudo borrar todo el perfil (¿Antivirus?)\nError: {e}\n\nIntenta reiniciar el PC si el problema persiste.")
            else:
                 self.log_message("ℹ️ No se encontró perfil para borrar.")
                 messagebox.showinfo("Información", "ℹ️ Tu sesión ya estaba limpia (no existe perfil).")

        except Exception as e:
            self.logger.error(f"Error crítico al limpiar sesión: {e}")
            messagebox.showerror("Error", f"Fallo crítico: {e}")

    def edit_configuration(self):


        """Abrir editor de configuración"""


        template_key = self.selected_template.get()


        if not template_key:


            messagebox.showerror("Error", "Por favor selecciona una plantilla primero")


            return


        


        # Crear ventana del editor


        editor_window = tk.Toplevel(self.root)


        editor_window.title(f"Editor de Configuración - {template_key.upper()}")


        editor_window.geometry("1000x700")


        editor_window.resizable(True, True)


        


        # Crear instancia del editor (pasar año y mes seleccionados para preview)
        from gui.config_editor import ConfigurationEditor
        from datetime import datetime
        
        # Obtener año y mes seleccionados
        year = int(self.selected_year.get())
        month_names = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
                       "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
        month_str = self.selected_month.get()
        month = month_names.index(month_str) + 1 if month_str in month_names else datetime.now().month
        
        config_editor = ConfigurationEditor(editor_window, template_key, self.config, self.bbva_blue, year, month)


        


        # Centrar la ventana
        # editor_window.transient(self.root)  # Comentado para permitir botón maximizar
        editor_window.grab_set()


        self.root.wait_window(editor_window)


        


        # Recargar configuración después de cerrar el editor


        self.load_config()


    


    def load_emails(self):


        """Cargar lista de correos desde la configuración"""


        try:


            emails = self.config.get('email_config', {}).get('recipients', [])


            self.email_listbox.delete(0, tk.END)


            for email in emails:


                self.email_listbox.insert(tk.END, email)


            self.log_message(f"📧 Cargados {len(emails)} correos de la configuración")


        except Exception as e:


            self.log_message(f"❌ Error al cargar correos: {e}")


    


    def add_email(self):


        """Agregar nuevo correo a la lista"""


        email = self.email_entry.get().strip()


        if not email:


            messagebox.showwarning("Advertencia", "Por favor ingresa un correo electrónico")


            return


        


        # Validar formato básico de email


        if '@' not in email or '.' not in email:


            messagebox.showwarning("Advertencia", "Por favor ingresa un correo electrónico válido")


            return


        


        # Verificar si ya existe


        existing_emails = list(self.email_listbox.get(0, tk.END))


        if email in existing_emails:


            messagebox.showwarning("Advertencia", "Este correo ya está en la lista")


            return


        


        # Agregar a la lista


        self.email_listbox.insert(tk.END, email)


        self.email_entry.delete(0, tk.END)


        self.log_message(f"📧 Agregado correo: {email}")


    


    def remove_email(self):


        """Eliminar correo seleccionado de la lista"""


        selection = self.email_listbox.curselection()


        if not selection:


            messagebox.showwarning("Advertencia", "Por favor selecciona un correo para eliminar")


            return


        


        index = selection[0]


        email = self.email_listbox.get(index)


        


        if messagebox.askyesno("Confirmar", f"¿Eliminar el correo '{email}'?"):


            self.email_listbox.delete(index)


            self.log_message(f"📧 Eliminado correo: {email}")


    


    def save_emails(self):


        """Guardar lista de correos en la configuración"""


        try:


            emails = list(self.email_listbox.get(0, tk.END))


            


            # Actualizar configuración


            if 'email_config' not in self.config:


                self.config['email_config'] = {}


            


            self.config['email_config']['recipients'] = emails


            


            # Usar ruta relativa (compatible con cualquier nombre de carpeta)


            config_path = get_relative_path('3. Configuracion/template_config.json')


            with open(config_path, 'w', encoding='utf-8') as f:


                json.dump(self.config, f, indent=2, ensure_ascii=False)


            


            self.log_message(f"💾 Guardados {len(emails)} correos en la configuración")


            messagebox.showinfo("Éxito", f"Se guardaron {len(emails)} correos en la configuración")


            


        except Exception as e:


            self.log_message(f"❌ Error al guardar correos: {e}")


            messagebox.showerror("Error", f"Error al guardar correos: {e}")