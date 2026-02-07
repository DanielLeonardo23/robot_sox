#!/usr/bin/env python3

"""
AUTOR: Daniel Leonardo Escribas Alan
Código: P046235
File Management Window - Ventana de Gestión de Archivos

Interfaz gráfica para gestionar archivos automatizables mensuales
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import os

from gui.file_manager import FileManager
from gui.utils import get_relative_path


class FileManagementWindow:
    """Ventana de gestión de archivos automatizables"""
    
    def __init__(self, parent, config_path, main_gui=None):
        """
        Inicializar ventana
        
        Args:
            parent: Ventana padre
            config_path: Ruta al template_config.json
            main_gui: Instancia de BBVAAutomationGUI
        """
        self.parent = parent
        self.config_path = config_path
        self.main_gui = main_gui  # Referencia a GUI principal
        self.file_manager = FileManager(config_path, None)
        
        # Datos actuales
        self.current_tasks = []
        self.current_template = None
        self.current_year = datetime.now().year
        self.current_month = datetime.now().month
        
        # Control de verificación
        self.verification_paused = False
        self.verification_running = False
        
        # Crear ventana
        self.window = tk.Toplevel(parent)
        self.window.title("📁 Gestión de Archivos Automatizables")
        self.window.geometry("1200x700")
        self.window.configure(bg="white")
        
        self.create_widgets()
        
    def create_widgets(self):
        """Crear widgets de la interfaz"""
        
        # BBVA Colors (matching main window)
        self.bbva_blue = "#004481"
        self.bbva_white = "#FFFFFF"
        self.bbva_light_blue = "#1973B8"
        
        # Header Frame
        header_frame = tk.Frame(self.window, bg=self.bbva_blue, height=80)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="📁 Gestión de Archivos Automatizables",
            font=("Arial", 18, "bold"),
            fg=self.bbva_white,
            bg=self.bbva_blue
        )
        title_label.pack(pady=20)
        
        # Controls Frame
        controls_frame = tk.Frame(self.window, bg="white")
        controls_frame.pack(fill=tk.X, padx=20, pady=15)
        
        # Template selection
        tk.Label(controls_frame, text="Plantilla:", font=("Arial", 10), bg="white").grid(row=0, column=0, padx=5, sticky=tk.W)
        self.template_var = tk.StringVar()
        self.template_combo = ttk.Combobox(
            controls_frame,
            textvariable=self.template_var,
            state="readonly",
            width=25
        )
        self.template_combo['values'] = list(self.file_manager.config.get('templates', {}).keys())
        if self.template_combo['values']:
            self.template_combo.current(0)
        self.template_combo.grid(row=0, column=1, padx=5)
        
        # Month selection
        tk.Label(controls_frame, text="Mes:", font=("Arial", 10), bg="white").grid(row=0, column=2, padx=5, sticky=tk.W)
        self.month_var = tk.StringVar(value=f"{self.current_month:02d}")
        self.month_combo = ttk.Combobox(
            controls_frame,
            textvariable=self.month_var,
            state="readonly",
            width=5
        )
        self.month_combo['values'] = [f"{i:02d}" for i in range(1, 13)]
        self.month_combo.grid(row=0, column=3, padx=5)
        
        # Year selection
        tk.Label(controls_frame, text="Año:", font=("Arial", 10), bg="white").grid(row=0, column=4, padx=5, sticky=tk.W)
        self.year_var = tk.StringVar(value=str(self.current_year))
        self.year_entry = tk.Entry(controls_frame, textvariable=self.year_var, width=8)
        self.year_entry.grid(row=0, column=5, padx=5)
        
        # Load button
        btn_load = tk.Button(
            controls_frame,
            text="🔄 Cargar Archivos",
            command=self.load_files,
            bg=self.bbva_blue,
            fg=self.bbva_white,
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            padx=15,
            pady=5
        )
        btn_load.grid(row=0, column=6, padx=10)
        
        # Action Buttons Frame
        actions_frame = tk.Frame(self.window, bg="white")
        actions_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Primera fila de botones
        row1_frame = tk.Frame(actions_frame, bg="white")
        row1_frame.pack(fill=tk.X, pady=5)
        
        self.btn_verify_all = tk.Button(
            row1_frame,
            text="✓ Verificar Seleccionados",
            command=self.verify_all_files,
            bg="#28a745",
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            padx=15,
            pady=5
        )
        self.btn_verify_all.pack(side=tk.LEFT, padx=5)
        
        # Botón de pausa (inicialmente oculto)
        self.btn_pause = tk.Button(
            row1_frame,
            text="⏸️ Pausar",
            command=self.toggle_pause_verification,
            bg="#ffc107",
            fg="black",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            padx=15,
            pady=5
        )
        # No se muestra hasta que inicie la verificación
        
        # Botón de detener (inicialmente oculto)
        self.btn_stop = tk.Button(
            row1_frame,
            text="⏹️ Detener",
            command=self.stop_verification,
            bg="#dc3545",
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            padx=15,
            pady=5
        )
        # No se muestra hasta que inicie la verificación
        
        btn_save = tk.Button(
            row1_frame,
            text="💾 Guardar Correos",
            command=self.save_emails,
            bg=self.bbva_blue,
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            padx=15,
            pady=5
        )
        btn_save.pack(side=tk.LEFT, padx=5)
        
        btn_edit_template = tk.Button(
            row1_frame,
            text="✏️ Editar Plantilla",
            command=self.edit_email_template,
            bg=self.bbva_light_blue,
            fg=self.bbva_white,
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            padx=15,
            pady=5
        )
        btn_edit_template.pack(side=tk.LEFT, padx=5)
        
        # Segunda fila de botones - Selección masiva
        row2_frame = tk.Frame(actions_frame, bg="white")
        row2_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(row2_frame, text="Selección:", font=("Arial", 9, "bold"), bg="white").pack(side=tk.LEFT, padx=(0, 10))
        
        btn_select_all = tk.Button(
            row2_frame,
            text="☑ Todos",
            command=self.select_all,
            bg="#6c757d",
            fg="white",
            font=("Arial", 9),
            relief=tk.FLAT,
            padx=10,
            pady=3
        )
        btn_select_all.pack(side=tk.LEFT, padx=2)
        
        btn_deselect_all = tk.Button(
            row2_frame,
            text="☐ Ninguno",
            command=self.deselect_all,
            bg="#6c757d",
            fg="white",
            font=("Arial", 9),
            relief=tk.FLAT,
            padx=10,
            pady=3
        )
        btn_deselect_all.pack(side=tk.LEFT, padx=2)
        
        btn_select_missing = tk.Button(
            row2_frame,
            text="❌ Solo Faltantes",
            command=self.select_only_missing,
            bg="#dc3545",
            fg="white",
            font=("Arial", 9),
            relief=tk.FLAT,
            padx=10,
            pady=3
        )
        btn_select_missing.pack(side=tk.LEFT, padx=2)
        
        btn_invert_selection = tk.Button(
            row2_frame,
            text="🔄 Invertir",
            command=self.invert_selection,
            bg="#6c757d",
            fg="white",
            font=("Arial", 9),
            relief=tk.FLAT,
            padx=10,
            pady=3
        )
        btn_invert_selection.pack(side=tk.LEFT, padx=2)
        
        # Files TreeView Frame
        tree_frame = tk.Frame(self.window, bg="white")
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Scrollbars
        tree_scroll_y = tk.Scrollbar(tree_frame)
        tree_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        tree_scroll_x = tk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
        tree_scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        # TreeView
        self.files_tree = ttk.Treeview(
            tree_frame,
            columns=("select", "task", "path", "type", "status", "recipient", "cc"),
            show="headings",
            yscrollcommand=tree_scroll_y.set,
            xscrollcommand=tree_scroll_x.set
        )
        
        self.files_tree.heading("select", text="Sel")
        self.files_tree.heading("task", text="Tarea")
        self.files_tree.heading("path", text="Archivo/Carpeta")
        self.files_tree.heading("type", text="Tipo")
        self.files_tree.heading("status", text="Estado")
        self.files_tree.heading("recipient", text="Destinatario")
        self.files_tree.heading("cc", text="CC")
        
        self.files_tree.heading("cc", text="CC")
        
        self.files_tree.column("select", width=40, anchor=tk.CENTER)
        self.files_tree.column("task", width=150)
        self.files_tree.column("path", width=300)
        self.files_tree.column("type", width=80)
        self.files_tree.column("status", width=80, anchor=tk.CENTER)
        self.files_tree.column("recipient", width=200)
        self.files_tree.column("cc", width=200)
        
        self.files_tree.pack(fill=tk.BOTH, expand=True)
        
        tree_scroll_y.config(command=self.files_tree.yview)
        tree_scroll_x.config(command=self.files_tree.xview)
        
        # Bind events
        self.files_tree.bind('<Double-1>', self.on_item_double_click)
        self.files_tree.bind('<Button-1>', self.on_tree_click)
        
    def on_tree_click(self, event):
        """Manejar clic simple para checkboxes"""
        region = self.files_tree.identify("region", event.x, event.y)
        if region != "cell": return
        
        column = self.files_tree.identify_column(event.x)
        if column == "#1": # Columna Select
            item_id = self.files_tree.identify_row(event.y)
            if item_id:
                current_values = list(self.files_tree.item(item_id, "values"))
                # Toggle
                current_val = current_values[0]
                new_val = "☐" if current_val == "☑" else "☑"
                current_values[0] = new_val
                self.files_tree.item(item_id, values=current_values)
                return "break" # Evitar selección de fila al hacer clic en check
    
    def select_all(self):
        """Seleccionar todos los items"""
        for item in self.files_tree.get_children():
            values = list(self.files_tree.item(item, "values"))
            values[0] = "☑"
            self.files_tree.item(item, values=values)
    
    def deselect_all(self):
        """Deseleccionar todos los items"""
        for item in self.files_tree.get_children():
            values = list(self.files_tree.item(item, "values"))
            values[0] = "☐"
            self.files_tree.item(item, values=values)
    
    def select_only_missing(self):
        """Seleccionar solo los archivos faltantes (❌)"""
        for item in self.files_tree.get_children():
            values = list(self.files_tree.item(item, "values"))
            # Seleccionar solo si el estado es ❌ (índice 4)
            if values[4] == "❌":
                values[0] = "☑"
            else:
                values[0] = "☐"
            self.files_tree.item(item, values=values)
    
    def invert_selection(self):
        """Invertir la selección actual"""
        for item in self.files_tree.get_children():
            values = list(self.files_tree.item(item, "values"))
            values[0] = "☐" if values[0] == "☑" else "☑"
            self.files_tree.item(item, values=values)
    
    def toggle_pause_verification(self):
        """Pausar o reanudar la verificación"""
        self.verification_paused = not self.verification_paused
        
        if self.verification_paused:
            self.btn_pause.config(text="▶️ Continuar", bg="#28a745")
            print("⏸️ Verificación pausada por el usuario")
        else:
            self.btn_pause.config(text="⏸️ Pausar", bg="#ffc107")
            print("▶️ Verificación reanudada")
    
    def stop_verification(self):
        """Detener completamente la verificación"""
        if messagebox.askyesno("Confirmar", "¿Deseas detener la verificación?\n\nSe perderá el progreso de los archivos no verificados."):
            self.verification_running = False
            self.verification_paused = False
            print("⏹️ Usuario solicitó detener la verificación")
        
    def load_files(self):
        """Cargar archivos automatizables"""
        try:
            template_key = self.template_var.get()
            month = int(self.month_var.get())
            year = int(self.year_var.get())
            
            if not template_key:
                messagebox.showwarning("Aviso", "Por favor, selecciona una plantilla")
                return
            
            # Obtener tareas automatizables
            self.current_tasks = self.file_manager.get_automated_tasks(template_key, year, month)
            self.current_template = template_key
            self.current_year = year
            self.current_month = month
            
            # Cargar correos guardados
            saved_emails = self.file_manager.load_saved_emails(template_key)
            
            # Limpiar TreeView
            for item in self.files_tree.get_children():
                self.files_tree.delete(item)
            
            # Poblar TreeView
            for task in self.current_tasks:
                task_name = task['name']
                
                for path_info in task['expected_paths']:
                    path = path_info['path']
                    path_type = path_info['type']
                    
                    # Obtener correos guardados para esta tarea
                    saved_task_emails = saved_emails.get(task_name, {})
                    recipient = saved_task_emails.get('recipient', '')
                    cc = saved_task_emails.get('cc', '')
                    
                    # Insertar en TreeView
                    self.files_tree.insert('', 'end', values=(
                        "☑",
                        task_name,
                        path,
                        path_type,
                        "⏳",  # Pendiente de verificar
                        recipient,
                        cc
                    ))
            
            messagebox.showinfo("Éxito", f"Se cargaron {len(self.current_tasks)} tareas automatizables")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error cargando archivos: {e}")
    
    def verify_all_files(self):
        """Verificar existencia de todos los archivos"""
        if not self.current_tasks:
            messagebox.showwarning("Aviso", "Primero carga los archivos")
            return
        
        # [NUEVO] Asegurar visibilidad (Topmost temporalmente)
        self.window.lift()
        self.window.attributes('-topmost', True)
        self.window.focus_force()
        
        # DIAGNÓSTICO EXTENSIVO
        print("\n" + "="*80)
        print("🔍 DIAGNÓSTICO: verify_all_files iniciado")
        print("="*80)
        
        # Obtener robot de la GUI principal dinámicamente
        robot = self.main_gui.robot if self.main_gui else None
        
        print(f"📊 self.main_gui = {self.main_gui}")
        print(f"📊 robot (de main_gui) = {robot}")
        print(f"📊 type(robot) = {type(robot)}")
        
        # USAR LA MISMA LÓGICA QUE EL BOTÓN DE AUTOMATIZACIÓN
        from web_screenshot_robot import WebScreenshotRobot
        from gui.utils import get_relative_path
        
        config_path = get_relative_path("3. Configuracion/template_config.json")
        
        if not robot:
            print("🔧 Robot es None. Inicializando robot...")
            try:
                robot = WebScreenshotRobot(config_path)
                # Actualizar en main_gui
                if self.main_gui:
                    self.main_gui.robot = robot
                    print("✅ Robot creado y asignado a main_gui")
            except Exception as e:
                print(f"❌ Error creando robot: {e}")
                messagebox.showerror("Error", f"No se pudo inicializar el robot.\n\nError: {e}")
                return
        else:
            print("✅ Robot ya existe, recargando configuración...")
            robot.load_config(config_path)
            robot.setup_integrations()
        
        # Verificar/configurar driver
        print(f"📊 hasattr(robot, 'driver') = {hasattr(robot, 'driver')}")
        if hasattr(robot, 'driver'):
            print(f"📊 robot.driver = {robot.driver}")
        
        if not hasattr(robot, 'driver') or not robot.driver:
            # Obtener modo visible de la GUI principal
            is_headless = True  # Por defecto headless
            if self.main_gui and hasattr(self.main_gui, 'visible_mode_var'):
                is_headless = not self.main_gui.visible_mode_var.get()
            
            mode_text = "visible" if not is_headless else "headless (oculto)"
            print(f"🔧 Driver no existe. Configurando driver en modo {mode_text}...")
            try:
                robot._setup_driver(headless=is_headless)
                print("✅ Driver configurado exitosamente")
            except Exception as e:
                print(f"❌ Error configurando driver: {e}")
                messagebox.showerror("Error", f"No se pudo abrir el navegador.\n\nError: {e}\n\nHaz clic en '🔐 Iniciar Sesión' primero.")
                return
        
        print("✅ Verificación de robot y driver completada exitosamente")
        
        # Actualizar robot en file_manager
        self.file_manager.robot = robot
        print(f"✅ Robot asignado a file_manager")
        print("="*80 + "\n")
        
        try:
            # Marcar que la verificación está en curso
            self.verification_running = True
            self.verification_paused = False
            
            # Mostrar botones de pausa y detener
            self.btn_pause.pack(side=tk.LEFT, padx=5, after=self.btn_verify_all)
            self.btn_pause.config(text="⏸️ Pausar", bg="#ffc107")
            self.btn_stop.pack(side=tk.LEFT, padx=5, after=self.btn_pause)
            
            # Deshabilitar botón de verificar
            self.btn_verify_all.config(state=tk.DISABLED)
            
            total = len(self.files_tree.get_children())
            verified = 0
            selected_count = sum(1 for item in self.files_tree.get_children() 
                               if self.files_tree.item(item)['values'][0] == "☑")
            
            print(f"📊 Total de archivos: {total}")
            print(f"📊 Archivos seleccionados: {selected_count}")
            
            for item in self.files_tree.get_children():
                # Verificar si se pausó o detuvo
                while self.verification_paused and self.verification_running:
                    self.window.update()
                    time.sleep(0.1)
                
                # Si se detuvo completamente, salir
                if not self.verification_running:
                    print("⏹️ Verificación detenida por el usuario")
                    messagebox.showinfo("Detenido", f"Verificación detenida. Se verificaron {verified} de {selected_count} archivos seleccionados.")
                    return
                
                values = list(self.files_tree.item(item)['values'])
                
                # [NUEVO] Verificar si está seleccionado
                if values[0] != "☑":
                    continue
                    
                task_name = values[1]
                path = values[2]
                
                # Encontrar la tarea correspondiente
                task = next((t for t in self.current_tasks if t['name'] == task_name), None)
                if not task:
                    continue
                
                # CONSTRUIR URL DINÁMICA NAVEGANDO POR LOS PASOS
                # Usar la misma lógica que cuando ejecuta la automatización
                base_url = task['url']
                dynamic_path_steps = task.get('dynamic_path_steps', [])
                
                print(f"\n🔍 Verificando: {task_name} - {path}")
                print(f"   URL base: {base_url}")
                print(f"   Pasos dinámicos: {len(dynamic_path_steps)}")
                
                # Verificar usando navegación por pasos (como en la automatización)
                result = self.file_manager.verify_file_with_navigation(
                    base_url, 
                    path, 
                    dynamic_path_steps,
                    self.current_year,
                    self.current_month
                )
                
                # Actualizar estado (índice 4 ahora por columna extra)
                if result['success'] and result['exists']:
                    values[4] = "✅"
                    print(f"   ✅ Encontrado")
                else:
                    values[4] = "❌"
                    print(f"   ❌ No encontrado: {result.get('message', 'Error')}")
                
                self.files_tree.item(item, values=values)
                verified += 1
                
                # Actualizar UI
                self.window.update()
            
            
            messagebox.showinfo("Éxito", f"Se verificaron {verified} de {selected_count} archivos seleccionados")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error verificando archivos: {e}")
        finally:
            # Marcar que la verificación terminó
            self.verification_running = False
            
            # Ocultar botones de pausa y detener
            self.btn_pause.pack_forget()
            self.btn_stop.pack_forget()
            
            # Rehabilitar botón de verificar
            self.btn_verify_all.config(state=tk.NORMAL)
            
            # Restaurar estado normal
            self.window.attributes('-topmost', False)
    
    def send_all_emails(self):
        """Enviar correos para todos los archivos faltantes"""
        if not self.current_tasks:
            messagebox.showwarning("Aviso", "Primero carga los archivos")
            return
        
        try:
            sent = 0
            errors = []
            
            for item in self.files_tree.get_children():
                values = self.files_tree.item(item)['values']
                
                # [NUEVO] Verificar selección
                if values[0] != "☑":
                    continue
                    
                task_name = values[1]
                path = values[2]
                status = values[4]
                recipient = values[5]
                cc = values[6]
                
                # Solo enviar para archivos faltantes (❌)
                if status != "❌":
                    continue
                
                # Verificar que haya destinatario
                if not recipient:
                    errors.append(f"{task_name}: Sin destinatario")
                    continue
                
                # Enviar correo
                result = self.file_manager.send_reminder_email(
                    task_name=task_name,
                    file_path=path,
                    recipient=recipient,
                    cc=cc if cc else None
                )
                
                if result['success']:
                    sent += 1
                else:
                    errors.append(f"{task_name}: {result.get('message', 'Error desconocido')}")
            
            # Mostrar resultado
            if sent > 0:
                msg = f"Se enviaron {sent} correos exitosamente"
                if errors:
                    msg += f"\n\nErrores:\n" + "\n".join(errors[:5])
                messagebox.showinfo("Resultado", msg)
            else:
                if errors:
                    messagebox.showerror("Error", "No se enviaron correos:\n" + "\n".join(errors[:5]))
                else:
                    messagebox.showinfo("Info", "No hay archivos faltantes para enviar correos")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error enviando correos: {e}")
    
    def save_emails(self):
        """Guardar configuración de correos"""
        try:
            if not self.current_template:
                messagebox.showwarning("Aviso", "Primero carga los archivos")
                return
            
            # Recopilar correos del TreeView
            emails_data = {}
            
            for item in self.files_tree.get_children():
                values = self.files_tree.item(item)['values']
                task_name = values[1]
                recipient = values[5]
                cc = values[6]
                
                if task_name not in emails_data:
                    emails_data[task_name] = {
                        'recipient': recipient,
                        'cc': cc
                    }
            
            # Guardar
            if self.file_manager.save_emails(self.current_template, emails_data):
                messagebox.showinfo("Éxito", "Correos guardados correctamente")
            else:
                messagebox.showerror("Error", "Error guardando correos")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error: {e}")
    
    def on_item_double_click(self, event):
        """Manejar doble clic en item para editar correos"""
        selection = self.files_tree.selection()
        if not selection:
            return
        
        item = selection[0]
        values = list(self.files_tree.item(item)['values'])
        task_name = values[1]
        
        # Crear ventana de edición mejorada
        edit_window = tk.Toplevel(self.window)
        edit_window.title(f"Editar Correos - {task_name}")
        edit_window.geometry("500x250")
        edit_window.configure(bg="white")
        edit_window.resizable(False, False)
        
        # Centrar ventana
        edit_window.transient(self.window)
        
        # Header
        header = tk.Frame(edit_window, bg=self.bbva_blue, height=50)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text=f"✉️ Configurar Correos - {task_name}",
            font=("Arial", 12, "bold"),
            fg=self.bbva_white,
            bg=self.bbva_blue
        ).pack(pady=12)
        
        # Content
        content = tk.Frame(edit_window, bg="white", padx=20, pady=20)
        content.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(content, text="Destinatario:", font=("Arial", 10, "bold"), bg="white").grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        recipient_entry = tk.Entry(content, width=40, font=("Arial", 10))
        recipient_entry.insert(0, values[5])
        recipient_entry.grid(row=0, column=1, padx=10, pady=10)
        
        tk.Label(content, text="CC (Copia):", font=("Arial", 10, "bold"), bg="white").grid(row=1, column=0, padx=10, pady=10, sticky=tk.W)
        cc_entry = tk.Entry(content, width=40, font=("Arial", 10))
        cc_entry.insert(0, values[6])
        cc_entry.grid(row=1, column=1, padx=10, pady=10)
        
        def save_changes():
            values[5] = recipient_entry.get()
            values[6] = cc_entry.get()
            self.files_tree.item(item, values=values)
            edit_window.destroy()
        
        # Buttons frame
        buttons_frame = tk.Frame(content, bg="white")
        buttons_frame.grid(row=2, column=0, columnspan=2, pady=20)
        
        btn_save = tk.Button(
            buttons_frame,
            text="💾 Guardar",
            command=save_changes,
            bg=self.bbva_blue,
            fg=self.bbva_white,
            font=("Arial", 10, "bold"),
            padx=20,
            pady=5
        )
        btn_save.pack(side=tk.LEFT, padx=5)
        
        btn_cancel = tk.Button(
            buttons_frame,
            text="❌ Cancelar",
            command=edit_window.destroy,
            bg="#dc3545",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=5
        )
        btn_cancel.pack(side=tk.LEFT, padx=5)
        
        btn_send = tk.Button(
            buttons_frame,
            text="📧 Enviar Correo",
            command=lambda: self.send_individual_email(item, task_name, values, edit_window),
            bg="#28a745",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=5
        )
        btn_send.pack(side=tk.LEFT, padx=5)
    
    def send_individual_email(self, tree_item, task_name, values, edit_window):
        """Enviar correo individual para un archivo"""
        print("\n" + "="*80)
        print("📧 DIAGNÓSTICO: send_individual_email iniciado")
        print("="*80)
        
        try:
            # Obtener valores actualizados de los campos de entrada
            # IMPORTANTE: Los valores en 'values' son los ANTIGUOS del TreeView
            # Necesitamos obtener los valores ACTUALES de los Entry widgets
            
            print(f"📊 task_name = {task_name}")
            print(f"📊 values (antiguos) = {values}")
            
            # Buscar los Entry widgets en edit_window para obtener valores actuales
            recipient = None
            cc = None
            
            for widget in edit_window.winfo_children():
                if isinstance(widget, tk.Frame):
                    for child in widget.winfo_children():
                        if isinstance(child, tk.Entry):
                            # Primer Entry es destinatario, segundo es CC
                            if recipient is None:
                                recipient = child.get()
                                print(f"✅ Destinatario obtenido del Entry: {recipient}")
                            elif cc is None:
                                cc = child.get()
                                print(f"✅ CC obtenido del Entry: {cc}")
            
            # Si no se encontraron los Entry, usar valores antiguos
            if recipient is None:
                recipient = values[5]
                print(f"⚠️ Usando destinatario de values: {recipient}")
            if cc is None:
                cc = values[6]
                print(f"⚠️ Usando CC de values: {cc}")
            
            path = values[2]
            status = values[4]
            
            print(f"📊 path = {path}")
            print(f"📊 status = {status}")
            print(f"📊 recipient = {recipient}")
            print(f"📊 cc = {cc}")
            
            # Primero ACTUALIZAR el TreeView con los nuevos valores
            values[5] = recipient
            values[6] = cc
            self.files_tree.item(tree_item, values=values)
            print("✅ TreeView actualizado con nuevos valores")
            
            # Verificar que haya destinatario
            if not recipient:
                print("❌ ERROR: No hay destinatario")
                messagebox.showwarning("Aviso", "Por favor, ingresa un destinatario primero")
                return
            
            # Verificar si el archivo está faltante
            if status != "❌":
                print(f"⚠️ Archivo no está marcado como faltante (status={status})")
                if not messagebox.askyesno("Confirmar", "El archivo no está marcado como faltante. ¿Enviar correo de todas formas?"):
                    print("❌ Usuario canceló el envío")
                    return
            
            print("📧 Llamando a file_manager.send_reminder_email...")
            
            # DIAGNÓSTICO EXTENSIVO DEL ESTADO
            print("\n" + "-"*80)
            print("🔍 DIAGNÓSTICO DETALLADO DEL ROBOT")
            print("-"*80)
            print(f"📊 self.main_gui = {self.main_gui}")
            print(f"📊 type(self.main_gui) = {type(self.main_gui)}")
            
            if self.main_gui:
                print(f"📊 self.main_gui.robot = {self.main_gui.robot}")
                print(f"📊 type(self.main_gui.robot) = {type(self.main_gui.robot)}")
            
            # OBTENER O CREAR ROBOT (IGUAL QUE verify_all_files)
            robot = self.main_gui.robot if self.main_gui else None
            
            if not robot:
                print("🔧 Robot es None. Inicializando robot automáticamente...")
                
                from web_screenshot_robot import WebScreenshotRobot
                from gui.utils import get_relative_path
                
                config_path = get_relative_path("3. Configuracion/template_config.json")
                
                try:
                    robot = WebScreenshotRobot(config_path)
                    # Actualizar en main_gui
                    if self.main_gui:
                        self.main_gui.robot = robot
                        print("✅ Robot creado y asignado a main_gui")
                except Exception as e:
                    print(f"❌ Error creando robot: {e}")
                    messagebox.showerror("Error", f"No se pudo inicializar el robot.\n\nError: {e}")
                    return
            else:
                print("✅ Robot ya existe, recargando configuración...")
                from gui.utils import get_relative_path
                config_path = get_relative_path("3. Configuracion/template_config.json")
                robot.load_config(config_path)
                robot.setup_integrations()
            
            # Verificar/configurar driver
            print(f"📊 hasattr(robot, 'driver') = {hasattr(robot, 'driver')}")
            if hasattr(robot, 'driver'):
                print(f"📊 robot.driver = {robot.driver}")
            
            if not hasattr(robot, 'driver') or not robot.driver:
                # Obtener modo visible de la GUI principal
                is_headless = True  # Por defecto headless
                if self.main_gui and hasattr(self.main_gui, 'visible_mode_var'):
                    is_headless = not self.main_gui.visible_mode_var.get()
                
                mode_text = "visible" if not is_headless else "headless (oculto)"
                print(f"🔧 Driver no existe. Configurando driver en modo {mode_text}...")
                try:
                    robot._setup_driver(headless=is_headless)
                    print("✅ Driver configurado exitosamente")
                except Exception as e:
                    error_msg = str(e)
                    print(f"❌ Error configurando driver: {error_msg}")
                    
                    # Si es error de "Cannot redefine property: webdriver", dar instrucciones específicas
                    if "Cannot redefine property" in error_msg or "webdriver" in error_msg.lower():
                        print("\n" + "="*80)
                        print("⚠️ ERROR: Chrome ya está en uso o hay un conflicto")
                        print("="*80)
                        print("\nSOLUCIÓN:")
                        print("1. Cierra TODOS los Chrome abiertos")
                        print("2. Abre el Administrador de Tareas (Ctrl+Shift+Esc)")
                        print("3. Busca 'chrome.exe' y 'chromedriver.exe'")
                        print("4. Finaliza todos esos procesos")
                        print("5. Vuelve a intentar")
                        print("="*80 + "\n")
                        
                        messagebox.showerror(
                            "Error de Chrome",
                            "Chrome ya está en uso o hay un conflicto.\n\n"
                            "SOLUCIÓN:\n"
                            "1. Cierra TODOS los Chrome abiertos\n"
                            "2. Abre Administrador de Tareas (Ctrl+Shift+Esc)\n"
                            "3. Finaliza procesos 'chrome.exe' y 'chromedriver.exe'\n"
                            "4. Vuelve a intentar\n\n"
                            "O simplemente reinicia la aplicación."
                        )
                    else:
                        messagebox.showerror("Error", f"No se pudo abrir el navegador.\n\nError: {e}")
                    return
            
            print("✅ Verificación de robot y driver completada exitosamente")
            
            # Actualizar robot en file_manager
            self.file_manager.robot = robot
            print(f"✅ Robot asignado a file_manager: {self.file_manager.robot}")
            print("-"*80 + "\n")
            
            # Enviar correo
            result = self.file_manager.send_reminder_email(
                task_name=task_name,
                file_path=path,
                recipient=recipient,
                cc=cc if cc else None
            )
            
            print(f"📊 Resultado del envío: {result}")
            print("="*80 + "\n")
            
            if result['success']:
                messagebox.showinfo("Éxito", f"Correo enviado a {recipient}")
                edit_window.destroy()
            else:
                messagebox.showerror("Error", f"Error enviando correo: {result.get('message', 'Error desconocido')}")
                
        except Exception as e:
            print(f"❌ EXCEPCIÓN en send_individual_email: {e}")
            print("="*80 + "\n")
            messagebox.showerror("Error", f"Error: {e}")
    
    def edit_email_template(self):
        """Editar plantilla de correo"""
        # Cargar plantilla actual
        template = self.file_manager.get_email_template()
        
        # Crear ventana de edición
        template_window = tk.Toplevel(self.window)
        template_window.title("Editar Plantilla de Correo")
        template_window.geometry("600x500")
        template_window.configure(bg="white")
        
        # Header
        header = tk.Frame(template_window, bg=self.bbva_blue, height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="✏️ Editar Plantilla de Correo",
            font=("Arial", 14, "bold"),
            fg=self.bbva_white,
            bg=self.bbva_blue
        ).pack(pady=15)
        
        # Content
        content = tk.Frame(template_window, bg="white", padx=20, pady=20)
        content.pack(fill=tk.BOTH, expand=True)
        
        # Asunto
        tk.Label(content, text="Asunto:", font=("Arial", 10, "bold"), bg="white").pack(anchor=tk.W)
        tk.Label(
            content,
            text="Variables: {task_name}",
            font=("Arial", 8),
            fg="gray",
            bg="white"
        ).pack(anchor=tk.W)
        
        subject_entry = tk.Entry(content, width=70, font=("Arial", 10))
        subject_entry.insert(0, template['subject'])
        subject_entry.pack(pady=(5, 15), fill=tk.X)
        
        # Mensaje
        tk.Label(content, text="Mensaje:", font=("Arial", 10, "bold"), bg="white").pack(anchor=tk.W)
        tk.Label(
            content,
            text="Variables: {task_name}, {file_path}",
            font=("Arial", 8),
            fg="gray",
            bg="white"
        ).pack(anchor=tk.W)
        
        message_text = tk.Text(content, width=70, height=15, font=("Arial", 10))
        message_text.insert("1.0", template['message'])
        message_text.pack(pady=(5, 15), fill=tk.BOTH, expand=True)
        
        # Botones
        buttons_frame = tk.Frame(content, bg="white")
        buttons_frame.pack(fill=tk.X)
        
        def save_template():
            new_template = {
                'subject': subject_entry.get(),
                'message': message_text.get("1.0", tk.END).strip()
            }
            
            if self.file_manager.save_email_template(new_template):
                messagebox.showinfo("Éxito", "Plantilla guardada correctamente")
                template_window.destroy()
            else:
                messagebox.showerror("Error", "Error guardando plantilla")
        
        def reset_template():
            if messagebox.askyesno("Confirmar", "¿Restaurar plantilla por defecto?"):
                default = self.file_manager.get_email_template()
                subject_entry.delete(0, tk.END)
                subject_entry.insert(0, default['subject'])
                message_text.delete("1.0", tk.END)
                message_text.insert("1.0", default['message'])
        
        btn_save = tk.Button(
            buttons_frame,
            text="💾 Guardar",
            command=save_template,
            bg="#28a745",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=5
        )
        btn_save.pack(side=tk.LEFT, padx=5)
        
        btn_reset = tk.Button(
            buttons_frame,
            text="🔄 Restaurar",
            command=reset_template,
            bg="#ffc107",
            fg="black",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=5
        )
        btn_reset.pack(side=tk.LEFT, padx=5)
        
        btn_cancel = tk.Button(
            buttons_frame,
            text="❌ Cancelar",
            command=template_window.destroy,
            bg="#dc3545",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=5
        )
        btn_cancel.pack(side=tk.LEFT, padx=5)


def open_file_management_window(parent, config_path, robot=None):
    """
    Abrir ventana de gestión de archivos
    
    Args:
        parent: Ventana padre
        config_path: Ruta al template_config.json
        robot: Instancia de WebScreenshotRobot
    """
    FileManagementWindow(parent, config_path, robot)
