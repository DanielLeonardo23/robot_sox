    def open_dynamic_task_creator(self):
        """
        Abrir ventana para crear tareas dinámicas mensuales
        Permite configurar URLs que se actualizan automáticamente mes a mes
        """
        window = tk.Toplevel(self.root)
        window.title("🔄 Crear Tarea Dinámica Mensual - BBVA Automatización")
        window.geometry("800x700")
        window.configure(bg="white")
        window.resizable(False, False)
        
        # Centrar ventana
        window.transient(self.root)
        window.grab_set()
        
        # Frame principal con scroll
        main_frame = tk.Frame(window, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Título
        title_label = tk.Label(
            main_frame,
            text="🔄 Configurar Tarea Dinámica Mensual",
            font=("Tahoma", 16, "bold"),
            fg=self.bbva_blue,
            bg="white"
        )
        title_label.pack(pady=(0, 10))
        
        # Descripción
        desc_label = tk.Label(
            main_frame,
            text="Crea tareas con URLs que se actualizan automáticamente cada mes",
            font=("Tahoma", 10),
            fg=self.bbva_gray,
            bg="white"
        )
        desc_label.pack(pady=(0, 20))
        
        # Separador
        separator = tk.Frame(main_frame, height=2, bg=self.bbva_blue)
        separator.pack(fill=tk.X, pady=(0, 20))
        
        # Sección 1: Información básica
        info_frame = tk.LabelFrame(
            main_frame,
            text="📋 Información Básica",
            font=("Tahoma", 11, "bold"),
            fg=self.bbva_blue,
            bg="white",
            padx=15,
            pady=15
        )
        info_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Nombre de la tarea
        tk.Label(info_frame, text="Nombre de la tarea:", font=("Tahoma", 10), bg="white").grid(row=0, column=0, sticky="w", pady=5)
        task_name_var = tk.StringVar()
        task_name_entry = tk.Entry(info_frame, textvariable=task_name_var, font=("Tahoma", 10), width=40)
        task_name_entry.grid(row=0, column=1, sticky="ew", pady=5, padx=(10, 0))
        
        # Descripción
        tk.Label(info_frame, text="Descripción:", font=("Tahoma", 10), bg="white").grid(row=1, column=0, sticky="w", pady=5)
        desc_var = tk.StringVar()
        desc_entry = tk.Entry(info_frame, textvariable=desc_var, font=("Tahoma", 10), width=40)
        desc_entry.grid(row=1, column=1, sticky="ew", pady=5, padx=(10, 0))
        
        info_frame.columnconfigure(1, weight=1)
        
        # Sección 2: Patrón de URL
        pattern_frame = tk.LabelFrame(
            main_frame,
            text="🔗 Patrón de URL Dinámica",
            font=("Tahoma", 11, "bold"),
            fg=self.bbva_blue,
            bg="white",
            padx=15,
            pady=15
        )
        pattern_frame.pack(fill=tk.X, pady=(0, 15))
        
        # URL base
        tk.Label(pattern_frame, text="URL Base:", font=("Tahoma", 10), bg="white").grid(row=0, column=0, sticky="w", pady=5)
        base_url_var = tk.StringVar(value="https://drive.google.com/drive/folders")
        base_url_entry = tk.Entry(pattern_frame, textvariable=base_url_var, font=("Tahoma", 10), width=50)
        base_url_entry.grid(row=0, column=1, sticky="ew", pady=5, padx=(10, 0))
        
        # Patrón de ruta
        tk.Label(pattern_frame, text="Patrón de Ruta:", font=("Tahoma", 10), bg="white").grid(row=1, column=0, sticky="w", pady=5)
        path_pattern_var = tk.StringVar(value="Reportes {YEAR}/{MONTH_NAME}/Balance_{MONTH_NAME}.xlsx")
        path_pattern_entry = tk.Entry(pattern_frame, textvariable=path_pattern_var, font=("Tahoma", 10), width=50)
        path_pattern_entry.grid(row=1, column=1, sticky="ew", pady=5, padx=(10, 0))
        
        pattern_frame.columnconfigure(1, weight=1)
        
        # Sección 3: Placeholders disponibles
        placeholders_frame = tk.LabelFrame(
            main_frame,
            text="🔤 Placeholders Disponibles",
            font=("Tahoma", 11, "bold"),
            fg=self.bbva_blue,
            bg="white",
            padx=15,
            pady=15
        )
        placeholders_frame.pack(fill=tk.X, pady=(0, 15))
        
        placeholders_text = """• {MONTH_NAME}  → Enero, Febrero, Marzo...
• {MONTH_NUM}   → 01, 02, 03...
• {MONTH_SHORT} → Ene, Feb, Mar...
• {YEAR}        → 2025
• {YEAR_SHORT}  → 25"""
        
        tk.Label(
            placeholders_frame,
            text=placeholders_text,
            font=("Courier", 9),
            fg=self.bbva_gray,
            bg="white",
            justify=tk.LEFT
        ).pack(anchor="w")
        
        # Sección 4: Vista previa
        preview_frame = tk.LabelFrame(
            main_frame,
            text="👁️ Vista Previa (Enero 2025)",
            font=("Tahoma", 11, "bold"),
            fg=self.bbva_blue,
            bg="white",
            padx=15,
            pady=15
        )
        preview_frame.pack(fill=tk.X, pady=(0, 15))
        
        preview_label = tk.Label(
            preview_frame,
            text="",
            font=("Tahoma", 9),
            fg="#28a745",
            bg="white",
            wraplength=700,
            justify=tk.LEFT
        )
        preview_label.pack(anchor="w")
        
        def update_preview(*args):
            """Actualizar vista previa en tiempo real"""
            try:
                base = base_url_var.get()
                pattern = path_pattern_var.get()
                
                # Reemplazar placeholders para Enero 2025
                preview = pattern.replace("{MONTH_NAME}", "Enero")
                preview = preview.replace("{MONTH_NUM}", "01")
                preview = preview.replace("{MONTH_SHORT}", "Ene")
                preview = preview.replace("{YEAR}", "2025")
                preview = preview.replace("{YEAR_SHORT}", "25")
                
                full_url = f"{base}/{preview}"
                preview_label.config(text=f"✅ {full_url}")
            except:
                preview_label.config(text="⚠️ Error en el patrón")
        
        # Actualizar preview en tiempo real
        base_url_var.trace("w", update_preview)
        path_pattern_var.trace("w", update_preview)
        update_preview()
        
        # Botones de acción
        buttons_frame = tk.Frame(main_frame, bg="white")
        buttons_frame.pack(fill=tk.X, pady=(10, 0))
        
        def save_dynamic_task():
            """Guardar tarea dinámica en configuración"""
            task_name = task_name_var.get().strip()
            description = desc_var.get().strip()
            base_url = base_url_var.get().strip()
            path_pattern = path_pattern_var.get().strip()
            
            if not task_name or not path_pattern:
                messagebox.showerror("Error", "El nombre y el patrón de ruta son obligatorios")
                return
            
            # Crear configuración
            task_config = {
                "template": "checklist_ipe_ird",
                "sheet": "1.1",
                "position": task_name.replace(" ", "_"),
                "is_dynamic": True,
                "description": description,
                "url_pattern": {
                    "base_url": base_url,
                    "path_template": path_pattern
                }
            }
            
            # Guardar en archivo de ejemplo
            try:
                import json
                example_file = "dynamic_tasks_example.json"
                
                # Leer configuración existente o crear nueva
                try:
                    with open(example_file, 'r', encoding='utf-8') as f:
                        config = json.load(f)
                except:
                    config = {"url_mappings": {}, "examples": {}}
                
                # Agregar nueva tarea
                task_id = f"DYNAMIC_{task_name.upper().replace(' ', '_')}"
                config["url_mappings"][task_id] = task_config
                
                # Guardar
                with open(example_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=2, ensure_ascii=False)
                
                messagebox.showinfo(
                    "Éxito",
                    f"✅ Tarea dinámica '{task_name}' guardada exitosamente!\n\n"
                    f"📝 Configuración guardada en: {example_file}\n\n"
                    f"💡 Para usarla:\n"
                    f"1. Copia la configuración a template_config.json\n"
                    f"2. Agrega el ID de la tarea a la lista de URLs\n"
                    f"3. Ejecuta el robot normalmente"
                )
                
                window.destroy()
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al guardar: {str(e)}")
        
        save_btn = tk.Button(
            buttons_frame,
            text="💾 Guardar Tarea",
            font=("Tahoma", 11, "bold"),
            bg="#28a745",
            fg="white",
            command=save_dynamic_task,
            width=20,
            height=2
        )
        save_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        cancel_btn = tk.Button(
            buttons_frame,
            text="❌ Cancelar",
            font=("Tahoma", 11, "bold"),
            bg=self.bbva_gray,
            fg="white",
            command=window.destroy,
            width=20,
            height=2
        )
        cancel_btn.pack(side=tk.LEFT)
