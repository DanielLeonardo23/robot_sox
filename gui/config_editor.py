#!/usr/bin/env python3

"""
Editor de Configuracion para BBVA Control SOX

AUTOR: Daniel Leonardo Escribas Alan
Codigo: P046235
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
import re

from gui.styles import *
from gui.utils import get_relative_path


class ConfigurationEditor:


    def __init__(self, parent, template_key, config, bbva_blue, preview_year=None, preview_month=None):


        self.parent = parent


        self.template_key = template_key


        self.config = config


        self.bbva_blue = bbva_blue
        
        # Año y mes para preview (usar fecha actual si no se especifica)
        import datetime
        now = datetime.datetime.now()
        self.preview_year = preview_year if preview_year else now.year
        self.preview_month = preview_month if preview_month else now.month


        self.template_config = config.get('templates', {}).get(template_key, {})


        self.url_mappings = config.get('url_mappings', {})


        


        # Variables para los campos


        self.template_name_var = tk.StringVar(value=self.template_config.get('base_template_name', ''))


        self.folder_url_var = tk.StringVar(value=f"https://drive.google.com/drive/folders/{self.template_config.get('parent_folder_id', '')}")


        self.naming_pattern_var = tk.StringVar(value=self.template_config.get('copy_name_format', ''))


        


        # Variables para tareas


        self.selected_task = tk.StringVar()


        self.task_functionality_type_var = tk.StringVar(value="simple")  # Tipo de funcionalidad


        self.task_name_var = tk.StringVar()


        self.task_url_var = tk.StringVar()


        self.task_sheet_var = tk.StringVar()


        self.task_cell_var = tk.StringVar()


        self.task_filename_var = tk.StringVar()


        self.task_description_var = tk.StringVar()
        
        # Variables para configuración técnica
        self.webapp_url_var = tk.StringVar(value=config.get('apps_script_config', {}).get('web_app_url', ''))
        self.webhook_url_var = tk.StringVar(value=config.get('chat_webhook_config', {}).get('webhook_url', ''))


        


        # Variables para campos específicos de funcionalidades


        self.task_focus_target_var = tk.StringVar()  # Para Focus: nombre del archivo/carpeta a enfocar
        self.task_target_sheet_var = tk.StringVar()  # [NUEVO] Para Focus Photo: nombre de la hoja
        
        # Variable para tarea dinámica mensual
        self.is_dynamic_var = tk.BooleanVar(value=False)  # ¿Se repite cada mes?
        self.dynamic_parent_folder_var = tk.StringVar()   # URL de carpeta madre (nunca cambia)
        self.dynamic_folder_prefix_var = tk.StringVar()   # Prefijo del nombre (ej: "HOLA")
        self.dynamic_folder_format_var = tk.StringVar(value="{MM}{YYYY}")  # Formato dinámico
        
        # [NUEVO] Path Builder
        self.dynamic_path_steps = [] # Lista de pasos: [{'type': 'folder', 'mode': 'fixed', 'value': 'X', 'format': ''}]
        self.step_widgets = []       # Referencias a widgets UI par leer valores
        
        # Variables para archivo dinámico (LEGACY - Mantener por compatibilidad si no hay steps)
        self.dynamic_filename_prefix_var = tk.StringVar()
        self.dynamic_filename_format_var = tk.StringVar(value="{MM}{YYYY}")

        self.task_active_var = tk.BooleanVar(value=True)  # Estado de la tarea
        self.task_group_var = tk.StringVar(value="General") # Grupo de la tarea


        


        # Lista de tareas actuales


        self.current_tasks = self._get_tasks_for_template()


        


        self.create_widgets()


        self.load_template_data()


        


    def _get_tasks_for_template(self):
        """
        Obtener tareas para la plantilla seleccionada.
        MODIFICADO: Carga desde 'sheets' -> 'image_positions' para usar el NOMBRE DE TAREA
        como identificador único, evitando que URLs duplicadas eliminen tareas.
        """
        tasks = []
        
        # Obtener configuración de hojas del template
        sheets_config = self.template_config.get('sheets', {})
        
        # Iterar sobre las hojas
        for sheet_name, sheet_data in sheets_config.items():
            image_positions = sheet_data.get('image_positions', {})
            
            # Iterar sobre las tareas en esa hoja
            for task_name, task_data in image_positions.items():
                
                # Reconstruir objeto tarea
                task = {
                    'name': task_name,
                    'functionality_type': task_data.get('functionality_type', 'simple'),
                    'url': task_data.get('url', ''), # Cargar URL guardada
                    'sheet': sheet_name,
                    'cell': task_data.get('cell', ''),
                    'filename': task_data.get('filename', f"{task_name}.png"),
                    'focus_target': task_data.get('focus_target', ''),
                    'is_dynamic': task_data.get('is_dynamic', False),
                    'dynamic_parent_folder': task_data.get('dynamic_parent_folder', ''),
                    'dynamic_folder_prefix': task_data.get('dynamic_folder_prefix', ''),
                    'dynamic_folder_format': task_data.get('dynamic_folder_format', '{MM}{YYYY}'),
                    'dynamic_filename_prefix': task_data.get('dynamic_filename_prefix', ''),
                    'dynamic_filename_format': task_data.get('dynamic_filename_format', '{MM}{YYYY}'),
                    # [FIX] Load Path Steps from JSON
                    'dynamic_path_steps': task_data.get('dynamic_path_steps', []),
                    'description': task_data.get('description', ''),
                    'active': task_data.get('active', True),
                    'group': task_data.get('group', 'General'),
                    'target_sheet_name': task_data.get('target_sheet_name', '')
                }
                tasks.append(task)

        return tasks




    


    def create_widgets(self):


        """Crear todos los widgets del editor"""


        # Frame principal


        main_frame = tk.Frame(self.parent, bg="white")


        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)


        


        # Header principal


        header_frame = tk.Frame(main_frame, bg="white")


        header_frame.pack(fill=tk.X, pady=(0, 20))


        


        header_label = tk.Label(


            header_frame,


            text="⚙️ Editor de Configuración Dinámica",


            font=("Arial", 18, "bold"),


            fg=self.bbva_blue,


            bg="white"


        )


        header_label.pack()


        


        # Tabs


        self.create_tabs(main_frame)


        


        # Botones de acción global


        self.create_action_buttons(main_frame)


    


    def create_tabs(self, parent):


        """Crear pestañas del editor"""


        # Frame para tabs


        tab_frame = tk.Frame(parent, bg="white")


        tab_frame.pack(fill=tk.BOTH, expand=True)


        


        # Botones de tab


        tab_buttons_frame = tk.Frame(tab_frame, bg="white")


        tab_buttons_frame.pack(fill=tk.X, pady=(0, 10))


        


        # Variables para tabs


        self.current_tab = tk.StringVar(value="template")


        


        # Botón Template


        template_btn = tk.Button(


            tab_buttons_frame,


            text="📄 Template",


            font=("Arial", 11, "bold"),


            bg=self.bbva_blue,


            fg="white",


            relief=tk.FLAT,


            command=lambda: self.show_tab("template")


        )


        template_btn.pack(side=tk.LEFT, padx=(0, 5))


        


        # Botón Tareas de Captura


        tasks_btn = tk.Button(


            tab_buttons_frame,


            text="📷 Tareas de Captura",


            font=("Arial", 11, "bold"),


            bg="#9ca3af",


            fg="white",


            relief=tk.FLAT,


            command=lambda: self.show_tab("tasks")


        )


        tasks_btn.pack(side=tk.LEFT, padx=(0, 5))


        


        # Botón Selenium


        selenium_btn = tk.Button(


            tab_buttons_frame,


            text="🌐 Selenium",


            font=("Arial", 11, "bold"),


            bg="#9ca3af",


            fg="white",


            relief=tk.FLAT,


            command=lambda: self.show_tab("selenium")


        )


        selenium_btn.pack(side=tk.LEFT, padx=(0, 5))


        


        # Botón Técnico (Avanzado)


        technical_btn = tk.Button(


            tab_buttons_frame,


            text="🛠️ Técnico",


            font=("Arial", 11, "bold"),


            bg="#9ca3af",


            fg="white",


            relief=tk.FLAT,


            command=lambda: self.show_tab("technical")


        )


        technical_btn.pack(side=tk.LEFT)


        


        # Frame para contenido de tabs


        self.tab_content_frame = tk.Frame(tab_frame, bg="white")


        self.tab_content_frame.pack(fill=tk.BOTH, expand=True)


        
        # Crear frames para todos los tabs PRIMERO
        self.template_frame = tk.Frame(self.tab_content_frame, bg="white")
        self.tasks_frame = tk.Frame(self.tab_content_frame, bg="white")
        self.selenium_frame = tk.Frame(self.tab_content_frame, bg="white")
        self.technical_frame = tk.Frame(self.tab_content_frame, bg="white")


        # Crear contenido de tabs


        self.create_template_tab()


        self.create_tasks_tab()
        
        self.create_selenium_tab()
        
        self.create_technical_tab()




        

        # Mostrar tab por defecto


        self.show_tab("template")


    


    def show_tab(self, tab_name):


        """Mostrar tab específico"""


        self.current_tab.set(tab_name)


        


        # Ocultar todos los frames de contenido


        for widget in self.tab_content_frame.winfo_children():


            widget.pack_forget()


        


        # Mostrar frame correspondiente


        if tab_name == "template":


            self.template_frame.pack(fill=tk.BOTH, expand=True)


        elif tab_name == "tasks":


            self.tasks_frame.pack(fill=tk.BOTH, expand=True)


        elif tab_name == "selenium":


            self.selenium_frame.pack(fill=tk.BOTH, expand=True)


        elif tab_name == "technical":


            self.technical_frame.pack(fill=tk.BOTH, expand=True)


        


        # Actualizar colores de botones


        buttons = self.tab_content_frame.master.master.winfo_children()[0].winfo_children()


        for i, btn in enumerate(buttons):


            if i == 0:  # Template


                btn.config(bg=self.bbva_blue if tab_name == "template" else "#9ca3af")


            elif i == 1:  # Tasks


                btn.config(bg=self.bbva_blue if tab_name == "tasks" else "#9ca3af")


            elif i == 2:  # Selenium


                btn.config(bg=self.bbva_blue if tab_name == "selenium" else "#9ca3af")


            elif i == 3:  # Técnico


                btn.config(bg=self.bbva_blue if tab_name == "technical" else "#9ca3af")


    


    def create_template_tab(self):


        """Crear contenido del tab Template"""
        # self.template_frame ya fue creado en create_tabs
        


        # Título de la sección


        title_label = tk.Label(


            self.template_frame,


            text="📄 Configuración de Template",


            font=("Arial", 16, "bold"),


            fg=self.bbva_blue,


            bg="white"


        )


        title_label.pack(anchor=tk.W, pady=(0, 20))


        


        # Frame para campos


        fields_frame = tk.Frame(self.template_frame, bg="white")


        fields_frame.pack(fill=tk.BOTH, expand=True)


        


        # Campo 1: Nombre del Template


        self.create_field(fields_frame, "Nombre del Template:", self.template_name_var)


        


        # Campo 2: URL de la Carpeta de Google Drive


        self.create_field(fields_frame, "URL de la Carpeta de Google Drive:", self.folder_url_var)


        


        # Campo 3: Patrón de Nomenclatura


        pattern_frame = tk.Frame(fields_frame, bg="white")


        pattern_frame.pack(fill=tk.X, pady=(0, 15))


        


        pattern_label = tk.Label(


            pattern_frame,


            text="Patrón de Nomenclatura:",


            font=("Arial", 11, "bold"),


            fg=self.bbva_blue,


            bg="white"


        )


        pattern_label.pack(anchor=tk.W)


        


        example_label = tk.Label(


            pattern_frame,


            text="Ejemplo: Checklist IPE - IRD ({:02d}.{})",


            font=("Arial", 9),


            fg="#6c757d",


            bg="white"


        )


        example_label.pack(anchor=tk.W, pady=(0, 5))


        


        pattern_entry = tk.Entry(


            pattern_frame,


            textvariable=self.naming_pattern_var,


            font=("Arial", 11),


            width=50


        )


        pattern_entry.pack(fill=tk.X)


    


    def create_tasks_tab(self):
        """Crear contenido del tab Tareas de Captura"""
        # self.tasks_frame ya fue creado en create_tabs
        


        # Frame principal dividido en dos


        tasks_main_frame = tk.Frame(self.tasks_frame, bg="white")


        tasks_main_frame.pack(fill=tk.BOTH, expand=True)


        


        # Panel izquierdo: Lista de tareas (reducido para dar más espacio al formulario)


        left_panel = tk.Frame(tasks_main_frame, bg="white", width=280)


        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))


        left_panel.pack_propagate(False)


        


        # Título del panel izquierdo


        left_title = tk.Label(


            left_panel,


            text="📷 Tareas de Captura",


            font=("Arial", 14, "bold"),


            fg=self.bbva_blue,


            bg="white"


        )


        left_title.pack(anchor=tk.W, pady=(0, 10))


        


        # Botones de acción





        



        toolbar_frame = tk.Frame(left_panel, bg="white")
        toolbar_frame.pack(fill=tk.X, pady=(0, 10))

        # Botón Agregar Tarea
        btn_add = tk.Button(toolbar_frame, text="➕ Agregar Tarea", bg=self.bbva_blue, fg="white", font=("Arial", 9, "bold"), relief=tk.FLAT, command=self.add_task)
        btn_add.pack(side=tk.LEFT, padx=(0, 5))

        # Botón Eliminar Tarea
        btn_delete = tk.Button(toolbar_frame, text="➖ Eliminar Tarea", bg="#dc3545", fg="white", font=("Arial", 9, "bold"), relief=tk.FLAT, command=self.delete_task)
        btn_delete.pack(side=tk.LEFT, padx=5)
        
        # [NUEVO] Botón Duplicar Tarea
        btn_duplicate = tk.Button(toolbar_frame, text="📋 Duplicar Tarea", bg="#28a745", fg="white", font=("Arial", 9, "bold"), relief=tk.FLAT, command=self.duplicate_task)
        btn_duplicate.pack(side=tk.LEFT, padx=5)
        
        # [NUEVO] Botón Crear Carpeta
        btn_add_folder = tk.Button(toolbar_frame, text="📁 + Carpeta", bg="#17a2b8", fg="white", font=("Arial", 9, "bold"), relief=tk.FLAT, command=self.add_folder_dialog)
        btn_add_folder.pack(side=tk.LEFT, padx=5)




        


        # Lista de tareas


        # Lista de tareas (Treeview para iconos y jerarquía)
        # Scrollbar para el Treeview
        tree_scroll = tk.Scrollbar(left_panel)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Configurar estilo ANTES de crear el Treeview
        style = ttk.Style()
        try:
            # style.theme_use("clam") 
            style.theme_use("alt") # 'alt' suele respetar mejor los tags en todas las filas
        except: pass
        
        # Configurar colores de selección - AZUL MÁS BRILLANTE Y VISIBLE
        style.map("Treeview",
                 background=[('selected', 'focus', '#4A90E2'),  # Azul brillante cuando tiene foco
                            ('selected', '!focus', '#7FB3E8')],  # Azul claro cuando no tiene foco
                 foreground=[('selected', 'focus', 'white'),
                            ('selected', '!focus', 'white')])
        self.tasks_tree = ttk.Treeview(
            left_panel,
            columns=("status",), # Solo columna de estado extra, el nombre va en la principal (#0)
            selectmode="browse", # volvemos a selección nativa (confiando en tema ALT)
            yscrollcommand=tree_scroll.set
        )
        
        self.tasks_tree.heading("#0", text="Tarea / Grupo", anchor=tk.W)
        self.tasks_tree.heading("status", text="Estado", anchor=tk.CENTER)
        
        self.tasks_tree.column("#0", width=250, anchor=tk.W)
        self.tasks_tree.column("status", width=50, anchor=tk.CENTER)
        
        # Configurar tags para resaltar selección con color de fondo
        # Configurar tags para resaltar selección con color de fondo (AZUL FUERTE y TEXTO BLANCO)
        # self.tasks_tree.tag_configure("selected_highlight", background="#4A90E2", foreground="white")
        
        self.tasks_tree.pack(fill=tk.BOTH, expand=True)
        tree_scroll.config(command=self.tasks_tree.yview)

        self.tasks_tree.bind('<<TreeviewSelect>>', self.on_task_select)
        self.tasks_tree.bind('<Button-1>', self.on_tree_click) # Click para toggle


        


        # Panel derecho: Editar tarea (aumentado para formulario de 2 columnas)


        right_panel = tk.Frame(tasks_main_frame, bg="white", width=700)


        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))


        right_panel.pack_propagate(False)


        


        # Título del panel derecho


        right_title = tk.Label(


            right_panel,


            text="✏️ Editar Tarea",


            font=("Arial", 14, "bold"),


            fg=self.bbva_blue,


            bg="white"


        )


        right_title.pack(anchor=tk.W, pady=(0, 20))


        


        # Frame para campos de tarea (usando grid para 2 columnas)


        task_fields_frame = tk.Frame(right_panel, bg="white")


        task_fields_frame.pack(fill=tk.BOTH, expand=True)
        
        # Configurar grid para 2 columnas
        task_fields_frame.columnconfigure(0, weight=1)
        task_fields_frame.columnconfigure(1, weight=1)


        


        # Selector de tipo de funcionalidad (ARRIBA DE TODOS LOS CAMPOS)

        # [NUEVO] Contenedor de Estado (Activar/Desactivar)
        status_container = tk.LabelFrame(task_fields_frame, text="Estado", bg="white", fg=self.bbva_blue, font=("Arial", 10, "bold"))
        status_container.pack(fill=tk.X, pady=(0, 15), ipadx=5, ipady=5)
        
        status_check = tk.Checkbutton(
            status_container,
            text="✅ Tarea Activa (Ejecutar esta tarea)",
            variable=self.task_active_var,
            bg="white",
            activebackground="white",
            font=("Arial", 11)
        )
        status_check.pack(anchor=tk.W)


        functionality_frame = tk.Frame(task_fields_frame, bg="white")


        functionality_frame.pack(fill=tk.X, pady=(0, 20))


        


        functionality_label = tk.Label(


            functionality_frame,


            text="Tipo de Funcionalidad:",


            font=("Arial", 11, "bold"),


            fg=self.bbva_blue,


            bg="white"


        )


        functionality_label.pack(anchor=tk.W)


        


        functionality_example = tk.Label(


            functionality_frame,


            text="Selecciona el tipo de captura que deseas realizar",


            font=("Arial", 9),


            fg="#6c757d",


            bg="white"


        )


        functionality_example.pack(anchor=tk.W, pady=(0, 5))


        


        # Mapeo de valores a nombres legibles


        self.functionality_names = {


            "simple": "📸 Captura Simple",


            "focus": "🎯 Enfoque Simple",


            "focus_details": "📋 Enfoque + Detalles",


            "focus_activity": "📊 Enfoque + Actividad",


            "focus_activity": "📊 Enfoque + Actividad",

            "share_list": "👥 Lista de Compartidos (General)",

            "focus_photo": "📸 Focus Photo (Zoom Hoja)"

        }


        


        # Crear combobox con valores internos (usaremos los nombres legibles como display)


        functionality_combo = tk.ttk.Combobox(


            functionality_frame,


            textvariable=self.task_functionality_type_var,


            values=["simple", "focus", "focus_details", "focus_activity", "share_list", "focus_photo"],


            state="readonly",


            font=("Arial", 11),


            width=47


        )


        functionality_combo.pack(fill=tk.X)


        


        # Guardar referencia al combobox para poder actualizarlo


        self.functionality_combo = functionality_combo


        


        # Función para manejar cambio de funcionalidad


        def on_combo_change(event):


            self.on_functionality_changed()


        


        functionality_combo.bind("<<ComboboxSelected>>", on_combo_change)

        # Checkbox para tarea dinámica mensual
        dynamic_frame = tk.Frame(task_fields_frame, bg="#e8f5e9", relief=tk.RIDGE, bd=1)
        dynamic_frame.pack(fill=tk.X, pady=(10, 10))
        
        dynamic_check = tk.Checkbutton(
            dynamic_frame,
            text="🔄 Tarea Dinámica Mensual (la URL se actualiza cada mes)",
            variable=self.is_dynamic_var,
            font=("Arial", 10, "bold"),
            fg="#2e7d32",
            bg="#e8f5e9",
            activebackground="#e8f5e9",
            selectcolor="#e8f5e9",
            cursor="hand2",
            command=self._toggle_dynamic_fields
        )
        dynamic_check.pack(anchor=tk.W, padx=10, pady=8)
        
        # Frame para campos dinámicos (se muestra/oculta según checkbox)
        self.monthly_dynamic_frame = tk.Frame(dynamic_frame, bg="#e8f5e9")
        
        # Campo: URL de la Carpeta Madre (nunca cambia)
        parent_folder_frame = tk.Frame(self.monthly_dynamic_frame, bg="#e8f5e9")
        parent_folder_frame.pack(fill=tk.X, padx=10, pady=(5, 5))
        
        tk.Label(
            parent_folder_frame,
            text="📁 URL de la Carpeta Madre (nunca cambia):",
            font=("Arial", 10, "bold"),
            fg="#1b5e20",
            bg="#e8f5e9"
        ).pack(anchor=tk.W)
        
        tk.Entry(
            parent_folder_frame,
            textvariable=self.dynamic_parent_folder_var,
            font=("Arial", 10),
            width=60
        ).pack(fill=tk.X, pady=(2, 0))
        
        # [NUEVO] Sincronización automática de URL
        def sync_url(*args):
            if hasattr(self, 'task_url_var'):
                self.task_url_var.set(self.dynamic_parent_folder_var.get())
        self.dynamic_parent_folder_var.trace('w', sync_url)
        
        # RENDERIZAR PATH BUILDER (Reemplaza los campos individuales anteriores)
        # Esto usará un frame que se poblará dinámicamente
        self.path_builder_frame = tk.Frame(self.monthly_dynamic_frame, bg="#e8f5e9")
        self.path_builder_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Render inicial (vacío o con datos cargados)
        self._render_path_builder(self.path_builder_frame)


        

        # Crear Canvas con Scrollbar para los campos dinámicos


        canvas_frame = tk.Frame(task_fields_frame, bg="white")


        canvas_frame.pack(fill=tk.BOTH, expand=True)


        


        # Canvas para scroll


        canvas = tk.Canvas(canvas_frame, bg="white", highlightthickness=0)


        scrollbar = tk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)


        


        # Frame para campos dinámicos (se actualizará según la funcionalidad)


        self.dynamic_fields_frame = tk.Frame(canvas, bg="white")


        


        # Configurar scroll


        def configure_scroll_region(event=None):


            canvas.configure(scrollregion=canvas.bbox("all"))


        


        self.dynamic_fields_frame.bind("<Configure>", configure_scroll_region)


        


        # Crear ventana en el canvas


        canvas_window = canvas.create_window((0, 0), window=self.dynamic_fields_frame, anchor="nw")


        


        # Configurar canvas para que se expanda


        def configure_canvas_width(event):


            canvas_width = event.width


            canvas.itemconfig(canvas_window, width=canvas_width)


        


        canvas.bind('<Configure>', configure_canvas_width)


        canvas.configure(yscrollcommand=scrollbar.set)


        


        # Pack canvas y scrollbar


        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)


        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)


        


        # Inicializar referencia al widget de descripción
        self.description_text_widget = None
        
        # Guardar referencia al canvas para poder hacer scroll (Mover aquí arriba antes de create_dynamic_fields)
        self.canvas = canvas

        # Crear campos dinámicos (incluye todos los campos comunes y específicos)
        self.create_dynamic_fields()


        


        # Botón Actualizar Tarea (dentro del frame scrollable)
        update_btn = tk.Button(
            self.dynamic_fields_frame,
            text="📄 Actualizar Tarea",
            font=("Arial", 11, "bold"),
            bg=self.bbva_blue,
            fg="white",
            relief=tk.FLAT,
            command=self.update_task
        )
        update_btn.pack(pady=(20, 0))


        


        # Cargar tareas iniciales


        self.load_tasks()


    


    def create_selenium_tab(self):


        """Crear contenido del tab Selenium"""


        self.selenium_frame = tk.Frame(self.tab_content_frame, bg="white")


        


        # Título de la sección


        title_label = tk.Label(


            self.selenium_frame,


            text="🌐 Configuración de Selenium",


            font=("Arial", 16, "bold"),


            fg=self.bbva_blue,


            bg="white"


        )


        title_label.pack(anchor=tk.W, pady=(0, 20))


        


        # Contenido placeholder


        placeholder_label = tk.Label(


            self.selenium_frame,


            text="Configuración de Selenium próximamente disponible",


            font=("Arial", 12),


            fg="#6c757d",


            bg="white"


        )


        placeholder_label.pack()
    
    def create_technical_tab(self):
        """Crear contenido del tab Técnico"""
        self.technical_frame = tk.Frame(self.tab_content_frame, bg="white")
        
        # Título de la sección
        title_label = tk.Label(
            self.technical_frame,
            text="🛠️ Configuración Técnica",
            font=("Arial", 16, "bold"),
            fg=self.bbva_blue,
            bg="white"
        )
        title_label.pack(anchor=tk.W, pady=(0, 20))
        
        # Frame para campos
        fields_frame = tk.Frame(self.technical_frame, bg="white")
        fields_frame.pack(fill=tk.BOTH, expand=True)
        
        # Campo 1: URL Apps Script
        self.create_field(fields_frame, "URL del Web App (Apps Script):", self.webapp_url_var)
        
        # Información adicional
        info_label = tk.Label(
            fields_frame,
            text="Esta URL conecta con el script de Google que maneja la creación de hojas.",
            font=("Arial", 9),
            fg="#6c757d",
            bg="white"
        )
        info_label.pack(anchor=tk.W, pady=(0, 15))
        
        # Campo 2: Webhook Google Chat
        self.create_field(fields_frame, "Webhook de Google Chat:", self.webhook_url_var)
        
        # Información adicional
        info_label2 = tk.Label(
            fields_frame,
            text="URL para enviar notificaciones al espacio de Google Chat.",
            font=("Arial", 9),
            fg="#6c757d",
            bg="white"
        )
        info_label2.pack(anchor=tk.W, pady=(0, 15))


    


    def create_field(self, parent, label_text, variable):


        """Crear campo de entrada genérico"""


        field_frame = tk.Frame(parent, bg="white")


        field_frame.pack(fill=tk.X, pady=(0, 15))


        


        label = tk.Label(


            field_frame,


            text=label_text,


            font=("Arial", 11, "bold"),


            fg=self.bbva_blue,


            bg="white"


        )


        label.pack(anchor=tk.W)


        


        entry = tk.Entry(


            field_frame,


            textvariable=variable,


            font=("Arial", 11),


            width=50


        )


        entry.pack(fill=tk.X)


    


    def create_task_field(self, parent, label_text, variable, is_textarea=False):


        """Crear campo de entrada para tarea"""


        field_frame = tk.Frame(parent, bg="white")


        field_frame.pack(fill=tk.X, pady=(0, 15))


        


        label = tk.Label(


            field_frame,


            text=label_text,


            font=("Arial", 11, "bold"),


            fg=self.bbva_blue,


            bg="white"


        )


        label.pack(anchor=tk.W)


        


        if is_textarea:


            entry = tk.Text(


                field_frame,


                font=("Arial", 11),


                width=50,


                height=4,


                wrap=tk.WORD


            )


            entry.pack(fill=tk.X)


            # Vincular Text widget con variable


            def update_var(*args):


                variable.set(entry.get("1.0", tk.END).strip())


            entry.bind('<KeyRelease>', lambda e: update_var())


            entry.bind('<FocusOut>', lambda e: update_var())


            field_frame.entry_widget = entry


            field_frame.variable = variable


            if variable.get():


                entry.insert("1.0", variable.get())


        else:


            entry = tk.Entry(


                field_frame,


                textvariable=variable,


                font=("Arial", 11),


                width=50


            )


            entry.pack(fill=tk.X)


        


        return field_frame


    


    def create_dynamic_fields(self):


        """Crear campos dinámicos según el tipo de funcionalidad seleccionada"""


        # Limpiar campos dinámicos existentes (excepto el botón Actualizar si existe)


        for widget in self.dynamic_fields_frame.winfo_children():


            widget.destroy()


        


        functionality_type = self.task_functionality_type_var.get()


        


        # 1. Campo "Nombre de la Tarea" (SIEMPRE visible)


        self.create_task_field(self.dynamic_fields_frame, "Nombre de la Tarea:", self.task_name_var)
        
        # [MOVIDO] Campo de Grupo - SIEMPRE visible
        group_frame = tk.Frame(self.dynamic_fields_frame, bg="white")
        group_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(group_frame, text="Grupo / Carpeta:", font=("Arial", 11, "bold"), fg=self.bbva_blue, bg="white").pack(anchor=tk.W)
        
        # [MEJORA] Combobox para que sea más fácil elegir/crear grupos
        self.group_combo = ttk.Combobox(
            group_frame, 
            textvariable=self.task_group_var,
            font=("Arial", 11),
            width=48
        )
        self.group_combo.pack(fill=tk.X)
        
        # [NUEVO] Poblar valores del combobox inmediatamente
        existing_groups = sorted(list(set(t.get('group', 'General') for t in self.current_tasks if t.get('group'))))
        if not existing_groups: existing_groups = ["General"]
        self.group_combo['values'] = existing_groups



        # 2. Campo de Enlace (varía según funcionalidad)


        if functionality_type == "simple":


            # Captura Simple: solo necesita el enlace


            self.create_task_field(self.dynamic_fields_frame, "(Enlace):", self.task_url_var)


        elif functionality_type in ["focus", "focus_details", "focus_activity", "share_list", "focus_sharelist_members", "focus_sharelist_guests", "focus_photo"]:


            # Todas las demás necesitan enlace de Drive


            self.create_task_field(self.dynamic_fields_frame, "Enlace de la Carpeta Drive:", self.task_url_var)


        


        # 3. Campos específicos según funcionalidad (solo para focus, focus_details, focus_activity)


        if functionality_type in ["focus", "focus_details", "focus_activity", "focus_photo"]:


            # Focus, Focus+Detalles, Focus+Actividad: necesitan nombre del archivo/carpeta a enfocar


            focus_frame = tk.Frame(self.dynamic_fields_frame, bg="white")


            focus_frame.pack(fill=tk.X, pady=(0, 15))


            


            focus_label = tk.Label(


                focus_frame,


                text="Nombre del Archivo/Carpeta a Enfocar (o Abrir):",


                font=("Arial", 11, "bold"),


                fg=self.bbva_blue,


                bg="white"


            )


            focus_label.pack(anchor=tk.W)





            


            focus_example = tk.Label(


                focus_frame,


                text="Ejemplo: MAPING de Mejoras, Cálculo de Provisión IRC-IRD, etc.",


                font=("Arial", 9),


                fg="#6c757d",


                bg="white"


            )


            focus_example.pack(anchor=tk.W, pady=(0, 5))


            


            focus_entry = tk.Entry(


                focus_frame,


                textvariable=self.task_focus_target_var,


                font=("Arial", 11),


                width=50


            )


            focus_entry.pack(fill=tk.X)


        
        if functionality_type == "focus_photo":
             self.create_task_field(self.dynamic_fields_frame, "Nombre de la Hoja Objetivo:", self.task_target_sheet_var)


        


        # 4. Campo "Nombre de la Hoja" (SIEMPRE visible)


        sheet_frame = tk.Frame(self.dynamic_fields_frame, bg="white")


        sheet_frame.pack(fill=tk.X, pady=(0, 15))


        


        sheet_label = tk.Label(


            sheet_frame,


            text="Nombre de la Hoja:",


            font=("Arial", 11, "bold"),


            fg=self.bbva_blue,


            bg="white"


        )


        sheet_label.pack(anchor=tk.W)


        


        sheet_example = tk.Label(


            sheet_frame,


            text="Ejemplo: Hoja 1, Sheet1, etc.",


            font=("Arial", 9),


            fg="#6c757d",


            bg="white"


        )


        sheet_example.pack(anchor=tk.W, pady=(0, 5))


        


        sheet_entry = tk.Entry(


            sheet_frame,


            textvariable=self.task_sheet_var,


            font=("Arial", 11),


            width=50


        )


        sheet_entry.pack(fill=tk.X)


        


        # 5. Campo "Celda de Destino" (SIEMPRE visible)


        cell_frame = tk.Frame(self.dynamic_fields_frame, bg="white")


        cell_frame.pack(fill=tk.X, pady=(0, 15))


        


        cell_label = tk.Label(


            cell_frame,


            text="Celda de Destino:",


            font=("Arial", 11, "bold"),


            fg=self.bbva_blue,


            bg="white"


        )


        cell_label.pack(anchor=tk.W)


        


        cell_example = tk.Label(


            cell_frame,


            text="Ejemplo: A3, D1, J1, etc.",


            font=("Arial", 9),


            fg="#6c757d",


            bg="white"


        )


        cell_example.pack(anchor=tk.W, pady=(0, 5))


        


        cell_entry = tk.Entry(


            cell_frame,


            textvariable=self.task_cell_var,


            font=("Arial", 11),


            width=50


        )


        cell_entry.pack(fill=tk.X)


        


        # 6. Campo "Nombre del Archivo Local" (SIEMPRE visible)


        filename_frame = tk.Frame(self.dynamic_fields_frame, bg="white")


        filename_frame.pack(fill=tk.X, pady=(0, 15))


        


        filename_label = tk.Label(


            filename_frame,


            text="Nombre del Archivo Local:",


            font=("Arial", 11, "bold"),


            fg=self.bbva_blue,


            bg="white"


        )


        filename_label.pack(anchor=tk.W)


        


        filename_example = tk.Label(


            filename_frame,


            text="Ejemplo: captura_ventas_julio_2025.png",


            font=("Arial", 9),


            fg="#6c757d",


            bg="white"


        )


        filename_example.pack(anchor=tk.W, pady=(0, 5))


        


        filename_entry = tk.Entry(


            filename_frame,


            textvariable=self.task_filename_var,


            font=("Arial", 11),


            width=50


        )


        filename_entry.pack(fill=tk.X)


        desc_field = self.create_task_field(self.dynamic_fields_frame, "Descripción:", self.task_description_var, is_textarea=True)


        self.description_text_widget = desc_field.entry_widget if hasattr(desc_field, 'entry_widget') else None


        update_btn = tk.Button(

            self.dynamic_fields_frame,

            text="📄 Actualizar Tarea",

            font=("Arial", 11, "bold"),

            bg=self.bbva_blue,

            fg="white",


            relief=tk.FLAT,

            command=self.update_task


        )

        update_btn.pack(pady=(20, 0))
        
        # [NUEVO] Toggle visibilidad de configuración de archivo dinámico
        # (Se hace aquí para que aplique tanto al cambiar combo como al cargar tarea)
        if hasattr(self, 'file_dynamic_frame'):
            if functionality_type in ["focus", "focus_details", "focus_activity", "focus_photo"]:
                self.file_dynamic_frame.pack(fill=tk.X, padx=10)
            else:
                self.file_dynamic_frame.pack_forget()


        





        


        # Cargar tareas iniciales


        if hasattr(self, 'path_builder_frame'):
            self._render_path_builder(self.path_builder_frame)

        self.load_tasks()


    


    def on_functionality_changed(self, event=None):
        """Manejar cambio de tipo de funcionalidad"""
        # Recrear campos dinámicos (esto mostrará/ocultará campos según la funcionalidad)
        self.create_dynamic_fields()
        
        # [MODIFICADO] El Path Builder ahora siempre es visible si "Tarea Dinámica Mensual" está activo,
        # así que no necesitamos toggle específico aquí.


    


    def create_action_buttons(self, parent):


        """Crear botones de acción global"""


        buttons_frame = tk.Frame(parent, bg="white")


        buttons_frame.pack(fill=tk.X, pady=(20, 0))


        


        save_btn = tk.Button(


            buttons_frame,


            text="💾 Guardar Configuración",


            font=("Arial", 11, "bold"),


            bg=self.bbva_blue,


            fg="white",


            relief=tk.FLAT,


            command=self.save_configuration


        )


        save_btn.pack(side=tk.LEFT, padx=(0, 10))


        


        cancel_btn = tk.Button(


            buttons_frame,


            text="❌ Cancelar",


            font=("Arial", 11, "bold"),


            bg="#dc3545",


            fg="white",


            relief=tk.FLAT,


            command=self.parent.destroy


        )
        cancel_btn.pack(side=tk.LEFT, padx=(0, 10))


    


    def load_template_data(self):


        """Cargar datos del template"""


        # Los datos ya están cargados en las variables


        pass

    def load_tasks(self):
        """Cargar tareas en el Treeview agrupadas"""
        # Limpiar
        for item in self.tasks_tree.get_children():
            self.tasks_tree.delete(item)

        # Agrupar tareas
        groups = {}
        no_group = []
        
        for i, task in enumerate(self.current_tasks):
            group = task.get('group', 'General')
            if not group:
                group = 'General'
                
            if group not in groups:
                groups[group] = []
            
            # Guardamos el índice original para referencia
            task_with_index = task.copy()
            task_with_index['original_index'] = i
            groups[group].append(task_with_index)

        # Insertar grupos y tareas
        for group_name, tasks in groups.items():
            # Insertar nodo padre (carpeta)
            group_id = self.tasks_tree.insert("", tk.END, text=f"📁 {group_name}", open=True, values=("",))
            
            for task in tasks:
                status_icon = "✅" if task.get('active', True) else "❌"
                # Insertar tarea hija
                # Insertar tarea hija
                # ID item es el índice original en string con PREFIJO para evitar problemas de estilo
                # "task_0", "task_1", etc.
                self.tasks_tree.insert(group_id, tk.END, iid=f"task_{task['original_index']}", text=task['name'], values=(status_icon,))

    def on_tree_click(self, event):
        """Manejar clicks en el Treeview (Toggle Status)"""
        region = self.tasks_tree.identify("region", event.x, event.y)
        
        # Solo manejar clics en celdas
        if region != "cell":
            return  # Dejar que el TreeView maneje la selección normalmente
            
        column = self.tasks_tree.identify_column(event.x)
        
        # Solo manejar clics en la columna de ESTADO (#1)
        if column != "#1":
            return  # Dejar que el TreeView maneje la selección normalmente
            
        # Aquí solo llegamos si hicieron clic en la columna de estado
        item_id = self.tasks_tree.identify_row(event.y)
        
        if not item_id: return
        
        # Caso 1: Click en una TAREA (ID numérico)
        if item_id.startswith("task_"): 
            index = int(item_id.split("_")[1])
            current_status = self.current_tasks[index].get('active', True)
            self.current_tasks[index]['active'] = not current_status
            
            # Refrescar vista
            new_icon = "✅" if not current_status else "❌"
            self.tasks_tree.set(item_id, "status", new_icon)
            
            if self.selected_task.get() == self.current_tasks[index]['name']:
                self.task_active_var.set(not current_status)
                
        # Caso 2: Click en un GRUPO (ID string, tiene hijos)
        else:
            children = self.tasks_tree.get_children(item_id)
            if not children: return
            
            # Determinar nuevo estado (si hay alguno inactivo -> activar todos, si todos activos -> desactivar)
            all_active = True
            for child in children:
                if child.startswith("task_"):
                    idx = int(child.split("_")[1])
                    if not self.current_tasks[idx].get('active', True):
                        all_active = False
                        break
            
            new_state = not all_active # Invertir: si todos activos -> False, si alguno inactivo -> True
            
            # Aplicar a todos los hijos
            for child in children:
                if child.startswith("task_"):
                    idx = int(child.split("_")[1])
                    self.current_tasks[idx]['active'] = new_state
                    icon = "✅" if new_state else "❌"
                    self.tasks_tree.set(child, "status", icon)
                    
                    # Si es la seleccionada, actualizar checkbox
                    if self.selected_task.get() == self.current_tasks[idx]['name']:
                        self.task_active_var.set(new_state)
        if item_id.startswith("task_"): 
            index = int(item_id.split("_")[1])
            current_status = self.current_tasks[index].get('active', True)
            self.current_tasks[index]['active'] = not current_status
            
            # Refrescar vista
            new_icon = "✅" if not current_status else "❌"
            self.tasks_tree.set(item_id, "status", new_icon)
            
            if self.selected_task.get() == self.current_tasks[index]['name']:
                self.task_active_var.set(not current_status)
                
        # Caso 2: Click en un GRUPO (ID string, tiene hijos)
        else:
            children = self.tasks_tree.get_children(item_id)
            if not children: return
            
            # Determinar nuevo estado (si hay alguno inactivo -> activar todos, si todos activos -> desactivar)
            all_active = True
            for child in children:
                if child.startswith("task_"):
                    idx = int(child.split("_")[1])
                    if not self.current_tasks[idx].get('active', True):
                        all_active = False
                        break
            
            new_state = not all_active # Invertir: si todos activos -> False, si alguno inactivo -> True
            
            # Aplicar a todos los hijos
            for child in children:
                if child.startswith("task_"):
                    idx = int(child.split("_")[1])
                    self.current_tasks[idx]['active'] = new_state
                    icon = "✅" if new_state else "❌"
                    self.tasks_tree.set(child, "status", icon)
                    
                    # Si es la seleccionada, actualizar checkbox
                    if self.selected_task.get() == self.current_tasks[idx]['name']:
                        self.task_active_var.set(new_state)
    
    
    def on_task_select(self, event):
        """Manejar selección de tarea en Treeview"""
        print("=" * 50)
        print("DEBUG on_task_select: Método llamado")
        
        # Actualizar lista de grupos disponibles en el combobox
        existing_groups = sorted(list(set(t.get('group', 'General') for t in self.current_tasks if t.get('group'))))
        if hasattr(self, 'group_combo'):
            self.group_combo['values'] = existing_groups

        selection = self.tasks_tree.selection()
        print(f"DEBUG on_task_select: selection = {selection}")
        
        if not selection:
            self.selected_task_id = None
            return
        
        item_id = selection[0]
        pass # Placeholder for alignment
        print(f"DEBUG on_task_select: item_id = '{item_id}'")
        print(f"DEBUG on_task_select: item_id.isdigit() = {item_id.isdigit()}")

        
        # GUARDAR LA SELECCIÓN para que no se pierda cuando se hace clic en botones
        self.selected_task_id = item_id
        
        # --- LIMPIEZA: Eliminada lógica manual de tags para confiar en tema ALT + Selección Nativa ---
        
        # Si es un grupo, no hacemos nada (o podríamos mostrar info del grupo)
    
        if not item_id.startswith("task_"):
            print(f"DEBUG on_task_select: Es un grupo (no empieza con task_), retornando")
            return
            
        index = int(item_id.split("_")[1])
        print(f"DEBUG on_task_select: index = {index}, total_tasks = {len(self.current_tasks)}")
        
        if index >= len(self.current_tasks):
            print(f"DEBUG on_task_select: Índice fuera de rango!")
            return
            
        task = self.current_tasks[index]
        print(f"DEBUG on_task_select: Tarea seleccionada = {task.get('name', 'SIN NOMBRE')}")
        print("=" * 50)
        
        # ... Resto de la lógica de carga de datos ...


            
        # Cargar tipo de funcionalidad (por defecto "simple" si no existe)
        functionality_type = task.get('functionality_type', 'simple')
        
        # Actualizar el combobox para mostrar el nombre legible
        if functionality_type in self.functionality_names and hasattr(self, 'functionality_combo'):
            self.functionality_combo.set(self.functionality_names[functionality_type])
            self.task_functionality_type_var.set(functionality_type)
        else:
            self.task_functionality_type_var.set(functionality_type)
        
        
        # [NUEVO] Cargar/Migrar pasos para el Path Builder
        steps = task.get('dynamic_path_steps', [])
        
        # Migración al vuelo: Si no hay steps pero hay campos legacy, convertirlos
        if not steps:
            # Check Folder
            d_prefix = task.get('dynamic_folder_prefix', '')
            d_format = task.get('dynamic_folder_format', '{MM}{YYYY}')
            if d_prefix:
                steps.append({
                    'type': 'folder', 
                    'mode': 'dynamic', 
                    'value': d_prefix, 
                    'format': d_format
                })
                
            # Check File
            f_prefix = task.get('dynamic_filename_prefix', '')
            f_format = task.get('dynamic_filename_format', '{MM}{YYYY}')
            if f_prefix:
                steps.append({
                    'type': 'file', 
                    'mode': 'dynamic', 
                    'value': f_prefix, 
                    'format': f_format
                })
        
        self.dynamic_path_steps = steps

        # Recrear campos dinámicos según el tipo
        self.create_dynamic_fields()
        
        # Cargar datos de la tarea en los campos
        self.task_name_var.set(task.get('name', ''))
        self.task_url_var.set(task.get('url', ''))
        self.task_sheet_var.set(task.get('sheet', ''))
        self.task_cell_var.set(task.get('cell', ''))
        self.task_filename_var.set(task.get('filename', ''))
        self.task_focus_target_var.set(task.get('focus_target', ''))
        
        # Cargar grupo
        self.task_group_var.set(task.get('group', 'General'))
        self.task_target_sheet_var.set(task.get('target_sheet_name', ''))
        
        # Cargar estado de tarea dinámica y sus campos
        self.is_dynamic_var.set(task.get('is_dynamic', False))
        self.dynamic_parent_folder_var.set(task.get('dynamic_parent_folder', ''))
        self.dynamic_folder_prefix_var.set(task.get('dynamic_folder_prefix', ''))
        self.dynamic_folder_prefix_var.set(task.get('dynamic_folder_prefix', ''))
        self.dynamic_folder_format_var.set(task.get('dynamic_folder_format', '{MM}{YYYY}'))
        
        # Cargar archivo dinámico
        self.dynamic_filename_prefix_var.set(task.get('dynamic_filename_prefix', ''))
        self.dynamic_filename_format_var.set(task.get('dynamic_filename_format', '{MM}{YYYY}'))
        
        # Cargar estado activo
        self.task_active_var.set(task.get('active', True))
        
        # Mostrar/ocultar campos dinámicos
        self._toggle_dynamic_fields()
        
        # Cargar descripción (puede ser Text widget)
        description = task.get('description', '')
        self.task_description_var.set(description)
        
        if self.description_text_widget:
            self.description_text_widget.delete("1.0", tk.END)
            self.description_text_widget.insert("1.0", description)
        
        self.selected_task.set(task['name'])


    


    def add_task(self):


        """Agregar nueva tarea"""


        # Crear tarea por defecto


        new_task = {


            'name': f"Nueva_Tarea_{len(self.current_tasks) + 1}",


            'functionality_type': 'simple',


            'url': 'https://www.example.com',


            'sheet': 'Hoja 1',


            'cell': 'A1',


            'filename': f"nueva_tarea_{len(self.current_tasks) + 1}.png",


            'focus_target': '',


            'description': 'Nueva tarea de captura',
            
            'active': True,
            'group': 'General'


        }


        


        self.current_tasks.append(new_task)


        self.load_tasks()


        


        # Seleccionar la nueva tarea


        # Seleccionar la nueva tarea (por ID = índice)
        new_index = len(self.current_tasks) - 1
        # Recargar para que aparezca en el árbol
        self.load_tasks()
        
        # Seleccionar en treeview
        try:
            self.tasks_tree.selection_set(f"task_{new_index}")
            self.tasks_tree.see(f"task_{new_index}")
            self.on_task_select(None)
        except: pass


    def duplicate_task(self):
        """Duplicar la tarea seleccionada con todos sus ajustes"""
        import copy
        
        # Usar la selección guardada en lugar de tree.selection()
        if not hasattr(self, 'selected_task_id') or self.selected_task_id is None:
            messagebox.showwarning("Advertencia", "Por favor selecciona una tarea para duplicar")
            return
        
        try:
            selected_id = self.selected_task_id
            

            if not str(selected_id).startswith("task_"):
                messagebox.showwarning("Advertencia", "Por favor selecciona una tarea, no un grupo")
                return
                
            task_index = int(str(selected_id).split("_")[1])
            
            if task_index < 0 or task_index >= len(self.current_tasks):
                messagebox.showerror("Error", "Tarea no válida")
                return
            

            original_task = self.current_tasks[task_index]
            duplicated_task = copy.deepcopy(original_task)
            
            base_name = duplicated_task.get('name', 'Tarea')
            duplicated_task['name'] = f"{base_name}_copia"
            
            # Agregar la tarea duplicada
            self.current_tasks.append(duplicated_task)
            self.load_tasks()
            
            # Seleccionar la tarea duplicada
            new_index = len(self.current_tasks) - 1
            try:
                self.tasks_tree.selection_set(str(new_index))
                self.tasks_tree.see(str(new_index))
                self.on_task_select(None)
            except: pass
            
            messagebox.showinfo("Éxito", f"Tarea '{base_name}' duplicada correctamente")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al duplicar tarea: {e}")
    

    def add_folder_dialog(self):
        """Diálogo visualizar para crear nueva carpeta"""
        from tkinter import simpledialog
        folder_name = simpledialog.askstring("Crear Carpeta", "Nombre de la nueva carpeta:")
        
        if folder_name:
            folder_name = folder_name.strip()
            # Crear una tarea dummy dentro de esa carpeta
            new_task = {
                'name': f"Nueva Tarea en {folder_name}",
                'sheet': 'Hoja 1',
                'cell': 'A1',
                'url': 'https://www.google.com',
                'functionality_type': 'simple',
                'description': f'Tarea inicial de carpeta {folder_name}',
                'active': True,
                'group': folder_name
            }
            self.current_tasks.append(new_task)
            
            # Recargar y seleccionar
            self.load_tasks()
            new_index = len(self.current_tasks) - 1
            try:
                self.tasks_tree.selection_set(str(new_index))
                self.tasks_tree.see(str(new_index))
                self.on_task_select(None)
            except: pass

    # --------------------------------------------------------------------------
    # PATH BUILDER METHODS (WIZARD DE NAVEGACIÓN PROFUNDA)
    # --------------------------------------------------------------------------
    
    def _render_path_builder(self, parent_frame):
        """Renderiza el constructor de rutas dinámicas (lista de pasos)"""
        # Limpiar frame
        for widget in parent_frame.winfo_children():
            widget.destroy()
            
        # Header
        header_frame = tk.Frame(parent_frame, bg="#e8f5e9")
        header_frame.pack(fill=tk.X, pady=(0, 5))
        
        tk.Label(header_frame, text="Ruta de Navegación (Pasos):", font=("Arial", 10, "bold"), fg="#1b5e20", bg="#e8f5e9").pack(side=tk.LEFT)
        
        # Container con scroll para los pasos (altura fija para no ocultar campos de abajo)
        steps_outer_frame = tk.Frame(parent_frame, bg="#e8f5e9")
        steps_outer_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Canvas y scrollbar
        canvas = tk.Canvas(steps_outer_frame, bg="#e8f5e9", height=120, highlightthickness=0)
        scrollbar = tk.Scrollbar(steps_outer_frame, orient="vertical", command=canvas.yview)
        self.steps_container = tk.Frame(canvas, bg="#e8f5e9")
        
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        canvas_window = canvas.create_window((0, 0), window=self.steps_container, anchor="nw")
        
        # Actualizar scroll region cuando cambie el contenido
        def configure_scroll(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))
            # Ajustar ancho del frame interno al canvas
            canvas.itemconfig(canvas_window, width=canvas.winfo_width())
        
        self.steps_container.bind("<Configure>", configure_scroll)
        canvas.bind("<Configure>", configure_scroll)
        
        # Botón Agregar Paso
        add_btn = tk.Button(
            parent_frame,
            text="➕ Agregar Paso (Subcarpeta/Archivo)",
            font=("Arial", 9, "bold"),
            bg="#2e7d32",
            fg="white",
            relief=tk.FLAT,
            command=self._add_step_row
        )
        add_btn.pack(anchor=tk.W, pady=(0, 10))
        
        # Helper text
        tk.Label(parent_frame, text="Define los pasos para llegar al archivo destino.", font=("Arial", 8), fg="#666", bg="#e8f5e9").pack(anchor=tk.W)
        
        # Limpiar referencias UI previos
        self.step_widgets = []
        
        # Renderizar pasos existentes
        if not self.dynamic_path_steps:
             pass
        else:
            for step_data in self.dynamic_path_steps:
                self._add_step_row(step_data)
                
    def _add_step_row(self, step_data=None):
        """Agrega una fila para un paso de la ruta"""
        if step_data is None:
            # Crear nuevo paso dinámico por defecto para que los campos sean visibles
            step_data = {'type': 'folder', 'mode': 'dynamic', 'text': '', 'text_position': 'none', 'format': '{MM}{YYYY}'}
            
        step_index = len(self.step_widgets) + 1
        
        row_frame = tk.Frame(self.steps_container, bg="white", highlightbackground="#c8e6c9", highlightthickness=1)
        row_frame.pack(fill=tk.X, pady=2, padx=2)
        
        # Label índice
        idx_label = tk.Label(row_frame, text=f"#{step_index}", font=("Arial", 9, "bold"), bg="#e8f5e9", width=3)
        idx_label.pack(side=tk.LEFT, fill=tk.Y)
        
        # Variables
        type_var = tk.StringVar(value=step_data.get('type', 'folder'))
        mode_var = tk.StringVar(value=step_data.get('mode', 'fixed'))
        
        # Migrar 'value' antiguo a 'text' + 'text_position'
        if 'value' in step_data and 'text_position' not in step_data:
            old_value = step_data.get('value', '')
            if old_value:
                step_data['text'] = old_value
                step_data['text_position'] = 'prefix'
            else:
                step_data['text'] = ''
                step_data['text_position'] = 'none'
        
        text_var = tk.StringVar(value=step_data.get('text', ''))
        text_position_var = tk.StringVar(value=step_data.get('text_position', 'none'))
        use_separator_var = tk.BooleanVar(value=step_data.get('use_separator', True))
        format_var = tk.StringVar(value=step_data.get('format', '{MM}{YYYY}'))
        preview_var = tk.StringVar(value="")
        
        # Selector Tipo/Modo
        options = ["📁 Carpeta Fija", "🔄 Carpeta Dinámica", "📄 Archivo Fijo", "📝 Archivo Dinámico"]
        
        initial_combo = "📁 Carpeta Fija"
        if step_data.get('type') == 'folder':
            if step_data.get('mode') == 'dynamic': initial_combo = "🔄 Carpeta Dinámica"
            else: initial_combo = "📁 Carpeta Fija"
        else:
            if step_data.get('mode') == 'dynamic': initial_combo = "📝 Archivo Dinámico"
            else: initial_combo = "📄 Archivo Fijo"
            
        combo_var = tk.StringVar(value=initial_combo)
        
        type_combo = ttk.Combobox(row_frame, textvariable=combo_var, values=options, state="readonly", width=18, font=("Arial", 9))
        type_combo.pack(side=tk.LEFT, padx=5, pady=5)
        
        # Selector Posición del Texto
        position_combo = ttk.Combobox(row_frame, textvariable=text_position_var, 
                                      values=['Ninguno', 'Prefijo', 'Sufijo'], 
                                      state="readonly", width=10, font=("Arial", 9))
        position_combo.pack(side=tk.LEFT, padx=2)
        
        # Mapeo de valores internos a display
        position_map = {'none': 'Ninguno', 'prefix': 'Prefijo', 'suffix': 'Sufijo'}
        reverse_position_map = {'Ninguno': 'none', 'Prefijo': 'prefix', 'Sufijo': 'suffix'}
        text_position_var.set(position_map.get(step_data.get('text_position', 'none'), 'Ninguno'))
        
        # Input Texto Personalizado
        text_entry = tk.Entry(row_frame, textvariable=text_var, width=12, font=("Arial", 9))
        text_entry.pack(side=tk.LEFT, padx=2)
        
        # Checkbox para separador eliminado - el usuario puede incluir _ en el texto personalizado
        
        # Input Formato (contenedor para toggle)
        format_container = tk.Frame(row_frame, bg="white")
        format_container.pack(side=tk.LEFT, padx=2)
        
        format_entry = ttk.Combobox(format_container, textvariable=format_var, 
                                    values=["{YYYY}", "{MM}{YYYY}", "{YYYY}{MM}", "{MM}-{YYYY}", "{MMMM}{YYYY}", "{Mmmm}{YYYY}"], 
                                    width=12, font=("Arial", 9))
        
        # Label Vista Previa
        preview_label = tk.Label(row_frame, textvariable=preview_var, bg="#e3f2fd", 
                                 font=("Arial", 8), relief=tk.SUNKEN, padx=3)
        preview_label.pack(side=tk.LEFT, padx=2)
        
        def update_preview(event=None):
            """Actualiza la vista previa del nombre generado"""
            try:
                # 1. Verificar MODO (Fijo vs Dinámico)
                mode = mode_var.get()
                text = text_var.get()
                
                if mode == 'fixed':
                    result = text
                else:
                    # Modo Dinámico: Usar año y mes + Formato
                    month = self.preview_month
                    year = self.preview_year
                    
                    # Obtener valores
                    position_display = text_position_var.get()
                    position = reverse_position_map.get(position_display, 'none')
                    format_str = format_var.get()
                    
                    # Procesar formato
                    month_names = {1: "enero", 2: "febrero", 3: "marzo", 4: "abril", 5: "mayo", 6: "junio",
                                   7: "julio", 8: "agosto", 9: "septiembre", 10: "octubre", 11: "noviembre", 12: "diciembre"}
                    
                    formatted = format_str
                    formatted = formatted.replace('{MM}', f"{month:02d}")
                    formatted = formatted.replace('{YYYY}', str(year))
                    formatted = formatted.replace('{MMMM}', month_names[month].upper())
                    formatted = formatted.replace('{Mmmm}', month_names[month].capitalize())
                    
                    # Aplicar posición
                    if position == 'prefix' and text:
                        result = f"{text}{formatted}"
                    elif position == 'suffix' and text:
                        result = f"{formatted}{text}"
                    else:
                        result = formatted
                
                preview_var.set(result)
                
                # [NUEVO] Sincronización Automática
                # Solo sincronizar si el usuario está interactuando y somos el último widget
                if hasattr(self, 'step_widgets') and self.step_widgets:
                    last_widget = self.step_widgets[-1]
                    # Verificar si somos el último widget
                    if last_widget['text_var'] == text_var:
                        if hasattr(self, 'task_focus_target_var'):
                            self.task_focus_target_var.set(result)
                        # REMOVIDO: No sobreescribir la hoja (usuario request)
            except:
                preview_var.set("")
        
        def on_type_change(event=None):
            val = combo_var.get()
            if "Carpeta" in val: type_var.set('folder')
            else: type_var.set('file')
            
            if "Dinámica" in val or "Dinámico" in val: 
                mode_var.set('dynamic')
                # Asegurar que los widgets se muestren en el orden correcto
                # Primero olvidar todos
                position_combo.pack_forget()
                text_entry.pack_forget()
                format_entry.pack_forget()
                preview_label.pack_forget()
                # Luego empaquetar en orden correcto
                position_combo.pack(side=tk.LEFT, padx=2)
                text_entry.pack(side=tk.LEFT, padx=2)
                format_entry.pack(side=tk.LEFT, padx=2)
                preview_label.pack(side=tk.LEFT, padx=2)
                update_preview()
            else: 
                mode_var.set('fixed')
                # En modo fijo, mostrar solo el campo de texto para el nombre
                position_combo.pack_forget()
                format_entry.pack_forget()
                preview_label.pack_forget()
                # Mostrar el campo de texto para que el usuario ingrese el nombre
                text_entry.pack_forget()  # Primero olvidar
                text_entry.pack(side=tk.LEFT, padx=2)  # Luego empaquetar
                update_preview()
                
        type_combo.bind("<<ComboboxSelected>>", on_type_change)
        position_combo.bind("<<ComboboxSelected>>", update_preview)
        text_var.trace('w', lambda *args: update_preview())
        format_var.trace('w', lambda *args: update_preview())
        on_type_change() # Init state
        
        # Botón Eliminar
        def delete_cmd(r=row_frame):
            w_obj = next((w for w in self.step_widgets if w['row'] == r), None)
            if w_obj:
                self._remove_step_row(r, w_obj)

        del_btn = tk.Button(row_frame, text="🗑️", command=delete_cmd, bg="#ffebee", relief=tk.FLAT, width=3)
        del_btn.pack(side=tk.RIGHT, padx=5)
        
        # Guardar referencia
        widget_ref = {
            'row': row_frame,
            'type_var': type_var,
            'mode_var': mode_var,
            'text_var': text_var,
            'text_position_var': text_position_var,
            'use_separator_var': use_separator_var,
            'format_var': format_var,
            'combo_var': combo_var,
            'reverse_position_map': reverse_position_map
        }
        self.step_widgets.append(widget_ref)
        
    def _remove_step_row(self, row_widget, widget_ref):
        """Elimina una fila"""
        try:
            row_widget.destroy()
        except: pass
        
        if widget_ref in self.step_widgets:
            self.step_widgets.remove(widget_ref)
            
        # Renumber
        for i, w in enumerate(self.step_widgets):
            for child in w['row'].winfo_children():
                if isinstance(child, tk.Label) and str(child.cget("text")).startswith("#"):
                    child.config(text=f"#{i+1}")
                    break

    def _read_path_builder_values(self):
        """Lee los valores actuales de los widgets del Path Builder"""
        steps = []
        for w in self.step_widgets:
            steps.append({
                'type': w['type_var'].get(),
                'mode': w['mode_var'].get(),
                'text': w['text_var'].get(),
                'text_position': w['reverse_position_map'].get(w['text_position_var'].get(), 'none'),
                'use_separator': w['use_separator_var'].get(),
                'format': w['format_var'].get()
            })
        return steps

    def delete_task(self):


        """Eliminar tarea seleccionada"""

        print("\n" + "=" * 60)
        print("DEBUG delete_task: Botón ELIMINAR presionado")

        # Usar la selección GUARDADA en lugar de leer del TreeView
        # porque la selección se pierde cuando haces clic en el botón
        if not hasattr(self, 'selected_task_id') or self.selected_task_id is None:
            print("DEBUG delete_task: NO HAY SELECCIÓN GUARDADA")
            messagebox.showwarning(
                "Aviso", 
                "Por favor, selecciona una tarea para eliminar.\n\n"
                "PASOS:\n"
                "1. Haz clic en la tarea que quieres eliminar (en la lista de la izquierda)\n"
                "2. Luego haz clic en el botón '➖ Eliminar Tarea'"
            )
            print("=" * 60 + "\n")
            return
            
        item_id = self.selected_task_id
        print(f"DEBUG delete_task: Usando selected_task_id guardado: {item_id}")
        if not item_id.startswith("task_"):
            # Si no empieza con task_, probablemente es un grupo o un ID antiguo de carpeta
             # Verificar si es un grupo (carpeta) comprobando si tiene hijos
            children = self.tasks_tree.get_children(item_id)
            if children or not item_id[0].isdigit(): # Asumir que si no empieza con digito es carpeta
                 print("DEBUG delete_task: ES UN GRUPO (no es task_id)")
                 messagebox.showwarning("Aviso", "Selecciona una tarea, no un grupo.\n\nPara eliminar un grupo, elimina todas las tareas dentro de él.")
                 return
        
        # Verificar si el ID es un número (índice de tarea)
        try:
            # Extraer índice del ID "task_X"
            index = int(item_id.split("_")[1])
            print(f"DEBUG delete_task: Índice convertido: {index}")
        except (ValueError, IndexError):
            print(f"DEBUG delete_task: ERROR - ID no válido para parsing: {item_id}")
            messagebox.showerror("Error", f"ID de tarea inválido: {item_id}")
            print("=" * 60 + "\n")
            return
        
        # Validar que el índice sea válido
        print(f"DEBUG delete_task: Total de tareas: {len(self.current_tasks)}")
        if index < 0 or index >= len(self.current_tasks):
            print(f"DEBUG delete_task: ERROR - Índice fuera de rango")
            messagebox.showerror("Error", f"Índice de tarea fuera de rango: {index}\nTotal de tareas: {len(self.current_tasks)}")
            print("=" * 60 + "\n")
            return


        task_name = self.current_tasks[index]['name']
        print(f"DEBUG delete_task: Tarea a eliminar: {task_name}")


        


        if messagebox.askyesno("Confirmar", f"¿Eliminar la tarea '{task_name}'?"):


            del self.current_tasks[index]
            print(f"DEBUG delete_task: Tarea eliminada del índice {index}")


            self.load_tasks()


            


            # Limpiar campos


            self.task_functionality_type_var.set('simple')


            self.task_name_var.set('')


            self.task_url_var.set('')


            self.task_sheet_var.set('')


            self.task_cell_var.set('')


            self.task_filename_var.set('')


            self.task_focus_target_var.set('')


            self.task_description_var.set('')


            self.selected_task.set('')


            # Recrear campos dinámicos


            self.create_dynamic_fields()
            
            # Limpiar selección guardada
            self.selected_task_id = None
            
            messagebox.showinfo("Éxito", f"Tarea '{task_name}' eliminada correctamente.")
            print(f"DEBUG delete_task: Eliminación completada exitosamente")

        print("=" * 60 + "\n")





    


    def update_task(self):


        """Actualizar tarea seleccionada"""


        # Usar el nombre original de la tarea guardado en selected_task


        # Si no existe, usar el nombre actual del campo


        original_task_name = self.selected_task.get()


        if not original_task_name:


            # Si no hay nombre original, intentar usar el nombre actual


            original_task_name = self.task_name_var.get()


            if not original_task_name:


                messagebox.showwarning("Advertencia", "Por favor selecciona una tarea para actualizar")


                return


        


        # Buscar la tarea por nombre original


        task_index = None


        for i, task in enumerate(self.current_tasks):


            if task['name'] == original_task_name:


                task_index = i


                break


        


        if task_index is None:


            messagebox.showwarning("Advertencia", f"No se encontró la tarea '{original_task_name}' para actualizar")


            return


        


        # Obtener descripción del widget Text si existe


        description = self.task_description_var.get()


        if self.description_text_widget:


            description = self.description_text_widget.get("1.0", tk.END).strip()


        


        # Actualizar tarea con los valores de los campos


        self.current_tasks[task_index] = {


            'name': self.task_name_var.get(),


            'functionality_type': self.task_functionality_type_var.get(),


            'url': self.task_url_var.get(),


            'sheet': self.task_sheet_var.get(),


            'cell': self.task_cell_var.get(),


            'filename': self.task_filename_var.get(),


            'focus_target': self.task_focus_target_var.get(),
            
            'is_dynamic': self.is_dynamic_var.get(),
            'dynamic_parent_folder': self.dynamic_parent_folder_var.get(),
            'dynamic_folder_prefix': self.dynamic_folder_prefix_var.get(),
            'dynamic_folder_format': self.dynamic_folder_format_var.get(),


            'description': description,
            
            'description': description,
            
            'active': self.task_active_var.get(),
            'group': self.task_group_var.get(),
            'target_sheet_name': self.task_target_sheet_var.get(),
            'dynamic_filename_prefix': self.dynamic_filename_prefix_var.get(),
            'dynamic_filename_format': self.dynamic_filename_format_var.get(),
            
            # [NUEVO] Path Builder Steps
            'dynamic_path_steps': self._read_path_builder_values()
        }


        


        self.load_tasks()


        


        # Actualizar el nombre original guardado con el nuevo nombre


        new_task_name = self.task_name_var.get()


        self.selected_task.set(new_task_name)


        


        # Reseleccionar la tarea actualizada en el listbox


        for i, task in enumerate(self.current_tasks):
            if task['name'] == new_task_name:
                # En treeview el ID es el índice original, pero al recargar (load_tasks)
                # los IDs pueden cambiar si reordenamos (pero aquí solo actualizamos datos)
                # Mejor recargar todo y buscar por nombre
                self.load_tasks()
                
                # Buscar el ID del nuevo nombre
                for child in self.tasks_tree.get_children(): # Grupos
                    for item in self.tasks_tree.get_children(child): # Tareas
                         if self.tasks_tree.item(item)['text'] == new_task_name:
                             self.tasks_tree.selection_set(item)
                             self.tasks_tree.see(item)
                             break
                break


        


        messagebox.showinfo("Éxito", "Tarea actualizada correctamente")


    



    def _update_current_task_from_ui(self):
        """
        Actualiza los datos de la tarea seleccionada actualmente desde la UI (sin popups).
        Útil para 'Guardar Configuración' para capturar cambios no confirmados.
        """
        original_task_name = self.selected_task.get()
        if not original_task_name:
            return

        task_index = None
        for i, task in enumerate(self.current_tasks):
            if task['name'] == original_task_name:
                task_index = i
                break
        
        if task_index is None:
            return

        # Obtener descripción
        description = self.task_description_var.get()
        if self.description_text_widget:
            description = self.description_text_widget.get("1.0", tk.END).strip()

        # Actualizar
        self.current_tasks[task_index].update({
            'name': self.task_name_var.get(),
            'functionality_type': self.task_functionality_type_var.get(),
            'url': self.task_url_var.get(), # [CRITICO] Aquí se captura la URL de la UI
            'sheet': self.task_sheet_var.get(),
            'cell': self.task_cell_var.get(),
            'filename': self.task_filename_var.get(),
            'focus_target': self.task_focus_target_var.get(),
            'is_dynamic': self.is_dynamic_var.get(),
            'dynamic_parent_folder': self.dynamic_parent_folder_var.get(),
            'dynamic_folder_prefix': self.dynamic_folder_prefix_var.get(),
            'dynamic_folder_format': self.dynamic_folder_format_var.get(),
            'dynamic_filename_prefix': self.dynamic_filename_prefix_var.get(),
            'dynamic_filename_format': self.dynamic_filename_format_var.get(),
            'target_sheet_name': self.task_target_sheet_var.get(),
            'description': description,
            # [NUEVO] Path Builder Steps (Critical for Save)
            'dynamic_path_steps': self._read_path_builder_values()
        })

    def save_configuration(self):


        """Guardar configuración en el JSON"""


        try:


            print(f"💾 Intentando guardar configuración...")


            


            # Verificar integridad de self.config


            if not isinstance(self.config, dict):


                print("⚠️ self.config no es un diccionario, reinicializando...")


                self.config = {}


                


            if 'templates' not in self.config:


                print("⚠️ Key 'templates' no encontrada, creando...")


                self.config['templates'] = {}


                


            if self.template_key not in self.config['templates']:


                 print(f"⚠️ Template {self.template_key} no encontrado, creando...")


                 self.config['templates'][self.template_key] = {}


            # [MEJORA UX] El bloque anterior con update_task_silently se eliminó porque generaba error
            # y es redundante con _update_current_task_from_ui que se llama a continuación.

            
            
            # [FIX CRÍTICO] Siempre actualizar la tarea actual desde la UI antes de guardar
            print("📝 Actualizando tarea actual desde la UI...")
            
            # Primero intentar con la tarea seleccionada
            if self.selected_task.get():
                print(f"   Tarea seleccionada: {self.selected_task.get()}")
                self._update_current_task_from_ui()
            else:
                # Si no hay selección, intentar actualizar desde los campos de la UI
                current_name = self.task_name_var.get() if hasattr(self, 'task_name_var') else None
                if current_name and self.current_tasks:
                    print(f"   Actualizando tarea desde UI: {current_name}")
                    for i, task in enumerate(self.current_tasks):
                        if task['name'] == current_name:
                            self.current_tasks[i]['url'] = self.task_url_var.get()
                            self.current_tasks[i]['sheet'] = self.task_sheet_var.get()
                            self.current_tasks[i]['cell'] = self.task_cell_var.get()
                            print(f"   ✅ Tarea actualizada: {current_name}")
                            break

            # [VALIDACION] Verificar nombres de hojas antes de guardar
            for task in self.current_tasks:
                sheet_name = task.get('sheet', '')
                is_valid, error_msg = self._validate_sheet_name(sheet_name)
                if not is_valid:
                    messagebox.showerror("Error de Validación", 
                        f"Error en la tarea '{task['name']}':\n"
                        f"El nombre de la hoja '{sheet_name}' no es válido.\n\n"
                        f"{error_msg}")
                    return





            # Actualizar configuración del template


            self.config['templates'][self.template_key].update({


                'base_template_name': self.template_name_var.get(),


                'parent_folder_id': self.folder_url_var.get().split('/')[-1],


                'copy_name_format': self.naming_pattern_var.get()


            })


            
            # Actualizar configuración técnica
            if 'apps_script_config' not in self.config:
                self.config['apps_script_config'] = {}
            if 'chat_webhook_config' not in self.config:
                self.config['chat_webhook_config'] = {}
                
            self.config['apps_script_config']['web_app_url'] = self.webapp_url_var.get().strip()
            self.config['chat_webhook_config']['webhook_url'] = self.webhook_url_var.get().strip()


            


            # Actualizar URL mappings basado en las tareas


            # Asegurar que existe en config


            if 'url_mappings' not in self.config:


                self.config['url_mappings'] = {}


                self.url_mappings = self.config['url_mappings']


            else:


                # Si self.url_mappings estaba desconectado (por get({}, {})), reconectarlo


                # O mejor, usar el del config directamente


                pass 


                


            # Primero eliminar mappings existentes para esta plantilla


            # Usamos self.url_mappings que es el diccionario con el que trabajamos


            urls_to_remove = []


            for url, mapping in self.url_mappings.items():


                if mapping.get('template') == self.template_key:


                    urls_to_remove.append(url)


            


            for url in urls_to_remove:


                if url in self.url_mappings:


                    del self.url_mappings[url]


            


            # Agregar nuevos mappings basado en las tareas


            for task in self.current_tasks:


                if task['url']: # Solo si tiene URL


                    self.url_mappings[task['url']] = {


                        'template': self.template_key,


                        'sheet': task['sheet'],


                        'position': task['name'],
                        'is_dynamic': task.get('is_dynamic', False),
                        'dynamic_parent_folder': task.get('dynamic_parent_folder', ''),
                        'dynamic_folder_prefix': task.get('dynamic_folder_prefix', ''),
                        'dynamic_parent_folder': task.get('dynamic_parent_folder', ''),
                        'dynamic_folder_prefix': task.get('dynamic_folder_prefix', ''),
                        'dynamic_folder_format': task.get('dynamic_folder_format', ''),
                        'dynamic_filename_prefix': task.get('dynamic_filename_prefix', ''),
                        'dynamic_filename_format': task.get('dynamic_filename_format', ''),
                        'dynamic_path_steps': task.get('dynamic_path_steps', [])
                    }


            


            # Asegurar que se guarde en config


            self.config['url_mappings'] = self.url_mappings


            


            # Actualizar sheets en la configuración del template


            sheets_config = {}


            for task in self.current_tasks:


                sheet_name = task['sheet']


                if sheet_name not in sheets_config:


                    sheets_config[sheet_name] = {


                        'description': f'Hoja para almacenar capturas de pantalla',


                        'image_positions': {}


                    }


                


                sheets_config[sheet_name]['image_positions'][task['name']] = {
                    'cell': task['cell'],
                    'functionality_type': task.get('functionality_type', 'simple'),
                    'filename': task.get('filename', f"{task['name']}.png"),
                    'focus_target': task.get('focus_target', ''),
                    'description': task.get('description', ''),
                    'url': task.get('url', ''),
                    'is_dynamic': task.get('is_dynamic', False),
                    'dynamic_parent_folder': task.get('dynamic_parent_folder', ''),
                    'dynamic_folder_prefix': task.get('dynamic_folder_prefix', ''),
                    'dynamic_folder_format': task.get('dynamic_folder_format', '{MM}{YYYY}'),
                    'dynamic_filename_prefix': task.get('dynamic_filename_prefix', ''),
                    'dynamic_filename_format': task.get('dynamic_filename_format', '{MM}{YYYY}'),
                    'dynamic_path_steps': task.get('dynamic_path_steps', []),
                    'size': {'width': 400, 'height': 300},
                    'active': task.get('active', True),
                    'group': task.get('group', 'General'),
                    'target_sheet_name': task.get('target_sheet_name', '')
                }


            


            self.config['templates'][self.template_key]['sheets'] = sheets_config


            


            # Usar ruta relativa (compatible con cualquier nombre de carpeta)


            config_path = get_relative_path('3. Configuracion/template_config.json')


            with open(config_path, 'w', encoding='utf-8') as f:


                json.dump(self.config, f, indent=2, ensure_ascii=False)


            


            messagebox.showinfo("Éxito", "Configuración guardada correctamente")


            self.parent.destroy()


            


        except Exception as e:


            print(f"❌ Error al guardar configuración: {e}")


            import traceback


            traceback.print_exc()


            messagebox.showerror("Error", f"Error al guardar configuración: {e}")


    


    
    def _toggle_dynamic_fields(self):
        """Muestra u oculta los campos de configuración dinámica según el checkbox"""
        if self.is_dynamic_var.get():
            # Mostrar campos dinámicos
            self.monthly_dynamic_frame.pack(fill=tk.X, padx=5, pady=(0, 5))
        else:
            # Ocultar campos dinámicos
            self.monthly_dynamic_frame.pack_forget()




    def create_selenium_tab(self):
        """Crear contenido del tab Selenium"""
        # Título
        title_label = tk.Label(
            self.selenium_frame,
            text="🌐 Configuración de Selenium",
            font=("Arial", 16, "bold"),
            fg=self.bbva_blue,
            bg="white"
        )
        title_label.pack(anchor=tk.W, pady=(0, 20))
        
        # Frame para campos
        fields_frame = tk.Frame(self.selenium_frame, bg="white")
        fields_frame.pack(fill=tk.BOTH, expand=True)
        
        # Variable para ChromeDriver
        self.chromedriver_path_var = tk.StringVar(value="chromedriver.exe")
        
        # Campo: Ruta del ChromeDriver
        driver_frame = tk.Frame(fields_frame, bg="white")
        driver_frame.pack(fill=tk.X, pady=(0, 15))
        
        driver_label = tk.Label(
            driver_frame,
            text="Ruta del ChromeDriver:",
            font=("Arial", 11, "bold"),
            fg=self.bbva_blue,
            bg="white"
        )
        driver_label.pack(anchor=tk.W)
        
        driver_entry = tk.Entry(
            driver_frame,
            textvariable=self.chromedriver_path_var,
            font=("Arial", 11),
            width=50
        )
        driver_entry.pack(fill=tk.X, pady=(5, 0))
        
        # Variable para perfil de Chrome
        self.chrome_profile_var = tk.StringVar(value="chrome_selenium_profile")
        
        # Campo: Perfil de Chrome
        profile_frame = tk.Frame(fields_frame, bg="white")
        profile_frame.pack(fill=tk.X, pady=(0, 15))
        
        profile_label = tk.Label(
            profile_frame,
            text="Carpeta del Perfil de Chrome:",
            font=("Arial", 11, "bold"),
            fg=self.bbva_blue,
            bg="white"
        )
        profile_label.pack(anchor=tk.W)
        
        profile_entry = tk.Entry(
            profile_frame,
            textvariable=self.chrome_profile_var,
            font=("Arial", 11),
            width=50
        )
        profile_entry.pack(fill=tk.X, pady=(5, 0))
        
        # Variables para timeouts
        self.timeout_page_var = tk.StringVar(value="30")
        self.timeout_element_var = tk.StringVar(value="10")
        
        # Frame para timeouts
        timeout_frame = tk.Frame(fields_frame, bg="white")
        timeout_frame.pack(fill=tk.X, pady=(0, 15))
        
        timeout_label = tk.Label(
            timeout_frame,
            text="Timeouts (segundos):",
            font=("Arial", 11, "bold"),
            fg=self.bbva_blue,
            bg="white"
        )
        timeout_label.pack(anchor=tk.W)
        
        timeout_inner = tk.Frame(timeout_frame, bg="white")
        timeout_inner.pack(fill=tk.X, pady=(5, 0))
        
        tk.Label(timeout_inner, text="Carga de página:", bg="white").pack(side=tk.LEFT)
        tk.Entry(timeout_inner, textvariable=self.timeout_page_var, width=5).pack(side=tk.LEFT, padx=(5, 20))
        
        tk.Label(timeout_inner, text="Espera de elemento:", bg="white").pack(side=tk.LEFT)
        tk.Entry(timeout_inner, textvariable=self.timeout_element_var, width=5).pack(side=tk.LEFT, padx=(5, 0))

    def create_technical_tab(self):
        """Crear contenido del tab Técnico"""
        # Título
        title_label = tk.Label(
            self.technical_frame,
            text="🛠️ Configuración Técnica",
            font=("Arial", 16, "bold"),
            fg=self.bbva_blue,
            bg="white"
        )
        title_label.pack(anchor=tk.W, pady=(0, 20))
        
        # Frame para campos
        fields_frame = tk.Frame(self.technical_frame, bg="white")
        fields_frame.pack(fill=tk.BOTH, expand=True)
        
        # Campo: URL del Web App (Google Apps Script)
        webapp_frame = tk.Frame(fields_frame, bg="white")
        webapp_frame.pack(fill=tk.X, pady=(0, 15))
        
        webapp_label = tk.Label(
            webapp_frame,
            text="URL del Google Apps Script (Web App):",
            font=("Arial", 11, "bold"),
            fg=self.bbva_blue,
            bg="white"
        )
        webapp_label.pack(anchor=tk.W)
        
        webapp_entry = tk.Entry(
            webapp_frame,
            textvariable=self.webapp_url_var,
            font=("Arial", 10),
            width=70
        )
        webapp_entry.pack(fill=tk.X, pady=(5, 0))
        
        # Campo: URL del Webhook de Chat
        webhook_frame = tk.Frame(fields_frame, bg="white")
        webhook_frame.pack(fill=tk.X, pady=(0, 15))
        
        webhook_label = tk.Label(
            webhook_frame,
            text="URL del Webhook de Google Chat:",
            font=("Arial", 11, "bold"),
            fg=self.bbva_blue,
            bg="white"
        )
        webhook_label.pack(anchor=tk.W)
        
        webhook_entry = tk.Entry(
            webhook_frame,
            textvariable=self.webhook_url_var,
            font=("Arial", 10),
            width=70
        )
        webhook_entry.pack(fill=tk.X, pady=(5, 0))
        
        # Nota informativa
        note_frame = tk.Frame(fields_frame, bg="#fff3cd", relief=tk.RIDGE, bd=1)
        note_frame.pack(fill=tk.X, pady=(20, 0))
        
        note_label = tk.Label(
            note_frame,
            text="⚠️ Estas configuraciones son técnicas. Modifícalas solo si sabes lo que haces.",
            font=("Arial", 10),
            fg="#856404",
            bg="#fff3cd",
            padx=10,
            pady=10
        )
        note_label.pack()

    def open_advanced_settings(self):


        AdvancedConfigDialog(self.root, self.config)





    def _validate_sheet_name(self, sheet_name):
        """
        Valida si el nombre de la hoja es aceptable para Google Sheets.
        Reglas:
        - No vacío
        - No más de 100 caracteres
        - No caracteres prohibidos: : / ? * [ ] \\ 
        - No empezar ni terminar con comilla simple '
        - [Usuario] No terminar con punto .
        """
        if not sheet_name:
            return False, "El nombre de la hoja no puede estar vacío."
        
        if len(sheet_name) > 100:
            return False, "El nombre excede los 100 caracteres."
            
        forbidden_chars = [':', '/', '?', '*', '[', ']', '\\\\']
        for char in forbidden_chars:
            if char in sheet_name:
                return False, f"El nombre contiene caracteres prohibidos: {char}"
        
        if sheet_name.startswith("'") or sheet_name.endswith("'"):
            return False, "El nombre no puede empezar ni terminar con comilla simple (')."
            
        if sheet_name.endswith("."):
            return False, "El nombre no puede terminar con punto (.)."
            
        return True, ""




class AdvancedConfigDialog:





    """Diálogo para configuracin avanzada (URLs tcnicas)"""





    def __init__(self, parent, current_config):





        self.parent = tk.Toplevel(parent)





        self.parent.title("Configuración Avanzada")





        self.parent.geometry("600x350")



        self.parent.resizable(True, True)  # Permitir redimensionar


        self.parent.grab_set()  # Modal





        





        self.config = current_config





        self.bbva_blue = "#004481"





        self.bbva_light_blue = "#5BBEFF"





        self.bbva_white = "#FFFFFF"





        





        self.parent.configure(bg=self.bbva_white)





        





        # Centrar ventana





        self._center_window()





        





        self._create_widgets()





        





    def _center_window(self):





        self.parent.update_idletasks()





        width = self.parent.winfo_width()





        height = self.parent.winfo_height()





        x = (self.parent.winfo_screenwidth() // 2) - (width // 2)





        y = (self.parent.winfo_screenheight() // 2) - (height // 2)





        self.parent.geometry(f'+{x}+{y}')





        





    def _create_widgets(self):





        # Título





        title_label = tk.Label(





            self.parent,





            text="x:  Configuración Técnica",





            font=("Tahoma", 16, "bold"),





            fg=self.bbva_blue,





            bg=self.bbva_white





        )





        title_label.pack(pady=20)





        





        # Frame principal





        main_frame = tk.Frame(self.parent, bg=self.bbva_white, padx=20)





        main_frame.pack(fill=tk.BOTH, expand=True)





        





        # 1. URL Apps Script





        tk.Label(





            main_frame,





            text="URL del Web App (Apps Script):",





            font=("Tahoma", 10, "bold"),





            bg=self.bbva_white,





            fg=self.bbva_blue





        ).pack(anchor=tk.W, pady=(10, 5))





        





        self.webapp_url_var = tk.StringVar(value=self.config.get('apps_script_config', {}).get('web_app_url', ''))





        entry_webapp = tk.Entry(





            main_frame,





            textvariable=self.webapp_url_var,





            font=("Consolas", 9),





            relief=tk.FLAT,





            bd=1,





            bg="#F0F6FF"





        )





        entry_webapp.pack(fill=tk.X, ipady=5)





        





        # 2. Webhook URL





        tk.Label(





            main_frame,





            text="Webhook de Google Chat:",





            font=("Tahoma", 10, "bold"),





            bg=self.bbva_white,





            fg=self.bbva_blue





        ).pack(anchor=tk.W, pady=(20, 5))





        





        self.webhook_url_var = tk.StringVar(value=self.config.get('chat_webhook_config', {}).get('webhook_url', ''))





        entry_webhook = tk.Entry(





            main_frame,





            textvariable=self.webhook_url_var,





            font=("Consolas", 9),





            relief=tk.FLAT,





            bd=1,





            bg="#F0F6FF"





        )





        entry_webhook.pack(fill=tk.X, ipady=5)





        





        # Botones





        btn_frame = tk.Frame(self.parent, bg=self.bbva_white, pady=20)





        btn_frame.pack(side=tk.BOTTOM, fill=tk.X)





        





        tk.Button(





            btn_frame,





            text="Guardar Cambios",





            font=("Tahoma", 11, "bold"),





            bg=self.bbva_blue,





            fg=self.bbva_white,





            relief=tk.FLAT,





            command=self.save_config,





            width=20,





            cursor="hand2"





        ).pack(side=tk.RIGHT, padx=20)





        





        tk.Button(





            btn_frame,





            text="Cancelar",





            font=("Tahoma", 11),





            bg="#E9E9E9",





            fg="black",





            relief=tk.FLAT,





            command=self.parent.destroy,





            width=15,





            cursor="hand2"





        ).pack(side=tk.RIGHT, padx=5)











    def save_config(self):





        try:





            # Actualizar diccionario





            if 'apps_script_config' not in self.config:





                self.config['apps_script_config'] = {}





            if 'chat_webhook_config' not in self.config:





                self.config['chat_webhook_config'] = {}





                





            self.config['apps_script_config']['web_app_url'] = self.webapp_url_var.get().strip()





            self.config['chat_webhook_config']['webhook_url'] = self.webhook_url_var.get().strip()





            





            # Guardar a archivo





            config_path = get_relative_path('3. Configuracion/template_config.json')





            with open(config_path, 'w', encoding='utf-8') as f:





                json.dump(self.config, f, indent=2, ensure_ascii=False)





            





            messagebox.showinfo("Éxito", "Configuración tcnica actualizada correctamente")





            self.parent.destroy()





            





        except Exception as e:





            messagebox.showerror("Error", f"No se pudo guardar: {str(e)}")