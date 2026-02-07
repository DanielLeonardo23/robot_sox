#!/usr/bin/env python3

"""
File Manager - Gestión de Archivos Automatizables

Módulo para gestionar archivos automatizables mensuales:
- Lee tareas con is_dynamic=true del JSON
- Verifica presencia de archivos en Google Drive
- Gestiona correos de recordatorio
"""

import json
import os
import time
from datetime import datetime
from gui.utils import get_relative_path


class FileManager:
    """Gestor de archivos automatizables"""
    
    def __init__(self, config_path, robot=None):
        """
        Inicializar gestor de archivos
        
        Args:
            config_path: Ruta al archivo template_config.json
            robot: Instancia de WebScreenshotRobot (opcional)
        """
        self.config_path = config_path
        self.robot = robot
        self.config = self._load_config()
        self.emails_file = get_relative_path("3. Configuracion/saved_emails.json")
        
    def _load_config(self):
        """Cargar configuración desde JSON"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error cargando configuración: {e}")
            return {}
    
    def get_automated_tasks(self, template_key, year, month):
        """
        Obtener tareas automatizables para un template y mes específico
        
        Args:
            template_key: Clave del template (ej: 'checklist_ipe_ird')
            year: Año (ej: 2026)
            month: Mes (1-12)
            
        Returns:
            Lista de diccionarios con información de tareas automatizables
        """
        automated_tasks = []
        
        if template_key not in self.config.get('templates', {}):
            return automated_tasks
        
        template = self.config['templates'][template_key]
        
        # Iterar por todas las hojas
        for sheet_name, sheet_data in template.get('sheets', {}).items():
            # Iterar por todas las posiciones de imagen
            for task_name, task_data in sheet_data.get('image_positions', {}).items():
                # Solo incluir tareas dinámicas
                if task_data.get('is_dynamic', False):
                    task_info = {
                        'name': task_name,
                        'sheet': sheet_name,
                        'url': task_data.get('url', ''),
                        'dynamic_path_steps': task_data.get('dynamic_path_steps', []),
                        'expected_paths': self.build_expected_paths(task_data, year, month)
                    }
                    automated_tasks.append(task_info)
        
        return automated_tasks
    
    def build_expected_paths(self, task_data, year, month):
        """
        Construir rutas esperadas según dynamic_path_steps
        
        Args:
            task_data: Datos de la tarea
            year: Año
            month: Mes
            
        Returns:
            Lista de rutas esperadas
        """
        paths = []
        dynamic_path_steps = task_data.get('dynamic_path_steps', [])
        
        if not dynamic_path_steps:
            return paths
        
        # Formatear mes y año
        mm = f"{month:02d}"
        yyyy = str(year)
        
        # Nombres de meses en español (en minúsculas para procesamiento)
        month_names = {
            1: "enero", 2: "febrero", 3: "marzo", 4: "abril",
            5: "mayo", 6: "junio", 7: "julio", 8: "agosto",
            9: "septiembre", 10: "octubre", 11: "noviembre", 12: "diciembre"
        }
        mmmm_upper = month_names[month].upper()  # MARZO (todo mayúsculas)
        mmmm_title = month_names[month].capitalize()  # Marzo (primera mayúscula, resto minúsculas)
        
        current_path = ""
        
        for step in dynamic_path_steps:
            step_type = step.get('type', 'folder')  # 'folder' o 'file'
            mode = step.get('mode', 'fixed')  # 'fixed' o 'dynamic'
            
            # Migrar 'value' antiguo a 'text' + 'text_position' si es necesario
            if 'value' in step and 'text_position' not in step:
                old_value = step.get('value', '')
                if old_value:
                    step['text'] = old_value
                    step['text_position'] = 'prefix'
                else:
                    step['text'] = ''
                    step['text_position'] = 'none'
            
            text = step.get('text', '')
            text_position = step.get('text_position', 'none')
            format_str = step.get('format', '')
            
            # Aplicar formato si es dinámico
            if mode == 'dynamic' and format_str:
                # Reemplazar tokens de formato
                formatted_value = format_str
                formatted_value = formatted_value.replace('{MM}', mm)
                formatted_value = formatted_value.replace('{YYYY}', yyyy)
                formatted_value = formatted_value.replace('{MMMM}', mmmm_upper)  # MARZO
                formatted_value = formatted_value.replace('{Mmmm}', mmmm_title)  # Marzo
                
                # Obtener separador
                use_separator = step.get('use_separator', True)
                separator = "_" if use_separator else ""
                
                # Aplicar posición del texto
                if text_position == 'prefix' and text:
                    step_name = f"{text}{separator}{formatted_value}"
                elif text_position == 'suffix' and text:
                    step_name = f"{formatted_value}{separator}{text}"
                else:
                    step_name = formatted_value
            else:
                step_name = text if text else step.get('value', '')
            
            # Construir ruta
            if current_path:
                current_path = f"{current_path}/{step_name}"
            else:
                current_path = step_name
            
            paths.append({
                'path': current_path,
                'type': step_type,
                'name': step_name
            })
        
        return paths
    
    def load_saved_emails(self, template_key=None):
        """
        Cargar correos guardados
        
        Args:
            template_key: Clave del template (opcional)
            
        Returns:
            Dict con correos guardados
        """
        try:
            if not os.path.exists(self.emails_file):
                return {}
            
            with open(self.emails_file, 'r', encoding='utf-8') as f:
                all_emails = json.load(f)
            
            if template_key:
                return all_emails.get(template_key, {})
            return all_emails
        except Exception as e:
            print(f"Error cargando correos: {e}")
            return {}
    
    def save_emails(self, template_key, emails_data):
        """
        Guardar correos para un template
        
        Args:
            template_key: Clave del template
            emails_data: Dict con datos de correos por tarea
        """
        try:
            # Cargar correos existentes
            all_emails = self.load_saved_emails()
            
            # Actualizar con nuevos datos
            all_emails[template_key] = emails_data
            
            # Guardar
            os.makedirs(os.path.dirname(self.emails_file), exist_ok=True)
            with open(self.emails_file, 'w', encoding='utf-8') as f:
                json.dump(all_emails, f, indent=2, ensure_ascii=False)
            
            return True
        except Exception as e:
            print(f"Error guardando correos: {e}")
            return False
    
    def get_email_template(self, template_key=None):
        """
        Obtener plantilla de correo
        
        Args:
            template_key: Clave del template (opcional)
            
        Returns:
            Dict con plantilla de correo
        """
        # Plantilla por defecto
        default_template = {
            'subject': 'Recordatorio: Subir archivo - {task_name}',
            'message': '''Estimado/a,

Por favor, suba el siguiente archivo a Google Drive:

Archivo/Carpeta esperado: {file_path}
Tarea: {task_name}

Gracias por su colaboración.

Saludos,
Sistema de Automatización Checklist IPE'''
        }
        
        try:
            templates_file = get_relative_path("3. Configuracion/email_templates.json")
            
            if not os.path.exists(templates_file):
                return default_template
            
            with open(templates_file, 'r', encoding='utf-8') as f:
                all_templates = json.load(f)
            
            if template_key:
                return all_templates.get(template_key, default_template)
            return all_templates.get('default', default_template)
        except Exception as e:
            print(f"Error cargando plantilla de correo: {e}")
            return default_template
    
    def save_email_template(self, template_data, template_key='default'):
        """
        Guardar plantilla de correo
        
        Args:
            template_data: Dict con subject y message
            template_key: Clave del template
        """
        try:
            templates_file = get_relative_path("3. Configuracion/email_templates.json")
            
            # Cargar plantillas existentes
            all_templates = {}
            if os.path.exists(templates_file):
                with open(templates_file, 'r', encoding='utf-8') as f:
                    all_templates = json.load(f)
            
            # Actualizar
            all_templates[template_key] = template_data
            
            # Guardar
            os.makedirs(os.path.dirname(templates_file), exist_ok=True)
            with open(templates_file, 'w', encoding='utf-8') as f:
                json.dump(all_templates, f, indent=2, ensure_ascii=False)
            
            return True
        except Exception as e:
            print(f"Error guardando plantilla de correo: {e}")
            return False
    
    def verify_file_existence(self, file_url):
        """
        Verificar si un archivo/carpeta existe en Google Drive usando Selenium
        ACTUALIZADO: Usa la misma lógica que cuando toma capturas
        
        Args:
            file_url: URL del archivo/carpeta
            
        Returns:
            Dict con resultado de verificación
        """
        if not self.robot or not self.robot.driver:
            return {
                'success': False,
                'exists': False,
                'message': 'Robot no inicializado'
            }
        
        try:
            print(f"🔍 Verificando existencia de: {file_url}")
            
            # USAR LA MISMA LÓGICA QUE CUANDO TOMA CAPTURAS
            # Navegar a la URL
            self.robot.driver.get(file_url)
            
            # Esperar a que cargue (mismo tiempo que cuando toma capturas)
            time.sleep(3)
            
            # Verificar que el body esté presente (igual que en screenshot)
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            
            try:
                # Esperar a que el body esté presente (10 segundos máximo)
                WebDriverWait(self.robot.driver, 10).until(
                    EC.presence_of_element_located((By.TAG_NAME, "body"))
                )
                
                # Si llegamos aquí, la página cargó correctamente
                # Esto significa que el archivo/carpeta existe
                print(f"✅ Archivo encontrado: {file_url}")
                
                return {
                    'success': True,
                    'exists': True,
                    'message': 'Archivo encontrado'
                }
                
            except Exception as wait_error:
                # Si no se pudo cargar el body en 10 segundos, probablemente no existe
                print(f"❌ Archivo no encontrado (timeout): {file_url}")
                print(f"   Error: {wait_error}")
                
                return {
                    'success': True,
                    'exists': False,
                    'message': 'No se pudo cargar la página'
                }
        
        except Exception as e:
            print(f"❌ Error verificando archivo: {e}")
            return {
                'success': False,
                'exists': False,
                'message': f'Error: {str(e)}'
            }
    
    def verify_file_with_navigation(self, base_url, target_path, dynamic_path_steps, year, month):
        """
        Verificar archivo navegando por los pasos dinámicos
        USA LA MISMA LÓGICA QUE LA AUTOMATIZACIÓN
        
        Args:
            base_url: URL base de la carpeta padre
            target_path: Ruta objetivo a verificar (ej: "HOLA012026/FILE.xlsx")
            dynamic_path_steps: Lista de pasos dinámicos
            year: Año
            month: Mes
            
        Returns:
            Dict con resultado de verificación
        """
        if not self.robot or not self.robot.driver:
            return {
                'success': False,
                'exists': False,
                'message': 'Robot no inicializado'
            }
        
        try:
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            from selenium.webdriver.common.action_chains import ActionChains
            
            # Navegar a la carpeta base
            print(f"   📂 Navegando a carpeta base...")
            self.robot.driver.get(base_url)
            time.sleep(3)
            
            # Verificar que la carpeta base cargó
            try:
                WebDriverWait(self.robot.driver, 10).until(
                    EC.presence_of_element_located((By.TAG_NAME, "body"))
                )
            except:
                return {
                    'success': True,
                    'exists': False,
                    'message': 'Carpeta base no encontrada'
                }
            
            # Navegar por cada paso del path
            path_parts = target_path.split('/')
            
            for i, part in enumerate(path_parts):
                print(f"   📁 Buscando: {part}")
                time.sleep(2)
                
                try:
                    # Buscar el elemento en la lista de Google Drive
                    selectors = [
                        f"//div[contains(@class, 'Q5txwe') and contains(text(), '{part}')]",
                        f"//div[@data-tooltip='{part}']",
                        f"//*[contains(text(), '{part}')]"
                    ]
                    
                    element = None
                    for selector in selectors:
                        try:
                            element = WebDriverWait(self.robot.driver, 3).until(
                                EC.presence_of_element_located((By.XPATH, selector))
                            )
                            break
                        except:
                            continue
                    
                    if not element:
                        print(f"   ❌ No encontrado: {part}")
                        return {
                            'success': True,
                            'exists': False,
                            'message': f'No se encontró: {part}'
                        }
                    
                    # Si es el último elemento, ya lo encontramos
                    if i == len(path_parts) - 1:
                        print(f"   ✅ Encontrado: {part}")
                        return {
                            'success': True,
                            'exists': True,
                            'message': f'Archivo encontrado: {target_path}'
                        }
                    
                    # Si no es el último, hacer doble clic para entrar
                    print(f"   ✅ Encontrado: {part}, entrando...")
                    actions = ActionChains(self.robot.driver)
                    actions.double_click(element).perform()
                    time.sleep(2)
                
                except Exception as step_error:
                    print(f"   ❌ Error en paso {part}: {step_error}")
                    return {
                        'success': True,
                        'exists': False,
                        'message': f'Error navegando: {str(step_error)}'
                    }
            
            # Si llegamos aquí, encontramos todo el path
            return {
                'success': True,
                'exists': True,
                'message': 'Ruta completa encontrada'
            }
            
        except Exception as e:
            print(f"   ❌ Error general: {e}")
            return {
                'success': False,
                'exists': False,
                'message': f'Error: {str(e)}'
            }
    
    def send_reminder_email(self, task_name, file_path, recipient, cc=None, custom_message=None):
        """
        Enviar correo de recordatorio usando Google Apps Script
        
            file_path: Ruta del archivo
            recipient: Destinatario principal
            cc: Destinatario en copia (opcional)
            custom_message: Mensaje personalizado (opcional)
            
        Returns:
            Dict con resultado del envío
        """
        if not self.robot:
            return {
                'success': False,
                'message': 'Robot no inicializado'
            }
        
        try:
            # Obtener plantilla de correo
            template = self.get_email_template()
            
            # Reemplazar variables en la plantilla
            subject = template['subject'].replace('{task_name}', task_name)
            message = custom_message if custom_message else template['message']
            message = message.replace('{task_name}', task_name).replace('{file_path}', file_path)
            
            # Preparar datos para enviar a Google Apps Script
            print("\n" + "="*80)
            print("📧 DIAGNÓSTICO: send_reminder_email iniciado")
            print("="*80)
            print(f"📊 task_name = {task_name}")
            print(f"📊 file_path = {file_path}")
            print(f"📊 recipient = {recipient}")
            print(f"📊 cc = {cc}")
            print(f"📊 self.robot = {self.robot}")
            
            payload = {
                'action': 'send_reminder_email',
                'params': {
                    'taskName': task_name,
                    'filePath': file_path,
                    'recipient': recipient,
                    'cc': cc,
                    'customMessage': message,
                    'subject': subject
                }
            }
            
            # Verificar que el robot existe y tiene driver
            if not self.robot:
                print("❌ ERROR: self.robot es None")
                print("="*80 + "\n")
                return {
                    'success': False,
                    'message': 'Robot no inicializado'
                }
            
            if not hasattr(self.robot, 'driver') or not self.robot.driver:
                print("❌ ERROR: robot.driver no existe o es None")
                print("="*80 + "\n")
                return {
                    'success': False,
                    'message': 'Driver del navegador no activo'
                }
            
            print(f"✅ Robot y driver disponibles")
            print(f"📊 robot.driver = {self.robot.driver}")
            
            # Obtener URL de Apps Script
            from gui.utils import get_relative_path
            import json as json_module
            
            config_path = get_relative_path("3. Configuracion/template_config.json")
            print(f"📊 config_path = {config_path}")
            
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json_module.load(f)
            
            apps_script_url = config.get('apps_script_config', {}).get('web_app_url', '')
            print(f"📊 apps_script_url = {apps_script_url}")
            
            if not apps_script_url:
                print("❌ ERROR: URL de Apps Script no configurada")
                print("="*80 + "\n")
                return {
                    'success': False,
                    'message': 'URL de Apps Script no configurada'
                }
            
            # Preparar script JavaScript
            payload_json = json_module.dumps(payload)
            
            # IMPORTANTE: Escapar correctamente para JavaScript
            # Reemplazar caracteres problemáticos en orden correcto
            payload_safe = payload_json.replace('\\', '\\\\')  # Escapar backslashes primero
            payload_safe = payload_safe.replace("'", "\\'")    # Escapar comillas simples
            payload_safe = payload_safe.replace('"', '\\"')    # Escapar comillas dobles  
            payload_safe = payload_safe.replace('\n', '\\n')   # Escapar saltos de línea
            payload_safe = payload_safe.replace('\r', '\\r')   # Escapar retornos de carro
            
            print("📧 Preparando envío vía JavaScript...")
            print(f"📊 Payload JSON (primeros 200 chars): {payload_json[:200]}...")
            print(f"📊 Payload escapado (primeros 200 chars): {payload_safe[:200]}...")
            
            js_script = f"""
            console.log('📧 Enviando correo a Google Apps Script...');
            
            var form = document.createElement('form');
            form.method = 'POST';
            form.action = '{apps_script_url}';
            form.target = '_blank';
            
            var input = document.createElement('input');
            input.type = 'hidden';
            input.name = 'payload';
            input.value = '{payload_safe}';
            
            form.appendChild(input);
            document.body.appendChild(form);
            form.submit();
            
            setTimeout(function() {{ 
                document.body.removeChild(form); 
                console.log('✅ Formulario enviado y limpiado');
            }}, 1000);
            """
            
            # Ejecutar el script
            print("🚀 Ejecutando script JavaScript...")
            self.robot.driver.execute_script(js_script)
            print("✅ Script ejecutado exitosamente")
            print("="*80 + "\n")
            
            return {
                'success': True,
                'message': f'Correo enviado a {recipient}'
            }
            
        except Exception as e:
            print(f"Error enviando correo: {e}")
            return {
                'success': False,
                'message': f'Error: {str(e)}'
            }
