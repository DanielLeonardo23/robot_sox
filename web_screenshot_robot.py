#!/usr/bin/env python3
"""
Robot de automatización para captura de pantallas web

AUTOR: Nayely María Poma Quispe
Código: P044293
"""

import os
import sys
import time
import logging
import hashlib
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from PIL import Image, ImageDraw, ImageFont
import requests
from google_sheets_integration import GoogleSheetsIntegration
from chat_notifications import ChatNotifications
import json

def get_application_root():
    """
    Obtener la ruta raíz de la aplicación (compatible con .exe y .py)
    
    AUTOR: Nayely María Poma Quispe - Código: P044293
    """
    # AUTOR: Nayely María Poma Quispe - Código: P044293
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
        # Si es un script Python
        return os.path.dirname(os.path.abspath(__file__))

def get_relative_path(relative_path):
    """
    Obtener ruta absoluta basada en la ubicación del ejecutable
    
    AUTOR: Nayely María Poma Quispe - Código: P044293
    """
    # AUTOR: Nayely María Poma Quispe - Código: P044293
    root = get_application_root()
    return os.path.join(root, relative_path)

class WebScreenshotRobot:
    """
    Robot principal de automatización para captura de pantallas web
    
    AUTOR: Nayely María Poma Quispe
    Código: P044293
    """
    
    # Información del autor (no eliminar)
    __AUTHOR__ = "Nayely María Poma Quispe"
    __AUTHOR_CODE__ = "P044293"
    
    def __init__(self, config_path=None):
        # AUTOR: Nayely María Poma Quispe - Código: P044293
        self.logger = logging.getLogger(__name__)
        
        # Cargar configuración
        if config_path is None:
            config_path = get_relative_path("3. Configuracion/template_config.json")
        
        self.load_config(config_path)
        
        # Inicializar componentes
        self.driver = None
        self.sheets_integration = None
        self.chat_notifications = None
        
        # Configurar integraciones
        self.setup_integrations()
        
        # Inicializar driver cuando se necesite
        self.driver = None
        
    def load_config(self, config_path):
        """Cargar configuración desde archivo JSON"""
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
    
    def setup_integrations(self):
        """Configura las integraciones (Google Sheets, Chat) basadas en la configuración"""
        apps_script_url = self.config.get('apps_script_config', {}).get('web_app_url')
        self.logger.info(f"Verificando configuración de Apps Script: URL={'Presente' if apps_script_url else 'Ausente'}")
        
        # Validación más robusta: verificar contenido en lugar de comparar con placeholder exacto
        if apps_script_url and "script.google.com" in apps_script_url and "TU_SCRIPT_ID" not in apps_script_url:
            self.sheets_integration = GoogleSheetsIntegration(apps_script_url, self.config)
            self.sheets_integration.set_session_provider(self.get_authenticated_session)
            self.logger.info("✅ Integración con Google Sheets habilitada")
        else:
            self.logger.warning(f"⚠️ URL de Apps Script no válida o no configurada: {apps_script_url}")
        
        chat_config = self.config.get('chat_webhook_config', {})
        webhook_url = chat_config.get('webhook_url')
        enabled = chat_config.get('enabled', False)
        
        if webhook_url and enabled:
            self.chat_notifications = ChatNotifications(webhook_url, enabled)
            self.logger.info("Notificaciones de Google Chat habilitadas")
        else:
            self.logger.info("Notificaciones de Google Chat deshabilitadas")
    
    def resolve_dynamic_url(self, url_config, month, year):
        """
        Resuelve una URL dinámica basada en el mes/año
        Soporta estructura flexible: 0-N subcarpetas y nombres de archivo dinámicos
        
       
        
        Args:
            url_config: Configuración de URL dinámica
            month: Mes (1-12)
            year: Año (2024, 2025...)
            
        Returns:
            str: URL completa de Google Drive
        """
        # Si no es dinámica, retornar URL estática
        if not url_config.get('is_dynamic', False):
            return url_config.get('url', '')
        
        try:
            pattern = url_config.get('url_pattern', {})
            base_url = pattern.get('base_url', '')
            path_template = pattern.get('path_template', '')
            
            # Reemplazar placeholders
            resolved_path = self._replace_placeholders(path_template, month, year)
            
            # Construir URL final
            final_url = f"{base_url}/{resolved_path}"
            
            self.logger.info(f"🔄 URL dinámica resuelta: {final_url}")
            return final_url
            
        except Exception as e:
            self.logger.error(f"Error al resolver URL dinámica: {e}")
            return url_config.get('url', '')
    
    def _replace_placeholders(self, template, month, year):
        """
        Reemplaza placeholders en una plantilla de ruta
        
        Placeholders soportados:
        - {MONTH_NAME} → Enero, Febrero, Marzo...
        - {MONTH_NUM} → 01, 02, 03...
        - {MONTH_SHORT} → Ene, Feb, Mar...
        - {YEAR} → 2025
        - {YEAR_SHORT} → 25
        
        Args:
            template: Plantilla con placeholders
            month: Mes (1-12)
            year: Año
            
        Returns:
            str: Ruta con placeholders reemplazados
        """
        month_names = [
            "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
            "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"
        ]
        
        month_short = [
            "Ene", "Feb", "Mar", "Abr", "May", "Jun",
            "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"
        ]
        
        # Asegurar que month es int
        month = int(month)
        year = int(year)
        
        # Reemplazos
        result = template
        result = result.replace("{MONTH_NAME}", month_names[month - 1])
        result = result.replace("{MONTH_NUM}", f"{month:02d}")
        result = result.replace("{MONTH_SHORT}", month_short[month - 1])
        result = result.replace("{YEAR}", str(year))
        result = result.replace("{YEAR_SHORT}", str(year)[2:])
        
        return result
    
    def _setup_driver(self, headless=True):
        """Configura el driver de Chrome con las opciones necesarias y lo asigna a self.driver"""
        self.driver = self._setup_driver_internal(headless)
        self.logger.info("Driver de Chrome configurado exitosamente")
    
    def get_authenticated_session(self):
        """
        Obtiene una sesión HTTP autenticada. 
        Utiliza exclusivamente las cookies del perfil persistente de Chrome.
        Configura los encabezados necesarios (SAPISIDHASH) para consumir el Apps Script corporativo.
        """
        # ÚNICA FUENTE DE VERDAD: El perfil persistente de Selenium
        self.logger.info("Obteniendo cookies autenticadas del perfil persistente...")
        session = self._get_session_from_driver()
        if session:
            self._configure_google_headers(session)
        return session
    
    def _load_session_from_file(self):
        """
        Carga las cookies guardadas desde el archivo JSON y crea una sesión de requests.
        Returns: requests.Session o None si no hay cookies válidas
        """
        try:
            credentials_file = get_relative_path("5. Credentials/cookies.json")
            if not os.path.exists(credentials_file):
                self.logger.info("No se encontró archivo de cookies guardadas")
                return None
            
            with open(credentials_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            cookies = data.get('cookies', [])
            if not cookies:
                self.logger.warning("El archivo de cookies está vacío")
                return None
            
            # Verificar si las cookies están expiradas
            earliest_expiry = data.get('earliest_expiry')
            if earliest_expiry:
                expiry_date = datetime.fromtimestamp(earliest_expiry)
                now = datetime.now()
                if now >= expiry_date:
                    self.logger.warning(f"Cookies expiradas (expiraron el {expiry_date.strftime('%d/%m/%Y')})")
                    return None
            
            # Crear sesión de requests con las cookies
            session = requests.Session()
            cookie_count = 0
            
            for cookie in cookies:
                name = cookie.get('name')
                value = cookie.get('value')
                domain = cookie.get('domain', '')
                path = cookie.get('path', '/')
                secure = cookie.get('secure', False)
                httpOnly = cookie.get('httpOnly', False)
                
                if name and value:
                    clean_domain = domain.lstrip('.')
                    session.cookies.set(
                        name,
                        value,
                        domain=clean_domain,
                        path=path,
                        secure=secure,
                        rest={'HttpOnly': httpOnly} if httpOnly else {}
                    )
                    cookie_count += 1
            
            if cookie_count == 0:
                self.logger.warning("No se pudieron cargar cookies válidas del archivo")
                return None
            
            self.logger.info(f"✅ Cargadas {cookie_count} cookies desde archivo JSON")
            return session
        
        except Exception as e:
            self.logger.error(f"Error al cargar cookies desde archivo: {e}")
            return None
    
    def _check_cookies_expired(self):
        """
        Verifica si las cookies guardadas en 5. Credentials están expiradas.
        Returns: (bool, str) - (están_expiradas, mensaje)
        """
        try:
            credentials_file = get_relative_path("5. Credentials/cookies.json")
            if not os.path.exists(credentials_file):
                return True, "No se encontró archivo de cookies guardadas"
            
            with open(credentials_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            earliest_expiry = data.get('earliest_expiry')
            if not earliest_expiry:
                return False, "Cookies sin fecha de expiración (pueden ser de sesión)"
            
            expiry_date = datetime.fromtimestamp(earliest_expiry)
            now = datetime.now()
            
            if now >= expiry_date:
                days_expired = (now - expiry_date).days
                return True, f"Cookies expiradas hace {days_expired} días (expiraron el {expiry_date.strftime('%d/%m/%Y')})"
            else:
                days_remaining = (expiry_date - now).days
                return False, f"Cookies válidas por {days_remaining} días más (expiran el {expiry_date.strftime('%d/%m/%Y')})"
        
        except Exception as e:
            return True, f"Error al verificar cookies: {str(e)}"
    
    def _get_session_from_driver(self):
        """
        Obtiene cookies usando el driver de Selenium. Primero navega a Google Drive
        para cargar las cookies de autenticación del perfil persistente.
        
        MEJORA: 
        1. Si ya hay driver, lo usa.
        2. Si no, abre uno VISIBLE (no headless) para permitir login manual si es necesario.
        3. Verifica si la sesión está activa antes de pedir login.
        4. Si no hay sesión, ESPERA a que el usuario se loguee sin cerrar la ventana.
        """
        temp_driver = None
        driver_to_use = None
        
        try:
            # 1. Determinar qué driver usar
            if self.driver is not None:
                self.logger.info("Reutilizando driver existente de la instancia...")
                driver_to_use = self.driver
            else:
                # Si no hay driver, creamos uno VISIBLE para que el usuario tenga control
                self.logger.info("Iniciando navegador para verificar sesión...")
                # Usamos headless=False para permitir interacción humana si falta login
                temp_driver = self._setup_driver_internal(headless=False)
                driver_to_use = temp_driver
            
            # 2. Navegar a Google Drive para verificar estado de sesión y cargar cookies
            self.logger.info("Navegando a Google Drive para verificar credenciales...")
            driver_to_use.get("https://drive.google.com")
            
            # Esperar un momento para ver si redirige o entra
            time.sleep(3)
            
            # 3. Detección de Estado de Sesión
            current_url = driver_to_use.current_url
            
            # Indicadores de sesión activa vs login requerido
            is_drive = "drive.google.com" in current_url
            is_login = "accounts.google.com" in current_url or "signin" in current_url
            
            if is_drive and not is_login:
                self.logger.info("✅ ¡Sesión activa detectada! No es necesario iniciar sesión.")
            else:
                self.logger.warning("⚠️ No se detectó sesión activa (redirigido a login).")
                self.logger.info("⏳ POR FAVOR, INICIE SESIÓN MANUALMENTE EN LA VENTANA ABIERTA.")
                self.logger.info("El robot esperará hasta detectar que ha ingresado...")
                
                # Loop de espera inteligente (hasta 5 minutos)
                max_wait = 300
                start_wait = time.time()
                logged_in = False
                
                while time.time() - start_wait < max_wait:
                    # Chequear cookies de identidad
                    cookies = driver_to_use.get_cookies()
                    auth_cookies = ['SID', 'HSID', 'SSID', 'APISID', 'SAPISID', 'SIDCC']
                    has_auth = any(c.get('name') in auth_cookies for c in cookies)
                    
                    # Chequear URL (si volvió a drive)
                    in_drive = "drive.google.com" in driver_to_use.current_url
                    
                    if has_auth or in_drive:
                        self.logger.info("✅ ¡Login manual detectado exitosamente!")
                        logged_in = True
                        break
                    
                    time.sleep(2)
                
                if not logged_in:
                    self.logger.error("❌ Tiempo de espera agotado para el inicio de sesión manual.")
                    return None

            # 4. Extracción de Cookies (procedimiento estándar)
            self.logger.info("Extrayendo cookies de la sesión...")
            cookies = driver_to_use.get_cookies()
            
            if not cookies:
                self.logger.error("No se pudieron obtener cookies desde el driver")
                return None
            
            # Crear sesión de requests con las cookies
            session = requests.Session()
            
            # [Proxies Corporativos]
            try:
                import urllib.request
                system_proxies = urllib.request.getproxies()
                if system_proxies:
                    session.proxies.update(system_proxies)
                    session.trust_env = True
            except: pass

            cookie_count = 0
            for cookie in cookies:
                name = cookie.get('name')
                value = cookie.get('value')
                domain = cookie.get('domain', '')
                path = cookie.get('path', '/')
                secure = cookie.get('secure', False)
                httpOnly = cookie.get('httpOnly', False)
                
                if name and value:
                    clean_domain = domain.lstrip('.')
                    session.cookies.set(
                        name, value, domain=clean_domain, path=path,
                        secure=secure, rest={'HttpOnly': httpOnly} if httpOnly else {}
                    )
                    cookie_count += 1
            
            self.logger.info(f"Sesión autenticada generada ({cookie_count} cookies)")
            
            # 5. Persistencia del Driver
            # Si creamos un driver temporal, LO GUARDAMOS como el driver principal.
            # Esto evita que se cierre y permite que el 'Form Injection' lo use después.
            if self.driver is None and temp_driver is not None:
                self.logger.info("Promoviendo navegador actual a navegador principal del robot.")
                self.driver = temp_driver
                temp_driver = None # Anular temp para que el finally no lo cierre
                
            return session
        
        except Exception as e:
            self.logger.error(f"Error en gestión de sesión: {str(e)}")
            return None
        finally:
            # Solo cerramos temp_driver si FALLÓ y no se promovió a self.driver
            if temp_driver:
                try:
                    self.logger.info("Cerrando navegador temporal (error en proceso)...")
                    temp_driver.quit()
                except: pass
    
    def _create_temp_driver(self):
        """Crea un driver temporal solo para obtener cookies, sin afectar el driver principal"""
        return self._setup_driver_internal(headless=True)
    
    def _setup_driver_internal(self, headless=True):
        """Método interno para configurar el driver sin asignarlo a self.driver"""
        try:
            chrome_options = Options()
            
            if headless:
                chrome_options.add_argument("--headless")
            
            # [FIX COMPLETO] Configuraciones agresivas para entornos corporativos restrictivos
            # Estas opciones resuelven el error "DevToolsActivePort file doesn't exist"
            
            if headless:
                 # Modo headless nuevo (más estable)
                 chrome_options.add_argument("--headless=new")
                 # [SIMULACION ZOOM OUT] Usar resolución 2K (2560x1440)
                 # Esto equivale visualmente a un zoom del 75% en una pantalla 1080p
                 # 1920 / 0.75 = 2560 | 1080 / 0.75 = 1440
                 chrome_options.add_argument("--window-size=2560,1440")
                 self.logger.info("🔧 Modo Headless: Resolución 2K activada (Simula Zoom 75%)")
            else:
                 # Modo visible: 1080p estándar
                 chrome_options.add_argument("--window-size=1920,1080")

            # Deshabilitar sandbox completamente (crítico en entornos corporativos)
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-setuid-sandbox")
            
            # Deshabilitar uso de memoria compartida (evita bloqueos de antivirus)
            chrome_options.add_argument("--disable-dev-shm-usage")
            
            # Deshabilitar GPU completamente (evita crashes de renderizado)
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--disable-software-rasterizer")
            chrome_options.add_argument("--disable-gpu-sandbox")
            
            # Configurar directorio temporal explícito
            import tempfile
            temp_dir = os.path.join(tempfile.gettempdir(), "chrome_automation_temp")
            os.makedirs(temp_dir, exist_ok=True)
            chrome_options.add_argument(f"--disk-cache-dir={temp_dir}")
            
            # Tamaño de ventana y características
            # chrome_options.add_argument("--window-size=1920,1080") # MOVIDO a lógica condicional arriba
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            
            # Permitir orígenes remotos (necesario para versiones nuevas de Chrome)
            chrome_options.add_argument("--remote-allow-origins=*")
            
            # Deshabilitar extensiones y plugins
            chrome_options.add_argument("--disable-extensions")
            chrome_options.add_argument("--disable-plugins")
            chrome_options.add_argument("--disable-plugins-discovery")
            
            # Configuraciones de inicio
            chrome_options.add_argument("--no-first-run")
            chrome_options.add_argument("--no-default-browser-check")
            chrome_options.add_argument("--disable-default-apps")
            
            # Optimizaciones de rendimiento
            chrome_options.add_argument("--disable-background-timer-throttling")
            chrome_options.add_argument("--disable-backgrounding-occluded-windows")
            chrome_options.add_argument("--disable-renderer-backgrounding")
            chrome_options.add_argument("--disable-background-networking")
            
            # Recuperación de crashes
            chrome_options.add_argument("--disable-crash-reporter")
            chrome_options.add_argument("--disable-breakpad")
            
            # Usar perfil persistente de Selenium con ruta absoluta
            profile_dir = get_relative_path("chrome_selenium_profile")
            # Convertir a ruta absoluta y normalizar
            profile_dir = os.path.abspath(profile_dir)
            os.makedirs(profile_dir, exist_ok=True)
            
            # IMPORTANTE: Usar comillas si la ruta tiene espacios
            chrome_options.add_argument(f"--user-data-dir={profile_dir}")
            chrome_options.add_argument("--profile-directory=selenium_profile")
            
            # [FIX CRÍTICO] Usar puerto de depuración remoto ÚNICO para evitar conflictos
            # Esto permite que el robot funcione SIN cerrar otras pestañas de Chrome
            # Cada instancia del robot usará el puerto 9222, pero con perfil aislado
            chrome_options.add_argument("--remote-debugging-port=9222")

            
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            # [SOLUCION CORPORATIVA] Permitir usar Chrome portable si existe
            # Esto evita restricciones de Chrome corporativo
            portable_chrome_path = get_relative_path("chrome-win64/chrome.exe")
            if os.path.exists(portable_chrome_path):
                chrome_options.binary_location = portable_chrome_path
                self.logger.info(f"✅ Usando Chrome PORTABLE: {portable_chrome_path}")
            else:
                self.logger.info("ℹ️ Usando Chrome del sistema (puede tener restricciones corporativas)")
            
            # Configurar ruta del chromedriver - SIEMPRE usar el local
            chromedriver_path = get_relative_path("2. ChromeDriver/chromedriver.exe")
            if os.path.exists(chromedriver_path):
                service = Service(chromedriver_path)
                self.logger.info("Usando chromedriver.exe local")
            else:
                # Si no existe el local, mostrar error claro
                error_msg = f"No se encontró chromedriver.exe en: {chromedriver_path}"
                self.logger.error(error_msg)
                raise FileNotFoundError(error_msg)
            
            driver = webdriver.Chrome(service=service, options=chrome_options)
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            return driver
            
        except Exception as e:
            self.logger.error(f"Error al configurar el driver: {str(e)}")
            raise
    
    def _configure_google_headers(self, session):
        """
        Configura encabezados de autenticación (SAPISIDHASH) basados en las cookies.
        Usa el mismo método que en test_connection.py para garantizar compatibilidad.
        """
        apps_script_url = self.config.get('apps_script_config', {}).get('web_app_url')
        if not apps_script_url:
            self.logger.warning("No se encontró URL de Apps Script en la configuración")
            return
        
        # Extraer el origin de la URL del Apps Script
        # Ejemplo: https://script.google.com/a/macros/bbva.com/s/... -> https://script.google.com
        try:
            from urllib.parse import urlparse
            parsed_url = urlparse(apps_script_url)
            origin = f"{parsed_url.scheme}://{parsed_url.netloc}"
        except Exception:
            origin = "https://script.google.com"
        
        # Buscar cookie SAPISID en diferentes dominios
        sapisid = None
        for domain in [".google.com", ".bbva.com", ""]:
            sapisid = session.cookies.get("SAPISID", domain=domain) or \
                     session.cookies.get("__Secure-3PSID", domain=domain)
            if sapisid:
                break
        
        # Si no se encuentra, buscar sin especificar dominio
        if not sapisid:
            for cookie_name in ["SAPISID", "__Secure-3PSID"]:
                for cookie in session.cookies:
                    if cookie.name == cookie_name:
                        sapisid = cookie.value
                        break
                if sapisid:
                    break
        
        if not sapisid:
            self.logger.warning("No se encontró cookie SAPISID para construir SAPISIDHASH")
            return False
        
        # Calcular SAPISIDHASH (mismo método que en test_connection.py)
        timestamp = str(int(time.time()))
        input_str = f"{timestamp} {sapisid} {origin}"
        hash_str = hashlib.sha1(input_str.encode("utf-8")).hexdigest()
        sapisid_hash = f"{timestamp}_{hash_str}"
        
        session.headers.update({
            "Authorization": f"SAPISIDHASH {sapisid_hash}",
            "X-Origin": origin,
            "Referer": apps_script_url,
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        })
        
        self.logger.info("Encabezados SAPISIDHASH configurados para sesión autenticada")
        return True
    
    def add_timestamp_to_image(self, image_path, timestamp, allow_magnification=False):
        """
        Agrega fecha y hora a la imagen y la redimensiona para Google Sheets
        
        Args:
            image_path (str): Ruta de la imagen
            timestamp (str): Texto de fecha y hora
            allow_magnification (bool): Si True, permite zoom 2x para listas largas (verticales).
        """
        try:
            # Abrir la imagen
            with Image.open(image_path) as img:
                # Convertir a RGBA si es necesario
                if img.mode != 'RGBA':
                    img = img.convert('RGBA')
                
                # Redimensionar imagen para Google Sheets (máximo 1.0M píxeles estricto)
                # Apps Script rechaza inserciones de más de 1 Millón de píxeles o 2MB.
                # Bajamos a 900,000 para tener margen de seguridad.
                max_pixels = 900000 
                current_pixels = img.width * img.height
                
                # [NUEVO] Magnificación Inteligente para Listas Largas
                # SOLO si se permite explícitamente (para evitar zoom en capturas simples verticales)
                if allow_magnification:
                    aspect_ratio = img.height / img.width
                    if aspect_ratio > 2.0: # Es más del doble de alta que de ancha
                        self.logger.info(f"🔎 Lista larga detectada (Ratio {aspect_ratio:.1f}). Magnificando 2x para legibilidad...")
                        new_w = int(img.width * 2)
                        new_h = int(img.height * 2)
                        # Resamplear con alta calidad
                        img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
                        self.logger.info(f"✨ Imagen magnificada a {img.width}x{img.height}")
                        
                        # Recalcular píxeles
                        current_pixels = img.width * img.height
                else:
                    pass # No magnificar tareas simples/focus normal

                if current_pixels > max_pixels:
                    # Calcular factor de escala de reducción (si nos pasamos de 2.0MP)
                    scale_factor = (max_pixels / current_pixels) ** 0.5
                    new_width = int(img.width * scale_factor)
                    new_height = int(img.height * scale_factor)
                    
                    # Redimensionar manteniendo proporción
                    img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                    self.logger.info(f"Imagen ajustada a límite 2.0MP para asegurar inserción flotante: {img.width}x{img.height}")
                
                # Crear una nueva imagen con transparencia para el texto
                txt_layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
                draw = ImageDraw.Draw(txt_layer)
                
                # Configurar fuente (usar fuente del sistema o una por defecto)
                try:
                    # Intentar usar una fuente del sistema
                    font = ImageFont.truetype("arial.ttf", 24)
                except:
                    # Usar fuente por defecto
                    font = ImageFont.load_default()
                
                # Calcular posición (esquina inferior derecha)
                bbox = draw.textbbox((0, 0), timestamp, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                
                x = img.width - text_width - 20
                # [MODIFICADO] Posición Y abajo para no tapar título del modal
                y = img.height - text_height - 20
                
                # Dibujar fondo semi-transparente
                padding = 10
                draw.rectangle(
                    [x - padding, y - padding, x + text_width + padding, y + text_height + padding],
                    fill=(0, 0, 0, 128)
                )
                
                # Dibujar texto
                draw.text((x, y), timestamp, font=font, fill=(255, 255, 255, 255))
                
                # Combinar imágenes
                result = Image.alpha_composite(img, txt_layer)
                
                # [OPTIMIZACIÓN] Convertir a 8-bit (Paleta) para reducir tamaño drásticamente
                # Mantiene la extensión .png pero reduce el peso de MB a KB (similar a JPEG)
                # method=2 (Fast Octree) es rápido y bueno para capturas de pantalla
                optimized_result = result.convert('RGB').quantize(colors=256, method=2)
                
                # Guardar en la MISMA ruta (sobreescribir)
                optimized_result.save(image_path, 'PNG', optimize=True)
                
                self.logger.info(f"Imagen optimizada (8-bit) y guardada: {os.path.basename(image_path)}")
                
                self.logger.info(f"Timestamp agregado a la imagen: {timestamp}")
                
        except Exception as e:
            self.logger.error(f"Error al agregar timestamp a la imagen: {str(e)}")
    
    def take_screenshot(self, url, filename=None, wait_time=3, headless=True):
        """
        Toma una captura de pantalla de la URL especificada.
        Abre cada URL en una nueva pestaña para mantener la sesión y las cookies.
        
        Args:
            url (str): URL de la página a capturar
            filename (str): Nombre del archivo (opcional)
            wait_time (int): Tiempo de espera en segundos para cargar la página
            headless (bool): Si ejecutar en modo headless
        """
        original_window_handle = None
        new_window_handle = None
        
        try:
            # Inicializar driver si no existe
            if self.driver is None:
                self._setup_driver(headless)
            
            # Guardar el handle de la pestaña actual (si existe)
            try:
                original_window_handle = self.driver.current_window_handle
            except Exception:
                # Si no hay pestaña actual, será None
                pass
            
            self.logger.info(f"Abriendo URL en nueva pestaña: {url}")
            
            # Abrir nueva pestaña
            self.driver.switch_to.new_window('tab')
            
            # Obtener el handle de la nueva pestaña
            new_window_handle = self.driver.current_window_handle
            
            # Navegar a la URL en la nueva pestaña
            self.driver.get(url)
            
            # Esperar a que la página cargue
            time.sleep(wait_time)
            
            # Esperar a que el body esté presente
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Generar nombre de archivo si no se proporciona
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{timestamp}.png"
            
            # Asegurar que el archivo tenga extensión .png
            if not filename.endswith('.png'):
                filename += '.png'
            
            # Ruta completa del archivo - usar carpeta 4. Images
            output_folder = get_relative_path("4. Images")
            # Crear carpeta si no existe
            if not os.path.exists(output_folder):
                os.makedirs(output_folder)
            file_path = os.path.join(output_folder, filename)
            
            # Tomar captura de pantalla (captura la pestaña activa actual)
            self.driver.save_screenshot(file_path)
            
            # Obtener timestamp actual
            current_time = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            # Agregar timestamp con magnificación PERMITIDA (es una lista larga)
            self.add_timestamp_to_image(file_path, current_time, allow_magnification=True)
            self.logger.info(f"Captura guardada: {file_path}")
            
            # Cerrar la pestaña actual (la nueva pestaña)
            try:
                self.driver.close()
            except Exception as e:
                self.logger.warning(f"No se pudo cerrar la pestaña: {e}")
            
            # Volver a la pestaña original si existe
            if original_window_handle:
                try:
                    self.driver.switch_to.window(original_window_handle)
                except Exception as e:
                    self.logger.warning(f"No se pudo volver a la pestaña original: {e}")
                    # Si no se puede volver, cambiar a la primera pestaña disponible
                    try:
                        handles = self.driver.window_handles
                        if handles:
                            self.driver.switch_to.window(handles[0])
                    except Exception:
                        pass
            
            return file_path
            
        except Exception as e:
            self.logger.error(f"Error al tomar captura de {url}: {str(e)}")
            
            # Intentar limpiar: cerrar la pestaña nueva si se abrió y volver a la original
            try:
                if new_window_handle and new_window_handle in self.driver.window_handles:
                    self.driver.switch_to.window(new_window_handle)
                    self.driver.close()
                if original_window_handle and original_window_handle in self.driver.window_handles:
                    self.driver.switch_to.window(original_window_handle)
                elif self.driver.window_handles:
                    # Si no hay pestaña original, usar la primera disponible
                    self.driver.switch_to.window(self.driver.window_handles[0])
            except Exception:
                pass
            
            return None
    
    # ========== FUNCIONES AUXILIARES PARA FUNCIONALIDADES AVANZADAS ==========
    
    def _build_focus_selectors(self, target_name, target_type):
        """Genera una lista de selectores XPath/CSS para distintos tipos de elementos."""
        safe_name = target_name.replace('"', '\\"')
        selectors = []
        
        # Selectores comunes en Google Drive
        selectors.extend([
            f'//*[@aria-label="{safe_name}"]',
            f'//*[@data-tooltip="{safe_name}"]',
            f'//*[@role="gridcell"]//*[@aria-label="{safe_name}"]',
            f'//*[@role="row"]//*[@aria-label="{safe_name}"]',
            f'//*[@role="gridcell"]//*[text()="{safe_name}"]',
            f'//*[@role="row"]//*[text()="{safe_name}"]',
            f'//*[text()="{safe_name}"]',
            f'//*[contains(normalize-space(text()), "{safe_name}")]',
            # Selectores específicos para Google Drive con "span"
            f'//span[text()="{safe_name}"]',
            f'//div[text()="{safe_name}"]'
        ])
        
        # Selectores adicionales según tipo
        if target_type.lower() == "carpeta":
            selectors.insert(0, f'//div[@role="gridcell"]//div[@aria-label="{safe_name}"]')
            selectors.insert(1, f'//div[@role="gridcell"]//span[text()="{safe_name}"]') # Drive List View
        elif target_type.lower() in ("sheet", "hoja", "google sheets", "gsheet"):
            selectors.insert(0, f'//div[contains(@data-tooltip, "{safe_name}") and contains(@data-tooltip, ".gsheet")]')
            selectors.insert(1, f'//div[contains(@data-tooltip, "{safe_name}") and (contains(@data-tooltip, "Google Sheets") or contains(@data-tooltip, "Hoja de cálculo"))]')
        elif target_type.lower() in ("excel", "xlsx", "xls"):
            selectors.insert(0, f'//div[contains(@data-tooltip, "{safe_name}") and (contains(@data-tooltip, ".xlsx") or contains(@data-tooltip, ".xls") or contains(@data-tooltip, "Microsoft Excel"))]')
        elif target_type.lower() in ("pdf"):
            selectors.insert(0, f'//div[contains(@data-tooltip, "{safe_name}") and (contains(@data-tooltip, ".pdf") or contains(@data-tooltip, "PDF"))]')
        elif target_type.lower() in ("archivo", "file"):
            selectors.insert(0, f'//div[contains(@data-tooltip, "{safe_name}")]')
        
        return selectors
    
    def _find_visible_element(self, driver, selectors):
        """Devuelve el primer elemento visible que coincida con los selectores."""
        for selector in selectors:
            try:
                elements = driver.find_elements(By.XPATH, selector)
                for element in elements:
                    if element.is_displayed():
                        return element
            except Exception:
                continue
        return None
    
    def _focus_on_target_element(self, driver, target_name, target_type="archivo", max_scrolls=15):
        """Desplaza la vista hasta que el elemento objetivo sea visible y centrado."""
        selectors = self._build_focus_selectors(target_name, target_type)
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(0.3)
        
        for scroll_attempt in range(max_scrolls):
            # 1. Intentar con selectores estándar
            element = self._find_visible_element(driver, selectors)
            
            # 2. [FALLBACK] Estrategia "Control + F" (Búsqueda de texto por JS)
            # Si no se encuentra con selectores, buscar nodo de texto exacto
            if not element:
                try:
                    js_search = """
                    function findByText(searchTerm) {
                        const termLower = searchTerm.toLowerCase();
                        const walker = document.createTreeWalker(
                            document.body,
                            NodeFilter.SHOW_TEXT,
                            { acceptNode: function(node) {
                                // Ignorar nodos ocultos (simple check)
                                if (node.parentElement.offsetParent === null) return NodeFilter.FILTER_REJECT;
                                if (node.nodeValue.trim() === '') return NodeFilter.FILTER_REJECT;
                                return NodeFilter.FILTER_ACCEPT;
                            }}
                        );
                        
                        let candidates = [];
                        let node;
                        while(node = walker.nextNode()) {
                            let val = node.nodeValue.trim();
                            if (val.length > 2) candidates.push(val); // Guardar candidatos para debug
                            
                            if (node.nodeValue.toLowerCase().includes(termLower)) {
                                return {found: true, element: node.parentElement}; 
                            }
                        }
                        return {found: false, candidates: candidates.slice(0, 50)}; // Retornar primeros 50 candidatos
                    }
                    return findByText(arguments[0]);
                    """
                    result = driver.execute_script(js_search, target_name)
                    
                    if result and result.get('found'):
                        element = result.get('element')
                    # Ya no necesitamos logs de debug si el usuario confirmó que lo encuentra
                        
                except Exception:
                    pass

            if element:
                try:
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center', inline: 'nearest'});", element)
                    time.sleep(0.5)
                    # Aplicar estilo visual (Solo borde rojo grueso)
                    driver.execute_script("""
                        arguments[0].style.border = '5px solid #ff0000';
                        arguments[0].style.display = 'inline-block'; // Asegurar que acepte border
                        arguments[0].style.zIndex = '9999';
                    """, element)
                    return element
                except:
                    # Si el elemento se vuelve obsoleto (stale), intentar buscar de nuevo en la siguiente iteración
                    pass
            
            # Scroll incremental
            driver.execute_script("window.scrollBy(0, window.innerHeight * 1.5);")
            time.sleep(0.3)
        
        return None

    def _highlight_element(self, driver, element, color='#ff5252', width='4px'):
        """Dibuja un borde de color alrededor del elemento."""
        try:
            driver.execute_script(f"arguments[0].style.outline='{width} solid {color}'; arguments[0].style.outlineOffset='2px';", element)
            return True
        except:
            return False

    def _ensure_details_panel_closed(self, driver):
        """
        Asegura que el panel de detalles esté CERRADO (Estrategia Nuclear v2).
        Loop de verificación + Cierre Forzado.
        Si despues de intentos sigue abierto, lo oculta con CSS.
        """
        max_attempts = 3
        try:
            self.logger.info("🔒 Iniciando ciclo de cierre de panel lateral...")
            for attempt in range(max_attempts):
                # 1. Verificar estado real JS
                panel_status = driver.execute_script("""
                    const panel = document.querySelector('div[role="complementary"]') || document.querySelector('.a-q-vw'); // Clase común en Drive
                    if (panel) {
                        const rect = panel.getBoundingClientRect();
                        const style = window.getComputedStyle(panel);
                        const isVisible = rect.width > 0 && rect.height > 0 && 
                                         style.display !== 'none' && 
                                         style.visibility !== 'hidden' &&
                                         rect.right > 0 && rect.left < window.innerWidth;
                        if (isVisible) return { open: true };
                    }
                    return { open: false };
                """)
                
                if not panel_status or not panel_status.get('open'):
                    self.logger.info("🔒 Panel lateral cerrado correctamente.")
                    return # ÉXITO
                
                self.logger.info(f"🔒 Intento {attempt+1}: Panel DETECTADO ABIERTO. Intentando cerrar...")
                
                # INTENTO A: Botón 'X' (Más agresivo)
                try:
                    # Selectores ampliados para la X
                    x_selectors = [
                        "//div[@role='complementary']//div[@role='button'][@aria-label='Cerrar']",
                        "//div[@role='complementary']//div[@role='button'][@aria-label='Close']",
                        "//div[@role='button'][contains(@aria-label, 'Cerrar detalles')]",
                        "//div[@role='button'][contains(@aria-label, 'Hide details')]",
                        "//div[@role='button'][@aria-label='Cerrar']",
                        "//div[@role='button'][@data-tooltip='Cerrar']",
                        # Selector genérico para botón en la esquina superior derecha del panel
                        "//div[@role='complementary']//div[@role='button'][descendant::svg][1]" 
                    ]
                    
                    for selector in x_selectors:
                        try:
                            close_btn = driver.find_element(By.XPATH, selector)
                            if close_btn.is_displayed():
                                self.logger.info(f"🔒 Click en botón X con selector: {selector}")
                                driver.execute_script("arguments[0].click();", close_btn)
                                time.sleep(1)
                                break
                        except:
                            continue
                except:
                    pass

                # INTENTO B: ESCAPE GLOBAL (Target BODY)
                if attempt > 0:
                    try:
                        driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.ESCAPE)
                        time.sleep(0.5)
                    except:
                        pass
                
                # INTENTO C: Botón 'i' activo
                try:
                    active_toggle = driver.find_element(By.XPATH, "//div[@role='button'][contains(@aria-label, 'detalles') and @aria-pressed='true']")
                    driver.execute_script("arguments[0].click();", active_toggle)
                    time.sleep(0.5)
                except:
                    pass
                    
            #NUCLEAR OPTION: CSS HIDE (Reforzado)
            self.logger.warning("⚠️ El panel se resiste. Aplicando ocultamiento forzoso por CSS.")
            driver.execute_script("""
                const selectors = ['div[role="complementary"]', '.a-q-vw', 'div[aria-label="Panel lateral"]'];
                selectors.forEach(sel => {
                    const el = document.querySelector(sel);
                    if (el) { 
                        el.style.display = 'none'; 
                        el.style.visibility = 'hidden';
                        el.style.width = '0px';
                    }
                });
            """)
            
        except Exception as e:
            self.logger.warning(f"⚠️ Error en lógica de cierre de panel: {e}")

    
    def _toggle_details_panel(self, driver):
        """Abre el panel de detalles haciendo click en el botón 'i' (información)."""
        try:
            # Verificar si el panel ya está abierto
            panel_status = driver.execute_script("""
                const panel = document.querySelector('div[role="complementary"]');
                if (panel) {
                    const rect = panel.getBoundingClientRect();
                    const style = window.getComputedStyle(panel);
                    const isVisible = rect.width > 0 && rect.height > 0 && 
                                     style.display !== 'none' && 
                                     style.visibility !== 'hidden' &&
                                     rect.right > 0 && rect.left < window.innerWidth;
                    if (isVisible) {
                        return { open: true };
                    }
                }
                return { open: false };
            """)
            
            if panel_status and panel_status.get('open'):
                return True
            
            # Buscar el botón de detalles (selector 5 que funciona)
            try:
                details_button = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, "//div[@role='button' and contains(@aria-label, 'Ver detalles')]"))
                )
            except Exception:
                # Fallback
                button_selectors = [
                    "//div[@role='button' and contains(@aria-label, 'View details')]",
                    "//div[@role='button' and contains(@aria-label, 'Detalles')]",
                ]
                details_button = None
                for selector in button_selectors:
                    try:
                        details_button = WebDriverWait(driver, 3).until(
                            EC.element_to_be_clickable((By.XPATH, selector))
                        )
                        break
                    except Exception:
                        continue
            
            if not details_button:
                return False
            
            # Hacer click
            ActionChains(driver).move_to_element(details_button).pause(0.3).click().perform()
            time.sleep(1.5)
            return True
            
        except Exception as e:
            self.logger.warning(f"Error al abrir panel de detalles: {e}")
            return False
    
    def _select_activity_tab(self, driver):
        """Asegura que la pestaña 'Actividad' esté activa en el panel lateral."""
        time.sleep(2)
        max_attempts = 15
        for attempt in range(max_attempts):
            try:
                tab_found = driver.execute_script("""
                    const panel = document.querySelector('div[role="complementary"]');
                    if (!panel) return { found: false };
                    
                    let tabs = [];
                    let tablist = panel.querySelector('div[role="tablist"]');
                    if (tablist) {
                        tabs = Array.from(tablist.querySelectorAll('[role="tab"]'));
                    }
                    
                    if (tabs.length === 0) {
                        // [FALLBACK GLOBAL] Si no encuentra tabs en el panel, buscar en todo el documento
                        const allTabs = document.querySelectorAll('[role="tab"]');
                        if (allTabs.length > 0) {
                            tabs = Array.from(allTabs);
                        } else {
                            // Búsqueda por texto global (peligroso pero necesario si no hay roles)
                            const candidates = document.querySelectorAll('div, span, button');
                            let debug_candidates = [];
                            for (let el of candidates) {
                                const t = (el.textContent || '').trim().toLowerCase();
                                if (t.length > 0 && t.length < 20) {
                                    debug_candidates.push(t);
                                    if (t === 'actividad' || t === 'activity') {
                                        tabs.push(el);
                                    }
                                }
                                if (debug_candidates.length > 50) break; 
                            }
                            if (tabs.length === 0) {
                                return { found: false, debug_reason: 'global_text_search_failed', debug_candidates: debug_candidates };
                            }
                        }
                    }
                    
                    for (let i = 0; i < tabs.length; i++) {
                        const tab = tabs[i];
                        const text = (tab.textContent || tab.innerText || '').trim().toLowerCase();
                        if (text.includes('actividad') || text === 'activity') {
                            // Verificación de visibilidad relajada
                            const rect = tab.getBoundingClientRect();
                            const isVisible = rect.width > 0 && rect.height > 0;
                            
                            // Verificar si ya está seleccionado
                            const isSelected = tab.getAttribute('aria-selected') === 'true';
                            
                            return { found: true, element: tab, isSelected: isSelected, debug_text: text, debug_visible: isVisible };
                        }
                    }
                    return { found: false, debug_reason: 'no_tabs_match_after_global', debug_tabs_count: tabs.length };
                """)
                
                if tab_found and tab_found.get('found'):
                    # Si ya está seleccionado, perfecto
                    if tab_found.get('isSelected'):
                        self.logger.info("✅ [TAB] Pestaña 'Actividad' YA estaba seleccionada.")
                        return True
                        
                    tab_element = tab_found['element']
                    self.logger.info(f"🖱️ [TAB] Click en pestaña 'Actividad' (Texto: {tab_found.get('debug_text')})")
                    driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", tab_element)
                    time.sleep(0.5)
                    driver.execute_script("arguments[0].click();", tab_element)
                    time.sleep(1)
                    driver.execute_script("arguments[0].click();", tab_element)
                    time.sleep(3)
                    return True
                else:
                    self.logger.warning(f"⚠️ [TAB DEBUG] No se encontró pestaña 'Actividad'. Info: {tab_found}")
            except Exception as e:
                self.logger.error(f"❌ [TAB ERROR] {e}")
                if attempt < max_attempts - 1:
                    time.sleep(1)
        
        return False

    def _select_details_tab(self, driver):
        """Asegura que la pestaña 'Detalles' esté activa en el panel lateral."""
        time.sleep(2)
        max_attempts = 15
        for attempt in range(max_attempts):
            try:
                tab_found = driver.execute_script("""
                    const panel = document.querySelector('div[role="complementary"]');
                    if (!panel) return { found: false };
                    
                    let tabs = [];
                    let tablist = panel.querySelector('div[role="tablist"]');
                    if (tablist) {
                        tabs = Array.from(tablist.querySelectorAll('[role="tab"]'));
                    }
                    
                    // Fallback: buscar divs que parezcan tabs si no hay tablist claro
                    if (tabs.length === 0) {
                        // [FALLBACK GLOBAL]
                        const allTabs = document.querySelectorAll('[role="tab"]');
                        if (allTabs.length > 0) {
                            tabs = Array.from(allTabs);
                        } else {
                            // Text search global
                            const candidates = document.querySelectorAll('div, span, button');
                            for (let el of candidates) {
                                const t = (el.textContent || '').trim().toLowerCase();
                                if (t === 'detalles' || t === 'details') {
                                    tabs.push(el);
                                }
                            }
                        }
                    }
                    
                    for (let i = 0; i < tabs.length; i++) {
                        const tab = tabs[i];
                        const text = (tab.textContent || tab.innerText || '').trim().toLowerCase();
                        if (text.includes('detalles') || text === 'details') {
                             // Verificación de visibilidad relajada
                            const rect = tab.getBoundingClientRect();
                            const isVisible = rect.width > 0 && rect.height > 0;
                            
                            // Verificar si ya está seleccionado
                            const isSelected = tab.getAttribute('aria-selected') === 'true';
                            
                            return { found: true, element: tab, isSelected: isSelected, debug_text: text };
                        }
                    }
                    return { found: false };
                """)
                
                if tab_found and tab_found.get('found'):
                    # Si ya está seleccionado, perfecto
                    if tab_found.get('isSelected'):
                        self.logger.info("✅ [TAB] Pestaña 'Detalles' YA estaba seleccionada.")
                        return True
                        
                    tab_element = tab_found['element']
                    self.logger.info(f"🖱️ [TAB] Click en pestaña 'Detalles' (Texto: {tab_found.get('debug_text')})")
                    driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", tab_element)
                    time.sleep(0.5)
                    driver.execute_script("arguments[0].click();", tab_element)
                    time.sleep(1)
                    # Doble click por seguridad
                    driver.execute_script("arguments[0].click();", tab_element)
                    time.sleep(2)
                    return True
                else:
                    self.logger.warning("⚠️ [TAB DEBUG] No se encontró pestaña 'Detalles'.")
            except Exception as e:
                self.logger.error(f"❌ [TAB ERROR] {e}")
                if attempt < max_attempts - 1:
                    time.sleep(1)
        
        return False
    
    def _find_share_button(self, driver):
        """Encuentra el botón de compartir.
        MODIFICADO: Prioriza el botón de compartir de la CARPETA/PÁGINA (toolbar superior)
        sobre los botones de archivos individuales.
        """
        # [FIX CRÍTICO] Primero buscar el botón de compartir de la CARPETA en el toolbar superior
        # Esto evita que capture el botón del primer archivo cuando estamos en una carpeta
        # NOTA: Google Drive usa div[role="button"] para el botón "Compartida" de carpetas
        folder_share_selectors = [
        # CORRECTO: Botón "Compartir" en toolbar superior (con icono de persona)
        # Este es el botón que abre el modal con pestañas Todos/Compartida con/Miembros
        "//div[@role='button'][contains(@aria-label, 'Compartir')]",
        "//div[@role='button'][contains(@aria-label, 'Share')]",
        "//button[contains(@aria-label, 'Compartir')]",
        "//button[contains(@aria-label, 'Share')]",
        # Botón con texto "Compartir" visible
        "//div[@role='button'][contains(., 'Compartir') and not(contains(., 'Compartida'))]",
        "//button[contains(., 'Compartir') and not(contains(., 'Compartida'))]",
        "//div[@role='button'][contains(., 'Share') and not(contains(., 'Shared'))]",
        "//button[contains(., 'Share') and not(contains(., 'Shared'))]",
    ]
        
        self.logger.info("🔍 Buscando botón de compartir de la CARPETA...")
        for selector in folder_share_selectors:
            try:
                button = driver.find_element(By.XPATH, selector)
                if button.is_displayed():
                    self.logger.info(f"✅ Encontrado botón de carpeta: {selector}")
                    return button
            except Exception:
                continue
        
        # Si no se encontró el botón de carpeta, buscar con JavaScript
        # Priorizar botones en la parte superior de la página
        try:
            share_button = driver.execute_script("""
            const buttons = document.querySelectorAll('button, div[role="button"]');
            let topButtons = [];
            let otherButtons = [];
            
            for (let btn of buttons) {
                const ariaLabel = (btn.getAttribute('aria-label') || '').toLowerCase();
                const tooltip = (btn.getAttribute('data-tooltip') || '').toLowerCase();
                const text = (btn.textContent || '').toLowerCase().trim();
                
                // Buscar "compartir" o "share" pero NO "compartida" o "shared"
                const hasShare = (ariaLabel.includes('compartir') && !ariaLabel.includes('compartida')) ||
                                (ariaLabel.includes('share') && !ariaLabel.includes('shared')) ||
                                (tooltip.includes('compartir') && !tooltip.includes('compartida')) ||
                                (tooltip.includes('share') && !tooltip.includes('shared')) ||
                                (text === 'compartir' || text === 'share');
                
                if (hasShare) {
                    const rect = btn.getBoundingClientRect();
                    if (rect.width > 0 && rect.height > 0) {
                        // Priorizar botones en la parte superior (Y < 200)
                        if (rect.top < 200) {
                            topButtons.push(btn);
                        } else {
                            otherButtons.push(btn);
                        }
                    }
                }
            }
            
            // Devolver primero los botones superiores (toolbar), luego otros
            if (topButtons.length > 0) {
                return topButtons[0];
            }
            if (otherButtons.length > 0) {
                return otherButtons[0];
            }
            return null;
        """)
            
            if share_button:
                self.logger.info("✅ Encontrado botón de compartir con JavaScript")
                return share_button
        except Exception as e:
            self.logger.warning(f"Error buscando botón con JavaScript: {e}")
        
        self.logger.warning("⚠️ No se encontró botón de compartir")
        return None
    
    def _open_share_modal(self, driver):
        """Abre el modal de compartir."""
        share_button = self._find_share_button(driver)
        if share_button:
            try:
                # Hacer scroll al botón para asegurar que esté visible
                driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", share_button)
                time.sleep(0.5)
                
                # Intentar clic con Actions (más realista que JavaScript)
                try:
                    from selenium.webdriver.common.action_chains import ActionChains
                    actions = ActionChains(driver)
                    actions.move_to_element(share_button).click().perform()
                    self.logger.info("🖱️ Clic en botón de compartir ejecutado (Actions)")
                except Exception as e:
                    self.logger.warning(f"⚠️ Clic con Actions falló, intentando con JavaScript: {e}")
                    # Fallback a JavaScript click
                    driver.execute_script("arguments[0].click();", share_button)
                    self.logger.info("🖱️ Clic en botón de compartir ejecutado (JavaScript)")
                
                # Esperar a que el modal aparezca
                time.sleep(2)
                
                # Verificar que el modal esté visible
                modal_visible = driver.execute_script("""
                    const modal = document.querySelector('div[role="dialog"]');
                    if (modal) {
                        const rect = modal.getBoundingClientRect();
                        return rect.width > 0 && rect.height > 0;
                    }
                    return false;
                """)
                
                if modal_visible:
                    self.logger.info("✅ Modal de compartir visible")
                    time.sleep(2)  # Esperar a que se cargue completamente
                    return True
                else:
                    self.logger.warning("⚠️ Modal no visible después de hacer clic")
                    time.sleep(4)  # Esperar más por si acaso
                    return True
                    
            except Exception as e:
                self.logger.error(f"Error abriendo modal: {e}")
                return False
        return False
    
    # ========== MÉTODOS PRINCIPALES DE FUNCIONALIDADES ==========
    
    def take_focus_screenshot(self, url, focus_target, filename=None, headless=True):
        """Captura con enfoque en un elemento específico (Simple).
        NOTA: Solo resalta el elemento con borde rojo. NO hace click.
        Esto evita abrir paneles laterales indeseados.
        """
        original_window_handle = None
        new_window_handle = None
        
        try:
            # Guardar ventana original
            if self.driver.window_handles:
                original_window_handle = self.driver.window_handles[0]
            
            # Abrir nueva pestaña
            self.driver.switch_to.new_window('tab')
            new_window_handle = self.driver.current_window_handle
            
            # Navegar a la URL
            self.driver.get(url)
            time.sleep(3)
            WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            
            # Enfocar el elemento (SOLO BUSCAR Y SCROLL, NO CLICK)
            # _focus_on_target_element internamente solo hace scroll y style.border
            target_element = self._focus_on_target_element(self.driver, focus_target)
            if not target_element:
                self.logger.warning(f"No se pudo encontrar el elemento: {focus_target}")
            
            # [CRÍTICO] Asegurar que el panel de detalles esté CERRADO
            self._ensure_details_panel_closed(self.driver)
            
            time.sleep(0.5)
            
            # Guardar captura
            output_folder = get_relative_path("4. Images")
            os.makedirs(output_folder, exist_ok=True)
            
            if not filename:
                filename = f"focus_{int(time.time())}.png"
            
            # Sanitizar nombre de archivo
            import re
            filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
            
            if not filename.endswith(".png"):
                filename += ".png"
            
            file_path = os.path.join(output_folder, filename)
            self.driver.save_screenshot(file_path)
            self.add_timestamp_to_image(file_path, datetime.now().strftime("%d/%m/%Y %H:%M:%S"))
            
            # Cerrar pestaña
            self.driver.close()
            if original_window_handle:
                self.driver.switch_to.window(original_window_handle)
            
            return file_path
            
        except Exception as e:
            self.logger.error(f"Error en take_focus_screenshot: {e}")
            try:
                if new_window_handle and new_window_handle in self.driver.window_handles:
                    self.driver.switch_to.window(new_window_handle)
                    self.driver.close()
                if original_window_handle and original_window_handle in self.driver.window_handles:
                    self.driver.switch_to.window(original_window_handle)
            except Exception:
                pass
            return None
    
    def take_focus_details_screenshot(self, url, focus_target, filename=None, headless=True):
        """
        Captura con enfoque y panel de detalles.
        NOTA: Asume que self.driver ya está inicializado (se inicializa en process_urls).
        """
        if self.driver is None:
            self.logger.error("❌ Driver no inicializado. Debe inicializarse en process_urls.")
            return None
        
        original_window_handle = None
        new_window_handle = None
        
        try:
            if self.driver.window_handles:
                original_window_handle = self.driver.window_handles[0]
            
            self.driver.switch_to.new_window('tab')
            new_window_handle = self.driver.current_window_handle
            
            self.driver.get(url)
            time.sleep(3)
            WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            
            # Enfocar elemento
            target_element = self._focus_on_target_element(self.driver, focus_target)
            if not target_element:
                self.logger.warning(f"No se pudo encontrar el elemento: {focus_target}")
            
            # [CRÍTICO] Hacer click EXPLÍCITO en el elemento ENCONTRADO para seleccionarlo
            # Esto es vital para que el panel de detalles muestre info de este elemento
            if target_element:
                try:
                    self.logger.info(f"🖱️ Haciendo CLICK explícito en: {focus_target}")
                    # Intento 1: ActionChains
                    ActionChains(self.driver).move_to_element(target_element).pause(0.2).click().perform()
                    time.sleep(0.5)
                    # Intento 2: JS Click (Refuerzo)
                    self.driver.execute_script("arguments[0].click();", target_element)
                    time.sleep(0.5)
                except Exception as e:
                    self.logger.warning(f"⚠️ Error al hacer click en el elemento: {e}")
            
            # Abrir panel de detalles
            if self._toggle_details_panel(self.driver):
                time.sleep(1.5)
                
                # Esperar a que cargue el panel (máximo 15 intentos)
                for attempt in range(15):
                    panel_has_data = self.driver.execute_script("""
                        const panel = document.querySelector('div[role="complementary"]');
                        if (!panel) return false;
                        const text = panel.textContent || '';
                        return text.length > 100 && !text.includes('Selecciona un elemento');
                    """)
                    if panel_has_data:
                        break
                    time.sleep(0.5)
                    if attempt == 5 or attempt == 10:
                        # Re-click en el elemento si el panel no carga
                        if target_element:
                            try:
                                self.logger.info("🔄 Re-intentando click para refrescar panel...")
                                if target_element:
                                    self.driver.execute_script("arguments[0].click();", target_element)
                            except Exception:
                                pass
                
                # [FIX CRÍTICO] Asegurar que la pestaña "Detalles" esté seleccionada
                # (Google Drive recuerda la última pestaña usada, así que podría estar en "Actividad")
                if self._select_details_tab(self.driver):
                    time.sleep(1.0)
            
            # Guardar captura
            output_folder = get_relative_path("4. Images")
            os.makedirs(output_folder, exist_ok=True)
            
            if not filename:
                filename = f"focus_details_{int(time.time())}.png"
            
            # Sanitizar nombre de archivo (remover caracteres inválidos)
            import re
            filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
            if not filename.endswith(".png"):
                filename += ".png"
            
            file_path = os.path.join(output_folder, filename)
            self.driver.save_screenshot(file_path)
            self.add_timestamp_to_image(file_path, datetime.now().strftime("%d/%m/%Y %H:%M:%S"))
            
            self.driver.close()
            if original_window_handle:
                self.driver.switch_to.window(original_window_handle)
            
            return file_path
            
        except Exception as e:
            self.logger.error(f"Error en take_focus_details_screenshot: {e}")
            try:
                if new_window_handle and new_window_handle in self.driver.window_handles:
                    self.driver.switch_to.window(new_window_handle)
                    self.driver.close()
                if original_window_handle and original_window_handle in self.driver.window_handles:
                    self.driver.switch_to.window(original_window_handle)
            except Exception:
                pass
            return None
    
    def take_focus_activity_screenshot(self, url, focus_target, filename=None, headless=True):
        """
        Captura con enfoque y panel de actividad.
        NOTA: Asume que self.driver ya está inicializado (se inicializa en process_urls).
        """
        if self.driver is None:
            self.logger.error("❌ Driver no inicializado. Debe inicializarse en process_urls.")
            return None
        
        original_window_handle = None
        new_window_handle = None
        
        try:
            if self.driver.window_handles:
                original_window_handle = self.driver.window_handles[0]
            
            self.driver.switch_to.new_window('tab')
            new_window_handle = self.driver.current_window_handle
            
            self.driver.get(url)
            time.sleep(3)
            WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            
            # Enfocar elemento
            target_element = self._focus_on_target_element(self.driver, focus_target)
            if not target_element:
                self.logger.warning(f"No se pudo encontrar el elemento: {focus_target}")
            
            # Seleccionar elemento
            if target_element:
                try:
                    self.logger.info(f"🖱️ Haciendo CLICK explícito en: {focus_target} (Activity)")
                    self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", target_element)
                    time.sleep(0.5)
                    ActionChains(self.driver).move_to_element(target_element).pause(0.3).click().perform()
                    time.sleep(0.8)
                    self.driver.execute_script("arguments[0].click();", target_element) # Click JS de refuerzo
                    time.sleep(0.8)
                except Exception as e:
                    self.logger.warning(f"⚠️ Error clic actividad: {e}")
            
            # Abrir panel
            if self._toggle_details_panel(self.driver):
                time.sleep(2)
                # Re-seleccionar elemento si es necesario
                target_element_after = self._focus_on_target_element(self.driver, focus_target, max_scrolls=3)
                if target_element_after:
                    try:
                        ActionChains(self.driver).move_to_element(target_element_after).pause(0.3).click().perform()
                        time.sleep(0.8)
                        self.driver.execute_script("arguments[0].click();", target_element_after)
                        time.sleep(0.8)
                        self.driver.execute_script("arguments[0].setAttribute('aria-selected', 'true');", target_element_after)
                    except Exception:
                        pass
                
                # Seleccionar pestaña Actividad
                if self._select_activity_tab(self.driver):
                    time.sleep(4)
            
            # Guardar captura
            output_folder = get_relative_path("4. Images")
            os.makedirs(output_folder, exist_ok=True)
            
            if not filename:
                filename = f"focus_activity_{int(time.time())}.png"
            
            # Sanitizar nombre de archivo (remover caracteres inválidos)
            import re
            filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
            
            if not filename.endswith(".png"):
                filename += ".png"
            
            file_path = os.path.join(output_folder, filename)
            # [FIX] Esperar 1 segundo antes de capturar para asegurar carga completa del panel de actividad
            time.sleep(1)
            self.driver.save_screenshot(file_path)
            self.add_timestamp_to_image(file_path, datetime.now().strftime("%d/%m/%Y %H:%M:%S"))
            
            self.driver.close()
            if original_window_handle:
                self.driver.switch_to.window(original_window_handle)
            
            return file_path
            
        except Exception as e:
            self.logger.error(f"Error en take_focus_activity_screenshot: {e}")
            try:
                if new_window_handle and new_window_handle in self.driver.window_handles:
                    self.driver.switch_to.window(new_window_handle)
                    self.driver.close()
                if original_window_handle and original_window_handle in self.driver.window_handles:
                    self.driver.switch_to.window(original_window_handle)
            except Exception:
                pass
            return None
    
    def take_share_list_screenshot(self, url, filename=None, headless=True):
        """
        Captura el modal de compartir mostrando la lista de usuarios con acceso.
        SIMPLIFICADO: Solo abre el modal y toma captura simple, sin zoom ni modificaciones.
        """
        if self.driver is None:
            self.logger.error("❌ Driver no inicializado. Debe inicializarse en process_urls.")
            return None
        
        original_window_handle = None
        new_window_handle = None
        
        try:
            if self.driver.window_handles:
                original_window_handle = self.driver.window_handles[0]
            
            self.driver.switch_to.new_window('tab')
            new_window_handle = self.driver.current_window_handle
            
            self.logger.info(f"🌐 Navegando a: {url}")
            self.driver.get(url)
            time.sleep(3)
            WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            
            # Buscar y hacer clic en el botón "Compartida"
            self.logger.info("🔍 Buscando botón 'Compartida' (Share)...")
            
            share_button_selectors = [
                "//div[@role='button' and @aria-label='Compartida']",
                "//div[@role='button' and @aria-label='Shared']",
                "//div[@role='button' and contains(@aria-label, 'Compartida')]",
                "//div[@role='button' and contains(@aria-label, 'Shared')]",
                "//button[@aria-label='Compartida']",
                "//button[@aria-label='Shared']",
                "//div[contains(@class, 'h-sb-Ic') and @aria-label='Compartida']",
                "//div[contains(@class, 'h-sb-Ic') and @aria-label='Shared']",
                "//div[@role='button']//svg[contains(@class, 'Q6yead')]/..",
            ]
            
            share_button = None
            for selector in share_button_selectors:
                try:
                    share_button = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    if share_button:
                        self.logger.info(f"✅ Botón 'Compartida' encontrado")
                        break
                except:
                    continue
            
            if not share_button:
                self.logger.error("❌ No se pudo encontrar el botón 'Compartida'")
                raise Exception("No se encontró el botón de compartir")
            
            # Hacer clic en el botón
            self.logger.info("🖱️ Haciendo clic en botón 'Compartida'...")
            share_button.click()
            time.sleep(2)  # Esperar a que se abra el modal
            
            # Esperar a que aparezca el modal
            self.logger.info("⏳ Esperando modal de compartir...")
            time.sleep(2)  # Tiempo para que cargue la lista
            
            # Guardar captura simple (sin zoom, sin modificaciones)
            output_folder = get_relative_path("4. Images")
            os.makedirs(output_folder, exist_ok=True)
            
            if not filename:
                filename = f"share_list_{int(time.time())}.png"
            if not filename.endswith(".png"):
                filename += ".png"
            
            file_path = os.path.join(output_folder, filename)
            
            self.logger.info(f"📸 Capturando modal de compartir (simple, sin zoom)...")
            self.driver.save_screenshot(file_path)
            self.add_timestamp_to_image(file_path, datetime.now().strftime("%d/%m/%Y %H:%M:%S"))
            
            self.logger.info(f"✅ Captura guardada: {filename}")
            
            # Cerrar modal (presionar ESC)
            try:
                from selenium.webdriver.common.keys import Keys
                from selenium.webdriver.common.action_chains import ActionChains
                ActionChains(self.driver).send_keys(Keys.ESCAPE).perform()
                time.sleep(0.5)
            except:
                pass
            
            # Cerrar pestaña
            self.driver.close()
            if original_window_handle:
                self.driver.switch_to.window(original_window_handle)
            
            return file_path
            
        except Exception as e:
            self.logger.error(f"❌ Error en take_share_list_screenshot: {e}")
            import traceback
            self.logger.error(traceback.format_exc())
            
            try:
                if new_window_handle and new_window_handle in self.driver.window_handles:
                    self.driver.switch_to.window(new_window_handle)
                    self.driver.close()
                if original_window_handle and original_window_handle in self.driver.window_handles:
                    self.driver.switch_to.window(original_window_handle)
            except Exception:
                pass
            return None
    def take_simple_screenshot(self, url, filename=None, headless=True):
        """
        Captura simple y ahorrativa. Carga la URL y toma la foto sin procesar nada más.
        Ideal para tareas rápidas donde no se necesita interacción con la página.
        """
        original_window_handle = None
        new_window_handle = None
        
        try:
            if self.driver.window_handles:
                original_window_handle = self.driver.window_handles[0]
            
            self.driver.switch_to.new_window('tab')
            new_window_handle = self.driver.current_window_handle
            
            self.driver.get(url)
            # Espera breve para asegurar carga visual básica
            time.sleep(4) 
            
            # Guardar captura
            output_folder = get_relative_path("4. Images")
            os.makedirs(output_folder, exist_ok=True)
            
            if not filename:
                filename = f"simple_{int(time.time())}.png"
            if not filename.endswith(".png"):
                filename += ".png"
            
            file_path = os.path.join(output_folder, filename)
            self.driver.save_screenshot(file_path)
            
            # Agregar timestamp SIN magnificación (ahorrativo)
            self.add_timestamp_to_image(file_path, datetime.now().strftime("%d/%m/%Y %H:%M:%S"), allow_magnification=False)
            
            self.driver.close()
            if original_window_handle:
                self.driver.switch_to.window(original_window_handle)
            
            return file_path
            
        except Exception as e:
            self.logger.error(f"Error en take_simple_screenshot: {e}")
            try:
                if new_window_handle and new_window_handle in self.driver.window_handles:
                    self.driver.switch_to.window(new_window_handle)
                    self.driver.close()
                if original_window_handle and original_window_handle in self.driver.window_handles:
                    self.driver.switch_to.window(original_window_handle)
            except Exception:
                pass
            return None

    def _find_share_button(self, driver):
        """Encuentra el botón de compartir usando múltiples estrategias."""
        # Estrategia 1: Selectores XPath comunes
        share_selectors = [
            "//button[contains(@aria-label, 'Compartir')]",
            "//button[contains(@aria-label, 'Share')]",
            "//div[@role='button'][contains(@aria-label, 'Compartir')]",
            "//div[@data-tooltip='Compartir']",
            "//div[@class='o-Yc-Wb']/div[2]", # Selector de grabación
        ]

        
        for selector in share_selectors:
            try:
                elements = driver.find_elements(By.XPATH, selector)
                for element in elements:
                    if element.is_displayed():
                        return element
            except Exception:
                continue
        
        # 3. Estrategia JavaScript búsqueda profunda
        try:
            share_button = driver.execute_script("""
                const buttons = document.querySelectorAll('button, div[role="button"]');
                for (let btn of buttons) {
                    const ariaLabel = (btn.getAttribute('aria-label') || '').toLowerCase();
                    const tooltip = (btn.getAttribute('data-tooltip') || '').toLowerCase();
                    if ((ariaLabel.includes('compartir') || ariaLabel.includes('share')) && !ariaLabel.includes('compartida')) {
                        const rect = btn.getBoundingClientRect();
                        if (rect.width > 0 && rect.height > 0) {
                            return btn;
                        }
                    }
                }
                return null;
            """)
            if share_button:
                return share_button
        except Exception:
            pass
        
        return None
    
    def _open_share_modal_via_menu(self, driver):
        """Intenta abrir el modal usando el menú de la carpeta (Título -> Compartir -> Compartir)."""
        try:
            self.logger.info("📂 Intentando abrir menú de carpeta (Estrategia Usuario)...")
            from selenium.webdriver.common.action_chains import ActionChains
            
            target_btn = None
            
            # Obtener nombre de la carpeta desde el título de la página
            # Ejemplo: "00_BC_Declaraciones de Impuestos - Google Drive" -> "00_BC_Declaraciones de Impuestos"
            page_title = driver.title
            folder_name = page_title.split(" - Google Drive")[0].strip()
            self.logger.info(f"📂 Nombre de carpeta detectado: {folder_name}")
            
            # Estrategia 1: Buscar botón/div que contenga EXACTAMENTE el nombre de la carpeta
            if folder_name:
                try:
                    # XPath para encontrar el texto del título y su contenedor clickeable
                    xpath_title = f"//div[@role='button'][contains(@aria-label, '{folder_name}')] | //h1[contains(text(), '{folder_name}')] | //div[text()='{folder_name}']"
                    candidates = driver.find_elements(By.XPATH, xpath_title)
                    for btn in candidates:
                        if btn.is_displayed():
                            target_btn = btn
                            self.logger.info("✓ Botón de título encontrado por nombre exacto")
                            break
                except:
                    pass

            # Estrategia 2: Fallback a selectores genéricos de menú
            if not target_btn:
                try:
                    buttons = driver.find_elements(By.XPATH, "//div[@role='button'][@aria-haspopup='true']")
                    for btn in buttons:
                        if btn.is_displayed():
                            target_btn = btn
                            break
                except:
                    pass

            if target_btn:
                self.logger.info("✓ Clic en título/menú de carpeta")
                # Asegurar visibilidad
                driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", target_btn)
                time.sleep(0.5)
                target_btn.click()
                time.sleep(1.5) # Esperar animación menú
                
                # 2. Buscar opción "Compartir" en el menú principal
                # Usamos XPath flexible para encontrar texto "Compartir" en items de menú
                share_items = driver.find_elements(By.XPATH, "//div[@role='menuitem']//div[contains(text(), 'Compartir')] | //div[@role='menuitem']//span[contains(text(), 'Compartir')]")
                
                valid_share_item = None
                for item in share_items:
                    if item.is_displayed():
                        valid_share_item = item
                        break
                
                if valid_share_item:
                    self.logger.info("✓ Opción 'Compartir' encontrada en menú")
                    # Mover mouse para desplegar submenú (hover)
                    actions = ActionChains(driver)
                    actions.move_to_element(valid_share_item).perform()
                    time.sleep(1.0) # Esperar submenú
                    
                    # 3. Buscar el "Compartir" del submenú
                    all_share_items = driver.find_elements(By.XPATH, "//div[@role='menuitem']//div[contains(text(), 'Compartir')] | //div[@role='menuitem']//span[contains(text(), 'Compartir')]")
                    
                    visible_items = [i for i in all_share_items if i.is_displayed()]
                    
                    if visible_items:
                        # Clicar en el último (asumiendo que es el del submenú flotante)
                        submenu_item = visible_items[-1]
                        self.logger.info("✓ Clic en 'Compartir' (Submenú)")
                        submenu_item.click()
                        time.sleep(3)
                        return True
                    else:
                        # Si no hay submenú visible, clicar en el item original
                        self.logger.info("✓ Clic en 'Compartir' (Principal)")
                        valid_share_item.click()
                        time.sleep(3)
                        return True
                        
            return False
        except Exception as e:
            self.logger.warning(f"⚠️ Error en estrategia de menú: {e}")
            return False

    def _open_share_modal(self, driver):
        """Abre el modal de compartir intentando varios métodos."""
        
        # 1. Intentar método preferido del usuario: Menú de Carpeta
        if self._open_share_modal_via_menu(driver):
            return True
            
        self.logger.info("⚠️ Estrategia Menú falló, intentando botón directo...")

        # 2. Intentar clic directo en botón flotante / barra de herramientas
        share_button = self._find_share_button(driver)
        if share_button:
            try:
                driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", share_button)
                time.sleep(0.5)
                # Intentar click nativo primero
                try:
                    share_button.click()
                except:
                    # Fallback a JS click
                    driver.execute_script("arguments[0].click();", share_button)
                time.sleep(4)
                return True
            except Exception:
                return False
        return False

    def take_focus_photo_screenshot(self, url, filename_to_open, target_sheet_name, output_filename=None, headless=True):
        """
        Captura una "Foto de Foco": Entra a una carpeta, abre un archivo específico,
        selecciona una hoja específica, aplica zoom inteligente y captura.
        """
        original_window_handle = None
        new_window_handle = None
        
        try:
            if self.driver.window_handles:
                original_window_handle = self.driver.window_handles[0]
            
            self.driver.switch_to.new_window('tab')
            new_window_handle = self.driver.current_window_handle
            
            # 1. Navegar a la carpeta madre
            self.logger.info(f"📂 Navegando a carpeta madre: {url}")
            self.driver.get(url)
            time.sleep(3)
            WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            
            # 2. Buscar y abrir el archivo objetivo
            self.logger.info(f"🔍 Buscando archivo: '{filename_to_open}'")
            
            # Retry logic para soportar DOM dinámico de Drive y StaleElementReferenceException
            found_element = None
            max_retries = 3
            
            for attempt in range(max_retries):
                try:
                    # Esperar a que carguen elementos de Drive
                    self.logger.info(f"⏳ Esperando elementos de Drive (intento {attempt+1})...")
                    
                    element_found = False
                    wait_strategies = [
                        ("//div[@role='row']", "filas de Drive"),
                        ("//div[@role='gridcell']", "celdas de cuadrícula"),
                        ("//div[contains(@class, 'a-s-fa-Ha-pa')]", "elementos de lista"),
                        ("//c-wiz", "componentes de Drive"),
                        ("//div[@data-tooltip]", "elementos con tooltip")
                    ]
                    
                    for xpath, description in wait_strategies:
                        try:
                            WebDriverWait(self.driver, 15).until(
                                EC.presence_of_all_elements_located((By.XPATH, xpath))
                            )
                            self.logger.info(f"✅ Encontrados: {description}")
                            element_found = True
                            break
                        except:
                            continue
                    
                    if not element_found:
                        self.logger.warning(f"⚠️ No se encontraron elementos de Drive en intento {attempt+1}")
                        time.sleep(3)
                        continue
                    
                    # Obtener todos los elementos visibles
                    all_items = self.driver.find_elements(By.XPATH, "//div[@data-tooltip] | //div[contains(@class, 'Q5txwe')]")
                    
                    # Buscar el archivo en los elementos encontrados
                    self.logger.info(f"🔍 Buscando '{filename_to_open}' en {len(all_items)} elementos...")
                    
                    found_element = None
                    for item in all_items:
                        try:
                            if not item.is_displayed():
                                continue
                            
                            # Obtener texto del elemento
                            item_text = item.text or item.get_attribute('data-tooltip') or item.get_attribute('aria-label') or ''
                            
                            # Comparar (exacto o contiene)
                            if filename_to_open in item_text or item_text in filename_to_open:
                                self.logger.info(f"✅ Archivo encontrado! Texto: '{item_text}'")
                                found_element = item
                                break
                        except:
                            continue
                    
                    if found_element:
                        # Intentar abrir
                        self.logger.info(f"📂 Abriendo archivo (Intento {attempt+1})...")
                        
                        # Scroll into view
                        self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", found_element)
                        time.sleep(1)
                        
                        from selenium.webdriver.common.action_chains import ActionChains
                        actions = ActionChains(self.driver)
                        actions.double_click(found_element).perform()
                        time.sleep(3)
                        
                        # Verificar si se abrió nueva pestaña (éxito)
                        if len(self.driver.window_handles) > len([original_window_handle, new_window_handle]):
                            self.logger.info("✅ Archivo abierto exitosamente")
                            break
                        else:
                            self.logger.warning("⚠️ Doble click no abrió nueva pestaña, reintentando...")
                            time.sleep(2)
                    else:
                        self.logger.warning(f"⚠️ No se encontró el archivo en intento {attempt+1}")
                        time.sleep(2)
                        
                except Exception as e:
                    self.logger.warning(f"⚠️ Error buscando/abriendo archivo (Intento {attempt+1}): {type(e).__name__}: {str(e)}")
                    time.sleep(2)
            if len(self.driver.window_handles) == len([original_window_handle, new_window_handle]):
                 self.logger.error(f"❌ No se pudo abrir el archivo '{filename_to_open}' tras {max_retries} intentos")
                 return None
            
            # 3. Cambiar a la nueva pestaña (el archivo se abre en nueva pestaña)
            # Esperar a que haya más ventanas
            WebDriverWait(self.driver, 10).until(lambda d: len(d.window_handles) > len([original_window_handle, new_window_handle]))
            
            # Cambiar a la última ventana
            self.driver.switch_to.window(self.driver.window_handles[-1])
            self.logger.info("✅ Cambiado a pestaña del archivo")
            
            # Esperar carga del archivo (Spreadsheet)
            WebDriverWait(self.driver, 20).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            time.sleep(5) # Espera generosa para carga de sheets
            
            # 4. Seleccionar la hoja específica
            self.logger.info(f"📋 target_sheet_name recibido: '{target_sheet_name}' (tipo: {type(target_sheet_name).__name__})")
            
            if target_sheet_name:
                self.logger.info(f"🔍 Buscando hoja: '{target_sheet_name}'")
                try:
                    # Esperar a que las pestañas de hojas estén cargadas
                    time.sleep(2)
                    
                    # Múltiples estrategias de XPath para encontrar la pestaña
                    # [OPTIMIZADO] Estrategia 4 primero (la que funciona en Google Sheets actual)
                    sheet_xpaths = [
                        # Estrategia 1 (antes 4): Selector más genérico - LA QUE FUNCIONA
                        f"//span[contains(@class, 'docs-sheet-tab') and contains(., '{target_sheet_name}')]",
                        # Estrategia 2 (antes 1): Texto exacto
                        f"//div[contains(@class, 'docs-sheet-tab-name') and text()='{target_sheet_name}']",
                        # Estrategia 3 (antes 2): Contiene el texto (más flexible)
                        f"//div[contains(@class, 'docs-sheet-tab-name') and contains(text(), '{target_sheet_name}')]",
                        # Estrategia 4 (antes 3): Normalizar espacios
                        f"//div[contains(@class, 'docs-sheet-tab-name') and normalize-space(text())='{target_sheet_name.strip()}']"
                    ]
                    
                    sheet_tab = None
                    for idx, xpath in enumerate(sheet_xpaths, 1):
                        try:
                            self.logger.info(f"🔎 Intentando estrategia {idx}/4...")
                            sheet_tab = WebDriverWait(self.driver, 10).until(
                                EC.element_to_be_clickable((By.XPATH, xpath))
                            )
                            self.logger.info(f"✅ Pestaña encontrada con estrategia {idx}")
                            break
                        except:
                            continue
                    
                    if sheet_tab:
                        sheet_tab.click()
                        self.logger.info(f"✅ Hoja '{target_sheet_name}' seleccionada exitosamente")
                        time.sleep(3)  # Esperar renderizado de hoja
                    else:
                        # Listar pestañas disponibles para diagnóstico
                        self.logger.warning(f"⚠️ No se encontró la pestaña '{target_sheet_name}'")
                        try:
                            all_tabs = self.driver.find_elements(By.XPATH, "//div[contains(@class, 'docs-sheet-tab-name')]")
                            tab_names = [tab.text for tab in all_tabs if tab.text]
                            self.logger.warning(f"📋 Pestañas disponibles: {tab_names}")
                        except:
                            pass
                        
                except Exception as e:
                    self.logger.warning(f"⚠️ Error al seleccionar hoja '{target_sheet_name}': {type(e).__name__}: {str(e)}")
                    # Listar pestañas disponibles para diagnóstico
                    try:
                        all_tabs = self.driver.find_elements(By.XPATH, "//div[contains(@class, 'docs-sheet-tab-name')]")
                        tab_names = [tab.text for tab in all_tabs if tab.text]
                        self.logger.warning(f"📋 Pestañas disponibles: {tab_names}")
                    except:
                        pass
            else:
                self.logger.info("ℹ️ No se especificó target_sheet_name, usando pestaña por defecto")
            
            # 5. Aplicar Zoom Inteligente (Reutilizado de share_list)
            self._apply_smart_zoom()
            
            # 6. Captura
            output_folder = get_relative_path("4. Images")
            os.makedirs(output_folder, exist_ok=True)
            
            if not output_filename:
                output_filename = f"focus_photo_{int(time.time())}.png"
            if not output_filename.endswith(".png"):
                output_filename += ".png"
            
            file_path = os.path.join(output_folder, output_filename)
            self.driver.save_screenshot(file_path)
            
            # Timestamp (con magnificación permitida)
            self.add_timestamp_to_image(file_path, datetime.now().strftime("%d/%m/%Y %H:%M:%S"), allow_magnification=True)
            
            # Cerrar pestaña del archivo
            self.driver.close()
            # Volver a pestaña intermedia
            self.driver.switch_to.window(new_window_handle)
            self.driver.close()
            
            if original_window_handle and original_window_handle in self.driver.window_handles:
                self.driver.switch_to.window(original_window_handle)
            
            return file_path

        except Exception as e:
            self.logger.error(f"Error en take_focus_photo_screenshot: {e}")
            self._cleanup_windows(original_window_handle, new_window_handle)
            return None

    def _apply_smart_zoom(self):
        """Aplica zoom inteligente basado en el contenido visible (Helper para focus photo y share list)."""
        try:
            # Obtener altura del contenido y de la ventana
            content_info = self.driver.execute_script("""
                const gridView = document.querySelector('div[role="grid"]') || 
                               document.querySelector('div[data-id]') ||
                               document.querySelector('c-wiz') ||
                               document.querySelector('.grid-container'); // Sheets container tentativo
                
                if (gridView) {
                    const contentHeight = gridView.scrollHeight;
                    const viewportHeight = window.innerHeight;
                    // Estimación de elementos si es posible
                    const itemCount = gridView.querySelectorAll('div[role="row"]').length || 20; 
                    
                    return {
                        contentHeight: contentHeight,
                        viewportHeight: viewportHeight,
                        itemCount: itemCount,
                        needsZoom: contentHeight > viewportHeight
                    };
                }
                return null;
            """)
            
            if content_info and content_info.get('needsZoom'):
                # Lógica simple de zoom out progresivo
                self.driver.execute_script("document.body.style.zoom='75%'")
                self.logger.info("📏 Aplicado zoom 75%")
                time.sleep(1)
            else:
                self.logger.info("✅ Zoom no necesario o no aplicable")
                
        except Exception as e:
            self.logger.warning(f"⚠️ Falló Smart Zoom: {e}")

    def _cleanup_windows(self, original, new):
        """Helper para limpiar ventanas en caso de error"""
        try:
            if new and new in self.driver.window_handles:
                self.driver.switch_to.window(new)
                self.driver.close()
            if original and original in self.driver.window_handles:
                self.driver.switch_to.window(original)
        except: pass


    
    def process_urls(self, urls, base_filename=None, template_name="N/A", headless=True):
        """
        Procesa una lista de URLs y toma capturas de pantalla según la funcionalidad configurada.
        Todas las tareas se ejecutan en UNA MISMA sesión de Selenium, reutilizando las cookies
        del perfil persistente.
        
        AUTOR: Nayely María Poma Quispe - Código: P044293
        
        Args:
            urls (list): Lista de URLs a procesar
            base_filename (str): Nombre base para los archivos (opcional)
            template_name (str): Nombre de la plantilla para notificaciones
            headless (bool): Si ejecutar en modo headless
        """
        # AUTOR: Nayely María Poma Quispe - Código: P044293
        # INICIALIZAR DRIVER UNA VEZ AL INICIO (si no está ya inicializado)
        # Esto asegura que todas las tareas usen la misma sesión de Selenium
        # y reutilicen las cookies del perfil persistente
        if self.driver is None:
            self.logger.info("🔧 Inicializando driver de Selenium (sesión única para todas las tareas)...")
            self._setup_driver(headless=headless)
            # Navegar a Google Drive una vez para cargar las cookies del perfil persistente
            self.logger.info("🍪 Cargando cookies del perfil persistente...")
            try:
                self.driver.get("https://drive.google.com")
                time.sleep(2)  # Esperar a que se carguen las cookies
                cookies = self.driver.get_cookies()
                cookie_count = len(cookies)
                self.logger.info(f"✅ Cookies cargadas: {cookie_count} cookies del perfil persistente")
            except Exception as e:
                self.logger.warning(f"⚠️ No se pudieron cargar cookies iniciales: {e}")
        
        results = []
        
        # Obtener mes y año actual para URLs dinámicas
        from datetime import datetime
        current_date = datetime.now()
        current_month = current_date.month
        current_year = current_date.year
        
        for i, url in enumerate(urls):
            try:
                # Obtener configuración de la tarea para esta URL
                url_config = self.config.get('url_mappings', {}).get(url)
                
                # [NUEVO] Resolver URL dinámica si es necesario
                actual_url = url
                if url_config and url_config.get('is_dynamic', False):
                    self.logger.info(f"🔄 Detectada tarea dinámica: {url}")
                    actual_url = self.resolve_dynamic_url(url_config, current_month, current_year)
                    self.logger.info(f"✅ URL resuelta: {actual_url}")
                else:
                    actual_url = url
                
                
                if not url_config:
                    self.logger.warning(f"No se encontró configuración para URL: {url}, usando captura simple")
                    functionality_type = 'simple'
                    task_config = {}
                else:
                    template_key = url_config.get('template')
                    sheet_name = url_config.get('sheet')
                    position_key = url_config.get('position')
                    
                    # Obtener configuración de posición (incluye functionality_type, focus_target, etc.)
                    template_config = self.config.get('templates', {}).get(template_key, {})
                    sheet_config = template_config.get('sheets', {}).get(sheet_name, {})
                    task_config = sheet_config.get('image_positions', {}).get(position_key, {})
                    
                    # [NUEVO] Verificar si la tarea está activa (skip si active=False)
                    if not task_config.get('active', True):
                         self.logger.info(f"⏭️ Tarea desactivada: {position_key} - Saltando...")
                         continue
                    
                    functionality_type = task_config.get('functionality_type', 'simple')
                    filename = task_config.get('filename', None)
                    if not filename and base_filename:
                        filename = f"{base_filename}_{i+1:03d}.png"
                    elif not filename:
                        filename = None
                
                self.logger.info(f"Procesando URL {i+1}/{len(urls)}: {actual_url} (Funcionalidad: {functionality_type})")
                
                # Ejecutar la funcionalidad correspondiente (usando actual_url)
                if functionality_type == 'simple':
                    # [MEJORA] Usar función "ahorrativa" y simple
                    result = self.take_simple_screenshot(actual_url, filename, headless=headless)
                elif functionality_type == 'focus':
                    result = self.take_focus_screenshot(actual_url, task_config.get('focus_target', ''), filename, headless=headless)
                elif functionality_type == 'focus_details':
                    result = self.take_focus_details_screenshot(actual_url, task_config.get('focus_target', ''), filename, headless=headless)
                elif functionality_type == 'focus_activity':
                    result = self.take_focus_activity_screenshot(actual_url, task_config.get('focus_target', ''), filename, headless=headless)
                elif functionality_type == 'share_list':
                    result = self.take_share_list_screenshot(actual_url, filename, headless=headless)
                else:
                    self.logger.warning(f"Funcionalidad desconocida: {functionality_type}, usando captura simple")
                    result = self.take_screenshot(url, filename, headless=headless)
                
                if result:
                    results.append({
                        'url': url,
                        'file': result,
                        'success': True
                    })
                else:
                    results.append({
                        'url': url,
                        'file': None,
                        'success': False
                    })
                
                # Pausa entre capturas para no sobrecargar el servidor
                time.sleep(2)
                
            except Exception as e:
                error_msg = str(e)
                self.logger.error(f"Error procesando URL {url}: {error_msg}")
                
                results.append({
                    'url': url,
                    'file': None,
                    'success': False,
                    'error': error_msg
                })
        
        
        return results

    def _resolve_dynamic_name(self, prefix, fmt, year, month, step=None):
        """Resuelve un nombre dinámico basado en fecha"""
        try:
            from datetime import datetime
            if year and month:
                cur_year = int(year)
                cur_month = int(month)
            else:
                now = datetime.now()
                cur_year = now.year
                cur_month = now.month
                
            month_map = {
                1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril", 5: "Mayo", 6: "Junio",
                7: "Julio", 8: "Agosto", 9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre"
            }
            month_map_short = {
                1: "Ene", 2: "Feb", 3: "Mar", 4: "Abr", 5: "May", 6: "Jun",
                7: "Jul", 8: "Ago", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dic"
            }
            
            # Migrar 'value' antiguo si es necesario (solo si step existe)
            if step:
                if 'value' in step and 'text_position' not in step:
                    old_value = step.get('value', '')
                    if old_value:
                        step['text'] = old_value
                        step['text_position'] = 'prefix'
                    else:
                        step['text'] = ''
                        step['text_position'] = 'none'
                
                text = step.get('text', prefix)
                text_position = step.get('text_position', 'none')
            else:
                # Si no hay step, usar valores por defecto
                text = prefix
                text_position = 'prefix' if prefix else 'none'

            # Aplicar posición del texto
            if text_position == 'prefix':
                final_name = text
            elif text_position == 'suffix':
                final_name = ''  # Sufijo se agrega al final
            else:
                final_name = ''  # Ninguno
            
            # Formato
            date_part = fmt
            date_part = date_part.replace("{YYYY}", str(cur_year))
            date_part = date_part.replace("{MM}", f"{cur_month:02d}")
            date_part = date_part.replace("{M}", str(cur_month))
            date_part = date_part.replace("{MMM}", month_map_short[cur_month]) # Ene, Feb
            date_part = date_part.replace("{MMMM}", month_map[cur_month].upper())  # OCTUBRE (todo mayúsculas)
            date_part = date_part.replace("{Mmmm}", month_map[cur_month].capitalize())  # Octubre (primera mayúscula)
            
            # Aplicar posición del texto (sin separador automático - el usuario lo incluye en el texto)
            if text_position == 'prefix' and final_name:
                return f"{final_name}{date_part}"
            elif text_position == 'suffix' and text:
                return f"{date_part}{text}"
            else:
                return date_part
        except Exception as e:
            self.logger.error(f"Error resolviendo nombre dinámico: {e}")
            return prefix

    def navigate_dynamic_path(self, task, year=None, month=None):
        """
        Navega recursivamente siguiendo los pasos definidos.
        Retorna: (final_url, target_filename)
        """
        parent_url = task.get('dynamic_parent_folder')
        if not parent_url:
            self.logger.error("No se definió URL de carpeta madre para navegación dinámica")
            return None, None
            
        self.logger.info(f"🚀 Iniciando navegación dinámica en: {parent_url}")
        self.driver.get(parent_url)
        time.sleep(3) # Wait load
        
        steps = task.get('dynamic_path_steps', [])
        target_filename = None
        
        for i, step in enumerate(steps):
            # 1. Resolver nombre del paso
            # Soportar tanto 'text' (nuevo) como 'value' (antiguo) para compatibilidad
            raw_val = step.get('text', step.get('value', ''))
            mode = step.get('mode', 'fixed')
            fmt = step.get('format', '')
            
            step_name = raw_val
            if mode == 'dynamic':
                step_name = self._resolve_dynamic_name(raw_val, fmt, year, month, step)
                
            step_type = step.get('type', 'folder')
            self.logger.info(f"👣 Paso {i+1}: {step_type.upper()} '{step_name}'")
            
            if step_type == 'folder':
                # Buscar carpeta y entrar
                # Reutilizar lógica de búsqueda (wait + find elements)
                folder_found = False
                attempts = 0
                while attempts < 3 and not folder_found:
                    try:
                        # [DEBUG] Mostrar qué estamos buscando
                        self.logger.info(f"🔎 Buscando carpeta: '{step_name}' en intento {attempts+1}")
                        self.logger.info(f"📍 URL actual: {self.driver.current_url}")
                        
                        # Esperar elementos con tiempo aumentado y múltiples estrategias
                        self.logger.info(f"⏳ Esperando que carguen elementos de Drive...")
                        
                        element_found = False
                        wait_strategies = [
                            ("//div[@role='row']", "filas de Drive"),
                            ("//div[@role='gridcell']", "celdas de cuadrícula"),
                            ("//div[contains(@class, 'a-s-fa-Ha-pa')]", "elementos de lista"),
                            ("//c-wiz", "componentes de Drive"),
                            ("//div[@data-tooltip]", "elementos con tooltip")
                        ]
                        
                        for xpath, description in wait_strategies:
                            try:
                                WebDriverWait(self.driver, 15).until(
                                    EC.presence_of_all_elements_located((By.XPATH, xpath))
                                )
                                self.logger.info(f"✅ Encontrados elementos: {description}")
                                element_found = True
                                break
                            except:
                                self.logger.warning(f"⚠️ No se encontraron: {description}")
                                continue
                        
                        if not element_found:
                            self.logger.error(f"❌ No se encontraron elementos de Drive después de 15 segundos")
                            self.logger.error(f"📄 HTML de la página (primeros 1000 chars):")
                            self.logger.error(self.driver.page_source[:1000])
                            attempts += 1
                            time.sleep(3)
                            continue
                        
                        # [DEBUG] Listar todos los elementos visibles en la página
                        all_items = []
                        visible_items_text = []
                        try:
                            all_items = self.driver.find_elements(By.XPATH, "//div[@data-tooltip] | //div[contains(@class, 'Q5txwe')]")
                            for item in all_items[:20]:  # Limitar a 20 para no saturar logs
                                try:
                                    if item.is_displayed():
                                        text = item.text or item.get_attribute('data-tooltip') or item.get_attribute('aria-label') or ''
                                        if text.strip():
                                            visible_items_text.append(text.strip())
                                except:
                                    continue
                            
                            if visible_items_text:
                                self.logger.info(f"📂 Elementos visibles en la página ({len(visible_items_text)}): {visible_items_text[:10]}")
                            else:
                                self.logger.warning("⚠️ No se encontraron elementos visibles en la página")
                        except Exception as list_err:
                            self.logger.warning(f"⚠️ Error listando elementos: {list_err}")
                        
                        # NUEVA ESTRATEGIA: Buscar en los elementos ya encontrados
                        self.logger.info(f"🔍 Buscando '{step_name}' en los elementos encontrados...")
                        
                        target_elem = None
                        
                        # Buscar en los elementos que ya tenemos
                        for item in all_items:
                            try:
                                if not item.is_displayed():
                                    continue
                                
                                # Obtener texto del elemento
                                item_text = item.text or item.get_attribute('data-tooltip') or item.get_attribute('aria-label') or ''
                                
                                # Comparar (exacto o contiene)
                                if step_name in item_text or item_text in step_name:
                                    self.logger.info(f"✅ Elemento encontrado! Texto: '{item_text}'")
                                    target_elem = item
                                    break
                            except:
                                continue
                                
                        if target_elem:
                            # Scroll y Doble Click (o solo scroll si es Fin de Focus)
                            try:
                                self.logger.info(f"📜 Haciendo scroll al elemento...")
                                self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", target_elem)
                                time.sleep(1)
                                
                                # [FIX] Verificar si debemos entrar o solo enfocar (cuadro rojo)
                                # En modo FOCUS: entrar a TODAS las carpetas intermedias, pero NO al elemento final
                                skip_enter = False
                                is_last_step = (i == len(steps) - 1)
                                func_type = task.get('functionality_type', '')
                                is_focus_mode = func_type and func_type.startswith('focus')
                                
                                if is_last_step and is_focus_mode:
                                    # Es el último paso en modo focus: solo enfocar (cuadro rojo), no entrar
                                    skip_enter = True
                                    self.logger.info(f"🎯 [FOCUS] Último elemento alcanzado. Enfocando sin entrar (cuadro rojo).")
                                
                                if not skip_enter:
                                    # Entrar a la carpeta (doble clic)
                                    self.logger.info(f"🖱️ Haciendo doble clic para entrar...")
                                    actions = ActionChains(self.driver)
                                    actions.double_click(target_elem).perform()
                                    self.logger.info(f"📂 Entrando a carpeta: {step_name}")
                                    
                                    # Wait for URL change or stale element to confirm navigation
                                    time.sleep(4) 
                                    folder_found = True
                                else:
                                    # Solo enfocar sin entrar (para captura con cuadro rojo)
                                    self.logger.info(f"✅ Elemento enfocado correctamente (listo para captura)")
                                    folder_found = True
                            except Exception as click_err:
                                self.logger.warning(f"❌ Error haciendo click: {click_err}")
                                attempts += 1
                        else:
                            self.logger.warning(f"❌ Intento {attempts+1}: Carpeta '{step_name}' no encontrada en vista actual.")
                            self.logger.warning(f"💡 Sugerencia: Verifica que la carpeta existe y tiene el nombre exacto '{step_name}'")
                            time.sleep(2)
                            attempts += 1
                    except Exception as e:
                        self.logger.warning(f"❌ Error buscando carpeta: {type(e).__name__}: {str(e)}")
                        attempts += 1
                        time.sleep(2)
                        
                if not folder_found:
                    self.logger.error(f"❌ No se pudo encontrar/entrar a la carpeta: {step_name}")
                    self.logger.error(f"📋 Resumen del problema:")
                    self.logger.error(f"   - Carpeta buscada: '{step_name}'")
                    self.logger.error(f"   - URL actual: {self.driver.current_url}")
                    self.logger.error(f"   - Intentos realizados: 3")
                    self.logger.error(f"   - Elementos encontrados en página: Ver logs anteriores")
                    return None, None
                    
            else: # File
                # Es el objetivo final
                target_filename = step_name
                self.logger.info(f"🎯 Archivo objetivo identificado: {target_filename}")
                
        return self.driver.current_url, target_filename
    def _resolve_drive_folder_url_selenium(self, task, year=None, month=None):
        """
        Navega a la carpeta madre y busca la subcarpeta dinámica del mes actual.
        Retorna la URL de la subcarpeta o None si falla.
        """
        try:
            from datetime import datetime
            
            parent_url = task.get('dynamic_parent_folder')
            prefix = task.get('dynamic_folder_prefix')
            date_format = task.get('dynamic_folder_format', '{MM}{YYYY}')
            
            if not parent_url or not prefix:
                self.logger.warning("⚠️ Faltan datos para resolución dinámica (Parent/Prefix)")
                return None
            
            # 1. Navegar a carpeta madre
            print(f"📂 [ROBOT] Navegando a Carpeta Madre: {parent_url}")
            self.logger.info(f"📂 Navegando a Carpeta Madre: {parent_url}")
            self.driver.get(parent_url)
            
            # 2. Calcular nombre objetivo
            if year and month:
                current_year = int(year)
                current_month = int(month)
            else:
                current_date = datetime.now()
                current_year = current_date.year
                current_month = current_date.month
            
            month_map = {
                1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril", 5: "Mayo", 6: "Junio",
                7: "Julio", 8: "Agosto", 9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre"
            }
            short_month_map = {k: v[:3] for k, v in month_map.items()}
            
            suffix = date_format.replace("{MM}", f"{current_month:02d}") \
                                .replace("{YYYY}", str(current_year)) \
                                .replace("{YY}", str(current_year)[-2:]) \
                                .replace("{MMM}", short_month_map[current_month]) \
                                .replace("{MONTH}", month_map[current_month])
            target_name = f"{prefix}{suffix}"
            print(f"🔍 [ROBOT] Buscando carpeta objetivo: '{target_name}'")
            self.logger.info(f"🔍 Buscando carpeta objetivo: '{target_name}'")
            
            # 3. Esperar carga y buscar
            time.sleep(3)
            WebDriverWait(self.driver, 20).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            
            found_element = None
            # Estrategia robusta de búsqueda
            xpaths = [
                f"//div[@role='row']//div[text()='{target_name}']",
                f"//div[@aria-label='{target_name}']",
                f"//span[text()='{target_name}']",
                f"//div[text()='{target_name}']"
            ]
            
            for xpath in xpaths:
                try:
                    elements = self.driver.find_elements(By.XPATH, xpath)
                    for el in elements:
                        if el.is_displayed():
                            found_element = el
                            break
                    if found_element: break
                except: continue
            
            if found_element:
                print(f"✅ [ROBOT] Carpeta encontrada: '{target_name}'. Intentando entrar...")
                self.logger.info("✅ Carpeta encontrada, entrando...")
                # Intentar doble click para navegar
                actions = ActionChains(self.driver)
                actions.double_click(found_element).perform()
                
                # Esperar cambio de URL
                time.sleep(2)
                # Opcional: esperar mas tiempo si no cambia, pero Drive suele ser SPA
                
                new_url = self.driver.current_url
                if new_url != parent_url:
                    return new_url
                else:
                    self.logger.warning("⚠️ La URL no cambió tras el click, intentando enter...")
                    found_element.send_keys(Keys.ENTER)
                    time.sleep(2)
                    return self.driver.current_url
            else:
                print(f"❌ [ROBOT] No se encontró la carpeta '{target_name}' en la vista actual")
                self.logger.error(f"❌ No se encontró la carpeta '{target_name}' en la vista actual")
                # DEBUG: Imprimir carpetas visibles
                try:
                    visible_folders = [el.text for el in self.driver.find_elements(By.XPATH, "//div[@role='row']//div[@class='k-Pv-R']")] # Selector tentativo
                    self.logger.info(f"Carpetas visibles detectadas (debug): {visible_folders[:5]}...")
                except: pass
                return None
                
        except Exception as e:
            self.logger.error(f"❌ Error resolviendo URL dinámica: {e}")
            return None

    def process_tasks(self, tasks, base_filename=None, template_name="N/A", headless=True, year=None, month=None):
        """
        Procesa una lista de TAREAS (diccionarios) y toma capturas.
        Reemplaza a process_urls para soportar múltiples tareas por URL.
        
        Args:
            tasks (list): Lista de diccionarios de tareas con keys: url, functionality_type, focus_target, etc.
            base_filename (str): Base para nombres de archivo fallback
            template_name (str): Nombre template
            headless (bool): Modo headless
        """
        if self.driver is None:
            self.logger.info("🔧 Inicializando driver de Selenium (sesión única)...")
            self._setup_driver(headless=headless)
            self.logger.info("🍪 Cargando cookies del perfil persistente...")
            try:
                self.driver.get("https://drive.google.com")
                time.sleep(2)
            except Exception as e:
                self.logger.warning(f"⚠️ No se pudieron cargar cookies iniciales: {e}")
        
        results = []
        
        for i, task in enumerate(tasks):
            # [NUEVO] Verificar si la tarea está activa
            if not task.get('active', True):
                self.logger.info(f"⏭️ Tarea desactivada: {task.get('name', 'Sin nombre')} - Saltando...")
                # Agregar resultado de salto para mantener el conteo si es necesario, o simplemente continuar
                continue

            # [NUEVO] Resolver URL dinámica si aplica
            # [NUEVO] Resolver URL dinámica si aplica
            if task.get('is_dynamic', False):
                self.logger.info(f"🔄 Iniciando resolución dinámica para Tarea {i+1}...")
                
                # Prioridad: Path Builder (Pasos múltiples)
                if task.get('dynamic_path_steps'):
                    resolved_url, target_file = self.navigate_dynamic_path(task, year, month)
                    if resolved_url:
                        task['url'] = resolved_url
                        # Si la navegación terminó en un archivo, ese es el target
                        if target_file:
                            task['focus_target'] = target_file
                            # Evitar que la lógica legacy de nombre archivo sobreescriba esto
                            task['dynamic_filename_prefix'] = None 
                            
                        self.logger.info(f"✅ Navegación por pasos completada: {resolved_url}")
                    else:
                        self.logger.warning("⚠️ Navegación por pasos falló. Se intentará usar URL original.")
                        
                else:
                    # Legacy: Solo 1 nivel de carpeta dinámica
                    resolved_url = self._resolve_drive_folder_url_selenium(task, year, month)
                    if resolved_url:
                        task['url'] = resolved_url
                        self.logger.info(f"✅ URL actualizada dinámicamente (Legacy): {resolved_url}")
                    else:
                        self.logger.warning("⚠️ Falló la resolución dinámica (Legacy), se usará la URL original (si existe)")
                
                # [NUEVO] Resolver NOMBRE DE ARCHIVO dinámico si aplica
                dyn_file_prefix = task.get('dynamic_filename_prefix')
                dyn_file_format = task.get('dynamic_filename_format', '{MM}{YYYY}')
                
                if dyn_file_prefix:  # Solo si hay un prefijo configurado
                    try:
                        from datetime import datetime
                        if year and month:
                            cur_year = int(year)
                            cur_month = int(month)
                        else:
                            now = datetime.now()
                            cur_year = now.year
                            cur_month = now.month
                            
                        month_map = {
                            1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril", 5: "Mayo", 6: "Junio",
                            7: "Julio", 8: "Agosto", 9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre"
                        }
                        short_month_map = {k: v[:3] for k, v in month_map.items()} # Ene, Feb
                        
                        suffix = dyn_file_format.replace("{MM}", f"{cur_month:02d}") \
                                            .replace("{YYYY}", str(cur_year)) \
                                            .replace("{YY}", str(cur_year)[-2:]) \
                                            .replace("{MMM}", short_month_map[cur_month]) \
                                            .replace("{MONTH}", month_map[cur_month])
                        
                        dynamic_target = f"{dyn_file_prefix}{suffix}"
                        task['focus_target'] = dynamic_target
                        self.logger.info(f"✅ Objetivo (Archivo) dinámico resuelto: '{dynamic_target}'")
                    except Exception as e:
                        self.logger.error(f"❌ Error resolviendo nombre de archivo dinámico: {e}")

            url = task.get('url')
            if not url:
                continue
                
            try:
                functionality_type = task.get('functionality_type', 'simple')
                filename = task.get('filename')
                focus_target = task.get('focus_target', '')
                
                if not filename and base_filename:
                    filename = f"{base_filename}_{i+1:03d}.png"
                
                self.logger.info(f"Procesando Tarea {i+1}/{len(tasks)}: {task.get('name', 'N/A')} - {url} ({functionality_type})")
                
                # Ejecutar la funcionalidad correspondiente
                if functionality_type == 'simple':
                    result = self.take_screenshot(url, filename, headless=headless)
                elif functionality_type == 'focus':
                    result = self.take_focus_screenshot(url, focus_target, filename, headless=headless)
                elif functionality_type == 'focus_details':
                    result = self.take_focus_details_screenshot(url, focus_target, filename, headless=headless)
                elif functionality_type == 'focus_activity':
                    result = self.take_focus_activity_screenshot(url, focus_target, filename, headless=headless)
                elif functionality_type == 'share_list':
                    result = self.take_share_list_screenshot(url, filename, headless=headless)
                elif functionality_type == 'focus_photo':
                    # [NUEVO] Focus Photo: Carpeta Madre -> Archivo -> Hoja -> Zoom -> Foto
                    target_sheet_name = task.get('target_sheet_name', '')
                    # focus_target se usa como el nombre del archivo a abrir
                    result = self.take_focus_photo_screenshot(
                        url, 
                        filename_to_open=focus_target, 
                        target_sheet_name=target_sheet_name, 
                        output_filename=filename, 
                        headless=headless
                    )
                else:
                    self.logger.warning(f"Funcionalidad desconocida: {functionality_type}, usando captura simple")
                    result = self.take_screenshot(url, filename, headless=headless)
                
                if result:
                    # Mezclar resultado con metadatos de la tarea para Sheets
                    task_result = task.copy()
                    task_result.update({
                        'file': result,
                        'success': True
                    })
                    results.append(task_result)
                else:
                    task_result = task.copy()
                    task_result.update({
                        'file': None,
                        'success': False
                    })
                    results.append(task_result)
                
                # Pausa entre capturas
                time.sleep(2)
                
            except Exception as e:
                error_msg = str(e)
                self.logger.error(f"Error procesando Tarea {task.get('name')}: {error_msg}")
                task_result = task.copy()
                task_result.update({
                    'file': None,
                    'success': False,
                    'error': error_msg
                })
                results.append(task_result)
        
        return results
    
    def send_to_google_sheets(self, template_name, results, month_year=None, template_key=None):
        """
        Envía las capturas a Google Sheets
        
        Args:
            template_name (str): Nombre de la plantilla a usar
            results (list): Lista de resultados de capturas
            month_year (str): Mes y año en formato "MM.YYYY" (ej: "07.2025")
            template_key (str): Clave de la plantilla en la configuración (opcional, pero recomendado)
        """
        if not self.sheets_integration:
            self.logger.warning("Integración con Google Sheets no disponible")
            return None
        
        # Recolectar errores para notificación consolidada
        errors = []
        successful_images = 0
        total_images = len(results)
        
        try:
            # Si no se proporciona month_year, usar el mes actual
            if month_year is None:
                current_date = datetime.now()
                month_year = f"{current_date.month:02d}.{current_date.year}"
            
            # Preparar datos de imágenes para enviar
            images_data = []
            
            for result in results:
                if result['success'] and result['file']:
                    successful_images += 1
                    url = result['url']
                    
                    # Buscar configuración para esta URL
                    
                    # [MODIFICADO] Prioridad: Usar metadatos que vienen en 'result' (desde process_tasks)
                    # Esto permite soportar múltiples tareas por URL sin depender de url_mappings
                    if 'sheet' in result and 'cell' in result:
                         sheet_name = result.get('sheet')
                         cell = result.get('cell')
                         description = result.get('description', '')
                         # filename = result.get('filename', '') # No se usa en el payload actual pero está disponible
                    else:
                        # Fallback: Buscar configuración para esta URL (Legacy / Captura Simple)
                        url_config = self.config.get('url_mappings', {}).get(url)
                        if url_config:
                            curr_template_key = url_config['template']
                            sheet_name = url_config['sheet']
                            position_key = url_config['position']
                            
                            if not template_key:
                                 template_key = curr_template_key
    
                            template_config = self.config['templates'].get(curr_template_key, {})
                            sheet_config = template_config.get('sheets', {}).get(sheet_name, {})
                            position_config = sheet_config.get('image_positions', {}).get(position_key, {})
                            
                            sheet_name = sheet_name # Ya lo tenemos
                            cell = position_config.get('cell', 'A1')
                            description = position_config.get('description', f'Captura de {url}')
                        else:
                            self.logger.warning(f"No se encontró configuración para captura exitosa: {url}")
                            continue

                    images_data.append({
                        'image_path': result['file'],
                        'sheet_name': sheet_name,
                        'cell_position': cell,
                        'description': description,
                        'url': url
                    })

                else:
                    # Recolectar error
                    url = result.get('url', 'URL desconocida')
                    error_msg = result.get('error', 'Error desconocido')
                    errors.append(f"No se pudo procesar {url}: {error_msg}")
            
            if images_data:
                # Si todavía no tenemos template_key, intentar inferirlo (fallback antiguo)
                if not template_key:
                    if results and results[0]['success']:
                        url = results[0]['url']
                        url_config = self.config.get('url_mappings', {}).get(url)
                        if url_config:
                            template_key = url_config['template']
                
                # Enviar a Google Sheets
                result = self.sheets_integration.send_images_to_sheets(template_name, images_data, month_year, template_key, driver=self.driver)
                self.logger.info(f"Resultado de envío a Google Sheets: {result}")
                
                # Manejar notificaciones consolidadas
                if result and result.get('success'):
                    # Verificar si hay errores en los resultados de Google Sheets
                    sheets_results = result.get('results', [])
                    sheets_errors = [r.get('message', 'Error desconocido') for r in sheets_results if not r.get('success', False)]
                    
                    if sheets_errors:
                        # Hay errores en Google Sheets, agregarlos a la lista
                        for error in sheets_errors:
                            errors.append(f"Error en Google Sheets: {error}")
                    
                    # Si hay errores (de URLs o de Sheets), enviar notificación de errores
                    if errors and self.chat_notifications:
                        self.chat_notifications.notify_errors_consolidated(
                            template_name, month_year, errors, successful_images, total_images,
                            driver=self.driver
                        )
                    # Si no hay errores, la notificación de éxito se enviará desde google_sheets_integration.py
                else:
                    # Error crítico en Google Sheets
                    sheets_error = result.get('error', 'Error desconocido en Google Sheets') if result else 'No se pudo conectar con Google Sheets'
                    errors.append(f"Error en Google Sheets: {sheets_error}")
                    
                    # Enviar notificación de errores consolidada
                    if self.chat_notifications:
                        self.chat_notifications.notify_errors_consolidated(
                            template_name, month_year, errors, successful_images, total_images,
                            driver=self.driver
                        )
                
                return result
            else:
                self.logger.warning("No hay imágenes para enviar a Google Sheets")
                if self.chat_notifications:
                    self.chat_notifications.notify_general_error(
                        "No hay imágenes para enviar", template_name,
                        driver=self.driver
                    )
                return None
                
        except Exception as e:
            self.logger.error(f"Error al enviar a Google Sheets: {str(e)}")
            return None
    
    def run_automation(self, template_key, year, month, headless=True):
        """
        Ejecuta la automatización completa para una plantilla específica
        
        Args:
            template_key (str): Clave de la plantilla (ej: 'checklist_ipe_ird')
            year (int): Año para la automatización
            month (int): Mes para la automatización (1-12)
            
        Returns:
            dict: Resultado de la automatización
        """
        try:
            self.logger.info(f"Iniciando automatización para plantilla: {template_key}, Año: {year}, Mes: {month}")
            
            # Verificar que la plantilla existe
            if not self.config or 'templates' not in self.config:
                error_msg = "Configuración de plantillas no encontrada"
                self.logger.error(error_msg)
                return {'success': False, 'error': error_msg}
            
            templates = self.config.get('templates', {})
            if template_key not in templates:
                error_msg = f"Plantilla '{template_key}' no encontrada en la configuración"
                self.logger.error(error_msg)
                return {'success': False, 'error': error_msg}
            
            template_config = templates[template_key]
            template_name = template_config.get('base_template_name', template_key)
            
            # Obtener URLs para esta plantilla
            url_mappings = self.config.get('url_mappings', {})
            template_urls = []
            
            for url, mapping in url_mappings.items():
                if mapping.get('template') == template_key:
                    template_urls.append(url)
            
            if not template_urls:
                error_msg = f"No se encontraron URLs configuradas para la plantilla '{template_key}'"
                self.logger.error(error_msg)
                return {'success': False, 'error': error_msg}
            
            self.logger.info(f"URLs encontradas para {template_key}: {len(template_urls)}")
            
            # Formatear mes/año para el nombre del archivo
            month_names = [
                "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
                "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"
            ]
            month_name = month_names[month - 1] if 1 <= month <= 12 else f"Mes{month}"
            month_year = f"{month_name} {year}"
            
            # Generar nombre base para las capturas
            base_filename = f"{template_key}_{year}_{month:02d}"
            
            # Procesar URLs
            self.logger.info(f"Procesando {len(template_urls)} URLs...")
            results = self.process_urls(template_urls, base_filename, template_name, headless)
            
            # Contar resultados exitosos
            successful_results = [r for r in results if r.get('success', False)]
            failed_results = [r for r in results if not r.get('success', False)]
            
            self.logger.info(f"Procesamiento completado: {len(successful_results)} exitosos, {len(failed_results)} fallidos")
            
            # Enviar a Google Sheets si hay resultados exitosos
            if successful_results:
                sheets_result = self.send_to_google_sheets(template_name, results, month_year, template_key)
                
                if sheets_result and sheets_result.get('success'):
                    self.logger.info("Automatización completada exitosamente")
                    return {
                        'success': True,
                        'message': f"Automatización completada para {template_name} - {month_year}",
                        'processed_urls': len(successful_results),
                        'failed_urls': len(failed_results),
                        'sheets_result': sheets_result
                    }
                else:
                    error_msg = f"Error al enviar a Google Sheets: {sheets_result.get('error', 'Error desconocido') if sheets_result else 'No se pudo conectar'}"
                    self.logger.error(error_msg)
                    return {'success': False, 'error': error_msg}
            else:
                error_msg = "No se pudo procesar ninguna URL exitosamente"
                self.logger.error(error_msg)
                return {'success': False, 'error': error_msg}
                
        except Exception as e:
            error_msg = f"Error durante la automatización: {str(e)}"
            self.logger.error(error_msg)
            return {'success': False, 'error': error_msg}
    
    def close(self):
        """Cierra el driver de Chrome y limpia el perfil temporal"""
        if self.driver:
            try:
                self.driver.quit()
                self.logger.info("Driver de Chrome cerrado exitosamente")
                
                # Limpiar perfil temporal (usar ruta relativa)
                temp_profile_dir = get_relative_path("chrome_temp_profile")
                if os.path.exists(temp_profile_dir):
                    import shutil
                    try:
                        shutil.rmtree(temp_profile_dir)
                        self.logger.info("Perfil temporal de Chrome eliminado")
                    except Exception as e:
                        self.logger.warning(f"No se pudo eliminar el perfil temporal: {str(e)}")
                        
            except Exception as e:
                self.logger.error(f"Error al cerrar el driver: {str(e)}")

def main():
    """Función principal para ejecutar el robot"""
    # Lista de URLs de ejemplo (puedes modificar esta lista)
    urls = [
        "https://www.google.com",
        "https://www.github.com",
        "https://www.stackoverflow.com"
    ]
    
    # Crear instancia del robot
    robot = WebScreenshotRobot()
    
    try:
        # Procesar URLs
        results = robot.process_urls(urls, "webpage")
        
        # Mostrar resultados
        print("\n=== RESULTADOS ===")
        for result in results:
            if result['success']:
                print(f"✅ {result['url']} -> {result['file']}")
            else:
                print(f"❌ {result['url']} -> Error")
                if 'error' in result:
                    print(f"   Error: {result['error']}")
    
    except Exception as e:
        print(f"Error en la ejecución: {str(e)}")
    
    finally:
        # Cerrar el robot
        robot.close()

if __name__ == "__main__":
    main() 