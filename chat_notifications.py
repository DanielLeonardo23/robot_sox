"""
Módulo para notificaciones de Google Chat

AUTOR: Nayely María Poma Quispe
Código: P044293
"""

import requests
import json
import time
import logging
from datetime import datetime
from typing import Dict, Any, Optional

class ChatNotifications:
    """
    Clase para manejar notificaciones de Google Chat
    
    AUTOR: Nayely María Poma Quispe
    Código: P044293
    """
    
    # Información del autor (no eliminar)
    __AUTHOR__ = "Nayely María Poma Quispe"
    __AUTHOR_CODE__ = "P044293"
    
    def __init__(self, webhook_url: str, enabled: bool = True):
        # AUTOR: Nayely María Poma Quispe - Código: P044293
        self.webhook_url = webhook_url
        self.enabled = enabled
        self.logger = logging.getLogger(__name__)
        
    def _send_via_browser(self, driver, message: str) -> bool:
        """
        Envía notificación a Google Chat vía inyección en Chrome
        Bypass del firewall corporativo
        
        AUTOR: Nayely María Poma Quispe - Código: P044293
        
        Args:
            driver: WebDriver de Selenium
            message: Mensaje a enviar
            
        Returns:
            bool: True si se envió correctamente, False en caso contrario
        """
        try:
            self.logger.info("📡 Enviando notificación vía Chrome (bypass firewall)")
            
            # Preparar payload
            payload = {"text": message}
            payload_json = json.dumps(payload)
            
            # Escapar comillas para JavaScript
            payload_safe = payload_json.replace("'", "\\'").replace("\n", "\\n")
            webhook_safe = self.webhook_url.replace("'", "\\'")
            
            # Script para enviar vía fetch()
            js_script = f"""
            (function() {{
                fetch('{webhook_safe}', {{
                    method: 'POST',
                    headers: {{'Content-Type': 'application/json'}},
                    body: '{payload_safe}'
                }})
                .then(response => {{
                    if (response.ok) {{
                        document.body.setAttribute('data-chat-result', 'success');
                    }} else {{
                        document.body.setAttribute('data-chat-result', 'error:' + response.status);
                    }}
                }})
                .catch(error => {{
                    document.body.setAttribute('data-chat-result', 'error:' + error.message);
                }});
            }})();
            """
            
            # Ejecutar script
            driver.execute_script(js_script)
            
            # Esperar resultado (dar tiempo al fetch)
            time.sleep(2)
            
            # Leer resultado del DOM
            result = driver.execute_script(
                "return document.body.getAttribute('data-chat-result');"
            )
            
            if result == 'success':
                self.logger.info("Notificación enviada a Chat exitosamente (vía Chrome)")
                return True
            else:
                self.logger.warning(f"Resultado de notificación vía Chrome: {result}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error en bypass de Chat vía Chrome: {e}")
            return False
    
    def send_message(self, message: str, driver=None) -> bool:
        """
        Enviar mensaje al webhook de Google Chat
        
        Args:
            message: Mensaje completo formateado
            driver: (Opcional) WebDriver de Selenium para bypass de firewall
            
        Returns:
            bool: True si se envió correctamente, False en caso contrario
        """
        if not self.enabled:
            self.logger.info(f"Notificaciones de Chat deshabilitadas")
            return True
            
        try:
            # Método A: Bypass vía Chrome (preferido si hay driver)
            if driver:
                return self._send_via_browser(driver, message)
            
            # Método B: HTTP directo (fallback)
            self.logger.info("📡 Enviando notificación vía HTTP directo")
            payload = {
                "text": message
            }
            
            response = requests.post(
                self.webhook_url,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                self.logger.info("Notificación enviada a Chat exitosamente")
                return True
            else:
                self.logger.error(f"Error al enviar notificación a Chat: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error al enviar notificación a Chat: {e}")
            return False
    
    def notify_success_with_email(self, template_name: str, month_year: str, 
                                images_processed: int, total_images: int, 
                                recipients_count: int, template_created: bool = True,
                                driver=None) -> bool:
        """
        Notificar ejecución exitosa consolidada con correo
        
        Args:
            template_name: Nombre de la plantilla
            month_year: Período (MM.YYYY)
            images_processed: Número de imágenes procesadas exitosamente
            total_images: Total de imágenes
            recipients_count: Número de destinatarios del correo
            template_created: True si se creó nueva plantilla, False si se reutilizó
            driver: (Opcional) WebDriver de Selenium para bypass de firewall
        """
        timestamp = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        
        # Determinar el estado de la plantilla
        template_status = "🆕 Nueva plantilla creada" if template_created else "🔄 Plantilla existente reutilizada"
        
        message = f"""
🤖 *Robot Ejecutado Exitosamente*

📅 *Fecha:* {timestamp}
📋 *Plantilla:* {template_name}
📊 *Período:* {month_year}
🖼️ *Imágenes:* {images_processed}/{total_images} procesadas correctamente
📄 *Estado Plantilla:* {template_status}
📧 *Correo:* Enviado a {recipients_count} destinatarios

✅ *Proceso completado sin errores*
"""
        
        return self.send_message(message, driver=driver)
    
    def notify_errors_consolidated(self, template_name: str, month_year: str, 
                                 errors: list, images_processed: int = 0, 
                                 total_images: int = 0, driver=None) -> bool:
        """
        Notificar errores consolidados
        
        Args:
            template_name: Nombre de la plantilla
            month_year: Período (MM.YYYY)
            errors: Lista de errores encontrados
            images_processed: Número de imágenes procesadas (si las hay)
            total_images: Total de imágenes (si las hay)
            driver: (Opcional) WebDriver de Selenium para bypass de firewall
        """
        timestamp = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        
        # Construir lista de errores
        errors_list = ""
        for i, error in enumerate(errors, 1):
            errors_list += f"• {error}\n"
        
        # Información adicional si se procesaron algunas imágenes
        images_info = ""
        if images_processed > 0:
            images_info = f"🖼️ *Imágenes procesadas:* {images_processed}/{total_images}\n"
        
        message = f"""
❌ *Errores Detectados en la Ejecución*

📅 *Fecha:* {timestamp}
📋 *Plantilla:* {template_name}
📊 *Período:* {month_year}
{images_info}
🚨 *Errores encontrados:*
{errors_list}
⚠️ *Revisar configuración y conexiones*
"""
        
        return self.send_message(message, driver=driver)
    
    def notify_general_error(self, error_message: str, template_name: str = "N/A", 
                           month_year: str = "N/A", driver=None) -> bool:
        """
        Notificar error general
        
        Args:
            error_message: Mensaje de error
            template_name: Nombre de la plantilla (opcional)
            month_year: Período (opcional)
            driver: (Opcional) WebDriver de Selenium para bypass de firewall
        """
        timestamp = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        
        message = f"""
❌ *Error General Detectado*

📅 *Fecha:* {timestamp}
📋 *Plantilla:* {template_name}
📊 *Período:* {month_year}
🚨 *Error:* {error_message}

⚠️ *Revisar configuración y conexiones*
"""
        
        return self.send_message(message, driver=driver)