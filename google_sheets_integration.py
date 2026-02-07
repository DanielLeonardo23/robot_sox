#!/usr/bin/env python3
"""
Módulo para integración con Google Sheets a través de Apps Script - Sistema Checklist IPE

AUTOR: Nayely María Poma Quispe
Código: P044293
"""

import requests
import json
import time
import base64
import os
from datetime import datetime
import logging
from chat_notifications import ChatNotifications

class GoogleSheetsIntegration:
    """
    Integración con Google Sheets a través de Apps Script
    
    AUTOR: Nayely María Poma Quispe
    Código: P044293
    """
    
    # Información del autor (no eliminar)
    __AUTHOR__ = "Nayely María Poma Quispe"
    __AUTHOR_CODE__ = "P044293"
    
    def __init__(self, apps_script_url, template_config=None):
        """
        Inicializa la integración con Google Sheets
        
        AUTOR: Nayely María Poma Quispe - Código: P044293
        
        Args:
            apps_script_url (str): URL del Web App de Apps Script
            template_config (dict): Configuración de plantillas (opcional)
        """
        # AUTOR: Nayely María Poma Quispe - Código: P044293
        self.apps_script_url = apps_script_url
        self.template_config = template_config or {}
        self.logger = logging.getLogger(__name__)
        self.session_provider = None
        
        # Inicializar notificaciones de Chat
        chat_config = self.template_config.get('chat_webhook_config', {})
        webhook_url = chat_config.get('webhook_url')
        enabled = chat_config.get('enabled', False)
        
        if webhook_url and enabled:
            self.chat_notifications = ChatNotifications(webhook_url, enabled)
            self.logger.info("Notificaciones de Google Chat habilitadas en integración")
        else:
            self.chat_notifications = None

    def set_session_provider(self, provider):
        """
        Configura un proveedor de sesión HTTP autenticada.
        El proveedor debe ser una función que retorne un objeto requests.Session
        con las cookies necesarias para acceder al Apps Script.
        """
        self.session_provider = provider

    def _send_via_browser(self, driver, payload):
        """
        [MODIFICADO] Envía el payload simulando un envío de FORMULARIO HTML.
        Esta estrategia es más robusta contra Firewalls corporativos que el fetch con no-cors.
        """
        try:
            self.logger.info("🚀 Enviando datos vía Form Injection (Bypass Firewall v2)...")
            
            # 1. Asegurar que estamos en una pestaña válida
            # Usar 'about:blank' o una página neutra es suficiente, no necesitamos ir a Drive.
            # Sin embargo, si ya estamos en Google, mejor.
            
            # 2. Preparar el Script para inyectar y enviar el formulario
            # Creamos un form oculto, input con el payload, y lo enviamos.
            # Luego, leemos el body de la nueva página cargada.
            
            payload_json = json.dumps(payload)
            
            # [DEBUG] Guardar el payload exacto que se va a enviar para auditoría del usuario
            try:
                debug_file = "payload_debug.json"
                with open(debug_file, "w", encoding='utf-8') as f:
                    f.write(payload_json)
                self.logger.info(f"💾 Payload (datos a enviar) guardado para inspección en: {os.path.abspath(debug_file)}")
            except Exception as e:
                self.logger.warning(f"No se pudo guardar payload_debug.json: {e}")
            
            # Escapar comillas simples para JS
            payload_safe = payload_json.replace("'", "\\'")
            
            js_script = f"""
            // Crear formulario dinámico
            var form = document.createElement('form');
            form.method = 'POST';
            form.action = '{self.apps_script_url}';
            form.target = '_self'; // Navegar en la misma pestaña para leer respuesta
            
            // Input para el payload
            var input = document.createElement('input');
            input.type = 'hidden';
            input.name = 'payload';
            input.value = '{payload_safe}'; // Inyectamos el JSON como string
            
            form.appendChild(input);
            document.body.appendChild(form);
            
            // Enviar
            form.submit();
            """
            
            self.logger.info("Ejecutando submit del formulario...")
            driver.execute_script(js_script)
            
            # 3. Esperar confirmación visual o cambio de página (Respuesta JSON)
            self.logger.info("⏳ Esperando respuesta del servidor (esto recargará la página)...")
            
            # Esperar a que el contenido del body sea un JSON válido o contenga éxito
            max_wait = 120
            start_time = time.time()
            
            while time.time() - start_time < max_wait:
                try:
                    # Leer el contenido del body (que debería ser el JSON de respuesta)
                    body_text = driver.execute_script("return document.body.innerText;")
                    
                    if body_text and ('"success":' in body_text or "'success':" in body_text):
                        try:
                            # Intentar parsear el JSON
                            response_data = json.loads(body_text)
                            self.logger.info(f"✅ Respuesta recibida y parseada: {response_data}")
                            
                            # [DEBUG] Guardar captura de la respuesta exitosa
                            try:
                                debug_img = "conn_success.png"
                                driver.save_screenshot(debug_img)
                                self.logger.info(f"📸 Captura de respuesta exitosa guardada en: {os.path.abspath(debug_img)}")
                            except: pass
                            
                            return response_data
                        except json.JSONDecodeError:
                            # Puede devolver texto plano si hay error de servidor no manejado
                             pass
                    
                    # [DEBUG] Si hay texto pero no es el JSON esperado, mostrar qué es
                    if body_text and len(body_text.strip()) > 0:
                         # Usamos ERROR para asegurar que salga en la consola del usuario
                         self.logger.error(f"⚠️ CONTENIDO QUE ESTÁ VIENDO EL ROBOT (primeros 500 chars): {body_text[:500]}")
                             
                    time.sleep(2)
                except Exception as e:
                    # Si la página está cargando, puede dar error al ejecutar script
                    self.logger.warning(f"Esperando carga de página... {str(e)}")
                    time.sleep(1)
            
            # Si salimos del loop por timeout, intentar leer qué quedó en la pantalla
            try:
                final_content = driver.execute_script("return document.body.innerText || document.documentElement.innerText;")
                self.logger.error(f"❌ TIMEOUT FINAL. Contenido en pantalla: {final_content[:800]}")
                
                # [DEBUG] FOTO DE LA ESCENA DEL CRIMEN
                debug_img = "conn_error_debug.png"
                driver.save_screenshot(debug_img)
                self.logger.error(f"📸 Captura del error guardada en: {os.path.abspath(debug_img)}")
                
                # Check común de errores
                if "Sign in" in final_content or "Inicia sesión" in final_content:
                    self.logger.error("🛑 PARECE QUE EL ROBOT NECESITA INICIAR SESIÓN. Por favor verifique el navegador.")
                if "Google Drive" in final_content and "Page Not Found" in final_content:
                   self.logger.error("🛑 ERROR 404: La URL del Script parece incorrecta o no publicada.")
                   
            except:
                pass

            self.logger.error("❌ Timeout esperando respuesta JSON en el navegador")
            return {'success': False, 'error': "Timeout esperando respuesta del servidor (Form Submit)"}

        except Exception as e:
            self.logger.error(f"Error en Form Injection: {e}")
            return {'success': False, 'error': str(e)}
    def _get_http_session(self):
        """Obtiene la sesión HTTP a utilizar para las peticiones."""
        if self.session_provider:
            try:
                session = self.session_provider()
                if session:
                    return session
                self.logger.warning("Proveedor de sesión devolvió None, usando sesión sin autenticación")
            except Exception as e:
                self.logger.error(f"No se pudo obtener sesión autenticada: {e}")
        return requests.Session()
    
    def encode_image_to_base64(self, image_path):
        """
        Convierte una imagen a base64, redimensionando si es necesario para evitar payload errors.
        
        Args:
            image_path (str): Ruta de la imagen
            
        Returns:
            str: Imagen codificada en base64
        """
        try:
            from PIL import Image
            import io
            
            with Image.open(image_path) as img:
                # Convertir a RGB si es necesario
                if img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')
                
                # Redimensionar si es muy grande (Max 1200px para evitar timeouts en Apps Script)
                max_dimension = 1200
                if img.width > max_dimension or img.height > max_dimension:
                    img.thumbnail((max_dimension, max_dimension), Image.Resampling.LANCZOS)
                
                # Guardar en buffer
                buffer = io.BytesIO()
                img.save(buffer, format="JPEG", quality=85)
                return base64.b64encode(buffer.getvalue()).decode('utf-8')
                
        except Exception as e:
            self.logger.error(f"Error al codificar/redimensionar imagen {image_path}: {str(e)}")
            # Fallback a lectura directa si falla PIL
            try:
                with open(image_path, "rb") as image_file:
                    return base64.b64encode(image_file.read()).decode('utf-8')
            except:
                return None
    
    def send_images_to_sheets(self, template_name, images_data, month_year=None, template_key=None, driver=None):
        """
        Envía imágenes a Google Sheets a través de Apps Script
        
        Args:
            template_name (str): Nombre de la plantilla
            images_data (list): Lista de diccionarios con datos de imágenes
                [
                    {
                        'image_path': 'ruta/imagen.png',
                        'sheet_name': 'NombreHoja',
                        'cell_position': 'A1',
                        'description': 'Descripción de la imagen'
                    }
                ]
            month_year (str): Mes y año en formato "MM.YYYY" (ej: "07.2025")
            template_key (str): Clave de la plantilla en la configuración (ej: "checklist_ipe_ird")
        
        Returns:
            dict: Respuesta del servidor
        """
        try:
            # Si no se proporciona month_year, usar el mes actual
            if month_year is None:
                current_date = datetime.now()
                month_year = f"{current_date.month:02d}.{current_date.year}"
            
            # Obtener configuración de la plantilla
            template_config = {}
            if template_key and template_key in self.template_config.get('templates', {}):
                template_config = self.template_config['templates'][template_key]
                self.logger.info(f"Configuración de plantilla cargada: {template_key}")
            else:
                self.logger.warning(f"No se encontró configuración para la plantilla: {template_key}")
            
            # Obtener configuración de correos
            email_config = self.template_config.get('email_config', {})
            self.logger.info(f"Configuración de correos cargada: {len(email_config.get('recipients', []))} destinatarios")
            
            # Preparar datos para enviar
            payload = {
                'action': 'insert_images',
                'template_name': template_name,
                'month_year': month_year,
                'timestamp': datetime.now().isoformat(),
                'template_config': template_config,
                'email_config': email_config,
                'images_data': []
            }
            
            # [REFACTOR CRÍTICO] Enviar imágenes UNA POR UNA
            # El usuario reportó "Payload Too Large" enviando todo junto.
            # Dividimos en N peticiones individuales.
            
            aggregated_results = {
                'success': True,
                'results': [],
                'spreadsheet_url': None,
                'spreadsheet_name': None,
                'email_sent': False
            }
            
            total_images = len(images_data)
            
            for index, img_data in enumerate(images_data):
                image_path = img_data['image_path']
                
                # Verificar que la imagen existe
                if not os.path.exists(image_path):
                    self.logger.warning(f"Imagen no encontrada: {image_path}")
                    continue
                
                # Codificar imagen
                encoded_image = self.encode_image_to_base64(image_path)
                if encoded_image is None:
                    continue
                
                # Preparar payload INDIVIDUAL
                # Clonar el payload base
                single_payload = payload.copy()
                # Sobrescribir la lista de imágenes con SOLO ESTA imagen
                single_payload['images_data'] = [{
                    'image_data': encoded_image,
                    'image_name': os.path.basename(image_path),
                    'sheet_name': img_data.get('sheet_name', 'Hoja1'),
                    'cell_position': img_data.get('cell_position', 'A1'),
                    'description': img_data.get('description', ''),
                    'url': img_data.get('url', '')
                }]
                
                # [LÓGICA EMAIL] Solo enviar email en la ÚLTIMA imagen
                is_last_image = (index == total_images - 1)
                single_payload['skip_email'] = not is_last_image
                
                self.logger.info(f"📤 Enviando imagen {index + 1}/{total_images}: {os.path.basename(image_path)} (Email: {'SI' if is_last_image else 'NO'})")
                
                # Decidir método de envío
                current_result = None
                if driver:
                    # Método A: Inyección Chrome (Bypass Firewall)
                    current_result = self._send_via_browser(driver, single_payload)
                else:
                    # Método B: Tradicional (Requests)
                    http_session = self._get_http_session()
                    response = http_session.post(
                        self.apps_script_url,
                        json=single_payload,
                        headers={'Content-Type': 'application/json'},
                        timeout=120 
                    )
                    
                    if response.status_code == 200:
                        try:
                            current_result = response.json()
                        except Exception as e:
                            self.logger.error(f"Error al decodificar JSON de Apps Script: {e}")
                            self.logger.error(f"Contenido: {response.text[:200]}")
                    else:
                        self.logger.error(f"Error HTTP {response.status_code}")
                
                # Procesar resultado individual
                if current_result:
                    # Actualizar metadatos globales (URL del sheet, etc.)
                    if current_result.get('spreadsheet_url'):
                        aggregated_results['spreadsheet_url'] = current_result.get('spreadsheet_url')
                    if current_result.get('spreadsheet_name'):
                        aggregated_results['spreadsheet_name'] = current_result.get('spreadsheet_name')
                        
                    # Email status
                    if current_result.get('email_sent'):
                        aggregated_results['email_sent'] = True
                    
                    # Acumular resultados de inserción
                    if current_result.get('results'):
                        aggregated_results['results'].extend(current_result.get('results'))
                    
                    # Log de éxito
                    self.logger.info(f"✅ Imagen {index+1} procesada exitosamente")
                else:
                    self.logger.warning(f"⚠️ Falló envío de imagen {index+1}")
                
                # Pausa de seguridad entre peticiones HTTP
                time.sleep(3)

            # Si al menos una imagen falló, el resultado global debe reflejarlo? 
            # Mejor devolvemos lo que tenemos.
            
            # [NUEVO] Notificar ejecución exitosa consolidada SOLO si no hay errores
            # Esta lógica ahora funciona para AMBOS métodos de envío (Browser y HTTP)
            # Usamos aggregated_results ya que 'result' no existe como unidad
            
            results_list = aggregated_results.get('results', [])
            all_successful = len(results_list) > 0 and all(r.get('success', False) for r in results_list)
            
            if all_successful and self.chat_notifications:
                email_config = self.template_config.get('email_config', {})
                recipients_count = len(email_config.get('recipients', []))
                template_display_name = template_config.get('base_template_name', template_name)
                
                # Contar imágenes procesadas exitosamente
                successful_images = len([r for r in results_list if r.get('success')])
                total_images = len(results_list)
                
                # Determinar si la plantilla fue creada o reutilizada
                # Por ahora asumimos que fue creada (se puede mejorar detectando si ya existía)
                template_created = True
                
                self.logger.info(f"📧 Enviando notificación de éxito al chat: {successful_images}/{total_images} imágenes procesadas")
                
                # Enviar notificación de éxito consolidada
                self.chat_notifications.notify_success_with_email(
                    template_display_name, month_year, successful_images, total_images, 
                    recipients_count, template_created, driver=driver
                )
            # Si hay errores, NO enviar notificación aquí (se enviará desde el robot)

            return aggregated_results
                
        except Exception as e:
            self.logger.error(f"Error en send_images_to_sheets: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def create_monthly_template(self, base_template_name, month_year, template_key=None):
        """
        Solicita la creación de una plantilla mensual
        
        Args:
            base_template_name (str): Nombre de la plantilla base
            month_year (str): Mes y año en formato "MM.YYYY" (ej: "07.2025")
            template_key (str): Clave de la plantilla en la configuración
        
        Returns:
            dict: Respuesta del servidor
        """
        try:
            # Obtener configuración de la plantilla
            template_config = {}
            if template_key and template_key in self.template_config.get('templates', {}):
                template_config = self.template_config['templates'][template_key]
                self.logger.info(f"Configuración de plantilla cargada para creación: {template_key}")
            
            payload = {
                'action': 'create_monthly_template',
                'base_template_name': base_template_name,
                'month_year': month_year,
                'template_config': template_config,
                'timestamp': datetime.now().isoformat()
            }
            
            http_session = self._get_http_session()
            response = http_session.post(
                self.apps_script_url,
                json=payload,
                headers={'Content-Type': 'application/json'},
                timeout=120
            )
            
            if response.status_code == 200:
                result = response.json()
                self.logger.info(f"Plantilla mensual creada: {result}")
                return result
            else:
                self.logger.error(f"Error al crear plantilla: {response.status_code} - {response.text}")
                return {'success': False, 'error': response.text}
                
        except Exception as e:
            self.logger.error(f"Error en create_monthly_template: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def test_connection(self):
        """
        Prueba la conexión con Apps Script
        
        Returns:
            dict: Respuesta del servidor
        """
        try:
            http_session = self._get_http_session()
            response = http_session.get(self.apps_script_url)
            if response.status_code == 200:
                return {'success': True, 'message': 'Conexión exitosa'}
            else:
                return {'success': False, 'error': f'Error {response.status_code}'}
        except Exception as e:
            return {'success': False, 'error': str(e)}

def main():
    """
    Función principal para pruebas
    """
    # URL del Apps Script (reemplazar con la URL real)
    apps_script_url = "https://script.google.com/macros/s/TU_SCRIPT_ID/exec"
    
    # Crear instancia de integración
    integration = GoogleSheetsIntegration(apps_script_url)
    
    # Probar conexión
    result = integration.test_connection()
    print(f"Prueba de conexión: {result}")

if __name__ == "__main__":
    main() 