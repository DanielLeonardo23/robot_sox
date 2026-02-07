# BBVA Control SOX - Documentación Completa del Proyecto

## 📋 Resumen Ejecutivo

Este proyecto es un **robot de automatización portátil** para BBVA que automatiza la captura de pantallas de URLs web, genera reportes en Google Sheets, envía correos electrónicos automáticos y notifica el estado a Google Chat. El sistema está diseñado para ejecutarse desde cualquier ubicación (especialmente desde el disco D:) como un ejecutable portable.

---

## 🎯 Objetivos del Proyecto

1. **Portabilidad**: Crear un ejecutable que funcione desde cualquier carpeta sin configuración adicional
2. **Automatización**: Capturar pantallas de múltiples URLs según plantillas configuradas
3. **Integración**: Enviar datos a Google Sheets, correos y notificaciones a Google Chat
4. **Facilidad de uso**: Interfaz gráfica intuitiva para usuarios no técnicos
5. **Persistencia de sesión**: Mantener sesión de Google Drive sin re-autenticación constante

---

## 📁 Estructura de Carpetas del Proyecto

### Estructura de Desarrollo

```
Cursor/
├── bbva_automation_gui.py          # Interfaz gráfica principal
├── web_screenshot_robot.py          # Motor de automatización
├── google_sheets_integration.py     # Integración con Google Sheets
├── chat_notifications.py            # Notificaciones a Google Chat
├── build_exe.py                     # Script de construcción del ejecutable
├── requirements.txt                 # Dependencias Python
├── 2. ChromeDriver/
│   └── chromedriver.exe
├── 3. Configuracion/
│   └── template_config.json
├── 4. Images/                       # Temporal (se limpia automáticamente)
└── chrome_selenium_profile/         # Perfil persistente de Chrome
```

### Estructura Portable (Robot_Control_Sox/)

```
Robot_Control_Sox/
├── 1. Robot/
│   ├── BBVA_Control_Sox.exe         # Ejecutable principal
│   └── _internal/                   # Dependencias PyInstaller (1472 archivos)
├── 2. ChromeDriver/
│   └── chromedriver.exe             # ChromeDriver para Selenium
├── 3. Configuracion/
│   └── template_config.json         # Configuración editable desde GUI
├── 4. Images/                       # Capturas temporales (se generan y eliminan)
├── 5. README/
│   └── README.txt                   # Instrucciones para el usuario
└── chrome_selenium_profile/          # Perfil persistente de Chrome
    └── selenium_profile/            # Mantiene sesión de Google Drive
```

---

## 🔧 Componentes del Sistema

### 1. bbva_automation_gui.py (Interfaz Gráfica)

**Responsabilidades:**

- Interfaz Tkinter para interacción del usuario
- Selección de plantillas (IRD, IRC, etc.)
- Configuración de período (mes/año)
- Gestión de correos electrónicos (agregar/eliminar)
- Botones de control:
  - **"Iniciar Sesión"**: Abre Chrome visible para login
  - **"Iniciar Automatización"**: Ejecuta robot en modo headless

**Funciones Clave:**

- `get_application_root()`: Detecta si ejecuta como .exe o .py
- `get_relative_path()`: Construye rutas relativas
- `load_config()`: Carga `template_config.json` desde `3. Configuracion/`
- `save_config()`: Guarda cambios en el JSON
- `init_selenium_session()`: Inicializa Chrome visible para login
- `run_automation_thread()`: Ejecuta automatización en hilo separado (headless)

**Características Importantes:**

- **DPI Awareness**: Configurado para alta resolución
- **Threading**: Automatización en hilo separado para no bloquear GUI
- **Rutas relativas**: Todo funciona desde cualquier ubicación

### 2. web_screenshot_robot.py (Motor de Automatización)

**Responsabilidades:**

- Configurar Selenium WebDriver
- Capturar pantallas de URLs
- Procesar múltiples URLs según plantilla
- Enviar datos a Google Sheets
- Enviar correos y notificaciones

**Funciones Clave:**

- `_setup_driver(headless=True/False)`: Configura Chrome con perfil persistente
- `take_screenshot()`: Captura pantalla y guarda en `4. Images/`
- `process_urls()`: Procesa lista de URLs de una plantilla
- `send_to_google_sheets()`: Integración con Google Sheets vía Apps Script
- `get_application_root()`: Mismo sistema de rutas que la GUI

**Configuración de Chrome:**

- **Perfil persistente**: `chrome_selenium_profile/` (mantiene sesión)
- **ChromeDriver**: Ubicado en `2. ChromeDriver/chromedriver.exe`
- **Modo headless**: Configurable (False para login, True para automatización)
- **Opciones**: Ventana maximizada, deshabilitar notificaciones

### 3. google_sheets_integration.py (Integración con Google Sheets)

**Responsabilidades:**

- Comunicación con Google Apps Script
- Crear/actualizar hojas de cálculo
- Insertar capturas de pantalla en celdas
- Enviar correos electrónicos desde Apps Script

**Funciones Clave:**

- `create_or_update_spreadsheet()`: Crea o actualiza hoja de cálculo
- `insert_screenshot()`: Inserta imagen en celda específica
- `send_email()`: Envía correo vía Apps Script

**Apps Script URL:**

- Configurado en `template_config.json` → `apps_script_config.web_app_url`
- URL actual: `https://script.google.com/macros/s/AKfycbyZqICC_g7e_wyxG_8hKY9INTK0EK1kI5I6AZsCsVuT8QLiiYccxe9LZMQCeibqMDhZKQ/exec`

### 4. chat_notifications.py (Notificaciones)

**Responsabilidades:**

- Enviar mensajes a Google Chat vía webhook
- Notificar éxito, errores y estado del proceso

**Funciones Clave:**

- `send_message()`: Envía mensaje al webhook
- `notify_success()`: Notifica éxito de automatización
- `notify_error()`: Notifica errores específicos
- `notify_general_error()`: Notifica errores generales

**Webhook URL:**

- Configurado en `template_config.json` → `chat_config.webhook_url`
- URL actual: `https://chat.googleapis.com/v1/spaces/AAQAeI8FIEI/messages?key=...&token=...`

### 5. build_exe.py (Generación de Ejecutable)

**Responsabilidades:**

- Generar ejecutable portable con PyInstaller
- Crear estructura de carpetas requerida
- Copiar archivos necesarios

**Proceso:**

1. Ejecuta PyInstaller con modo `--onedir` (carpeta con dependencias)
2. Crea estructura de carpetas (`1. Robot`, `2. ChromeDriver`, etc.)
3. Copia ejecutable y `_internal/` a `1. Robot/`
4. Copia `chromedriver.exe` a `2. ChromeDriver/`
5. Copia `template_config.json` a `3. Configuracion/`
6. Crea `chrome_selenium_profile/` para perfil persistente
7. Genera README en `5. README/`

---

## 🔄 Flujo de Ejecución Completo

### Paso 1: Inicio de Sesión (Chrome Visible)

1. Usuario ejecuta `BBVA_Control_Sox.exe`
2. Clic en **"Iniciar Sesión"**
3. Se abre Chrome **visible** (`headless=False`)
4. Navega a `https://accounts.google.com`
5. Usuario inicia sesión en Google Drive
6. Sesión se guarda en `chrome_selenium_profile/`

### Paso 2: Automatización (Chrome Headless)

1. Usuario selecciona plantilla (ej: IRD, IRC)
2. Selecciona período (mes/año)
3. Clic en **"Iniciar Automatización"**
4. Sistema:
   - Carga configuración de `3. Configuracion/template_config.json`
   - Obtiene URLs de la plantilla seleccionada
   - Inicializa Chrome en modo **headless** (`headless=True`)
   - Usa perfil persistente (mantiene sesión de Google)
   - Para cada URL:
     - Navega a la URL
     - Captura pantalla
     - Guarda en `4. Images/webpage_XXX.png`
   - Envía capturas a Google Sheets vía Apps Script
   - Envía correos a destinatarios configurados
   - Envía notificación a Google Chat
   - Limpia capturas temporales de `4. Images/`

---

## 🛠️ Sistema de Rutas Relativas

### Implementación

El sistema usa funciones para detectar la ubicación del ejecutable y construir rutas relativas:

```python
def get_application_root():
    """Obtener la ruta raíz de la aplicación (compatible con .exe y .py)"""
    if getattr(sys, 'frozen', False):
        # Si es un ejecutable (.exe)
        exe_dir = os.path.dirname(sys.executable)
        # Si estamos en 1. Robot, subir un nivel para llegar a Robot_Control_Sox
        if os.path.basename(exe_dir) == "1. Robot":
            return os.path.dirname(exe_dir)
        return exe_dir
    else:
        # Si es un script Python
        return os.path.dirname(os.path.abspath(__file__))

def get_relative_path(relative_path):
    """Obtener ruta absoluta basada en la ubicación del ejecutable"""
    root = get_application_root()
    return os.path.join(root, relative_path)
```

### Uso en el Código

- **ChromeDriver**: `get_relative_path("2. ChromeDriver/chromedriver.exe")`
- **Configuración**: `get_relative_path("3. Configuracion/template_config.json")`
- **Imágenes**: `get_relative_path("4. Images/")`
- **Perfil**: `get_relative_path("chrome_selenium_profile")`

---

## 📝 Configuración (template_config.json)

### Estructura del JSON

```json
{
  "templates": {
    "checklist_ipe_ird": {
      "base_template_name": "Plantilla - Checklist IPE - IRD",
      "tasks": [...]
    },
    "checklist_ipe_irc": {
      "base_template_name": "Plantilla - Checklist IPE - IRC",
      "tasks": [...]
    }
  },
  "url_mappings": {
    "https://ejemplo.com/url1": {
      "template": "checklist_ipe_ird",
      "task_name": "Tarea 1"
    }
  },
  "apps_script_config": {
    "web_app_url": "https://script.google.com/macros/s/.../exec"
  },
  "email_config": {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "recipients": ["email1@example.com", "email2@example.com"]
  },
  "chat_config": {
    "webhook_url": "https://chat.googleapis.com/v1/spaces/.../messages?..."
  }
}
```

### Edición desde la GUI

- Los correos se agregan/eliminan desde la GUI
- Los cambios se guardan automáticamente en el JSON
- **NO editar manualmente** el JSON (se puede perder formato)

---

## 🐛 Problemas Resueltos Durante el Desarrollo

### 1. Rutas Absolutas vs Relativas

**Problema**: El sistema usaba rutas absolutas, no funcionaba al mover el ejecutable.
**Solución**: Implementado sistema de rutas relativas con `get_application_root()` y `get_relative_path()`.

### 2. Perfil de Selenium No Persistente

**Problema**: Chrome se abría sin sesión, requería login cada vez.
**Solución**: Configurado perfil persistente en `chrome_selenium_profile/` con `--user-data-dir` y `--profile-directory`.

### 3. Modo Headless vs Visible

**Problema**: Confusión entre cuando mostrar Chrome y cuando ejecutar en background.
**Solución**: Separado en dos botones:

- "Iniciar Sesión" → `headless=False` (Chrome visible)
- "Iniciar Automatización" → `headless=True` (Chrome headless)

### 4. Apps Script URL Incorrecta

**Problema**: URL de Apps Script era "echo" en lugar de deployment.
**Solución**: Actualizada URL en `template_config.json` a URL de deployment correcta.

### 5. Error "invalid session id"

**Problema**: Driver se perdía entre "Iniciar Sesión" y "Iniciar Automatización".
**Solución**: Reconfiguración del driver en `run_automation_thread()` con `headless=True`.

### 6. PyInstaller DLL Issues

**Problema**: Error al ejecutar .exe generado con `--onefile`.
**Solución**: Cambiado a modo `--onedir` que incluye todas las dependencias.

### 7. ChromeDriver Compatibility

**Problema**: Error `[WinError 193] %1 no es una aplicación Win32 válida`.
**Solución**: Sistema de descarga automática de ChromeDriver compatible.

---

## 🚀 Comandos y Uso

### Desarrollo

```bash
# Activar entorno virtual
.venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar GUI en desarrollo
python bbva_automation_gui.py

# Generar ejecutable portable
python build_exe.py
```

### Ejecución Portable

1. **Copiar** la carpeta `Robot_Control_Sox/` a `D:\` (o cualquier ubicación)
2. **Ejecutar** `D:\Robot_Control_Sox\1. Robot\BBVA_Control_Sox.exe`
3. **Primera vez**: Clic en "Iniciar Sesión" → Iniciar sesión en Google
4. **Usar**: Seleccionar plantilla, período y clic en "Iniciar Automatización"

---

## 📌 Características Técnicas Importantes

### 1. Compatibilidad de Rutas

- Funciona desde cualquier ubicación (D:\, C:\, etc.)
- Detecta automáticamente si ejecuta como .exe o .py
- Rutas relativas a la carpeta `Robot_Control_Sox/`

### 2. Perfil Persistente de Chrome

- Ubicación: `chrome_selenium_profile/selenium_profile/`
- Mantiene cookies y sesión de Google Drive
- No requiere re-login constante

### 3. Modo Headless

- **Login**: Chrome visible (permite interacción del usuario)
- **Automatización**: Chrome headless (ejecución silenciosa)

### 4. Limpieza Automática

- Capturas se generan en `4. Images/`
- Se eliminan automáticamente después de envío exitoso
- Si hay error, se mantienen para debugging

### 5. Threading

- GUI no se bloquea durante automatización
- Ejecución en hilo separado
- Logs en tiempo real en consola

---

## 🔗 Integraciones Externas

### Google Apps Script

- **Función**: Crear/actualizar Google Sheets, enviar correos
- **URL**: Configurada en `template_config.json`
- **Método**: POST requests con datos JSON

### Google Chat Webhook

- **Función**: Notificaciones de estado
- **URL**: Configurada en `template_config.json`
- **Método**: POST requests con mensajes formateados

### SMTP (Gmail)

- **Función**: Envío de correos (actualmente vía Apps Script)
- **Configuración**: En `template_config.json` (puede no usarse directamente)

---

## 📦 Dependencias Principales

Ver `requirements.txt` para lista completa. Principales:

- **selenium**: Automatización web
- **Pillow (PIL)**: Procesamiento de imágenes
- **requests**: HTTP requests
- **tkinter**: Interfaz gráfica (incluido en Python)
- **PyInstaller**: Generación de ejecutable

---

## 🎓 Notas para Desarrollo Futuro

1. **Icono del ejecutable**: Actualmente sin icono personalizado (comentado en `build_exe.py`)
2. **Logging**: Los logs se imprimen en consola, podrían guardarse en archivo
3. **Validación**: Podría agregarse validación de URLs antes de procesar
4. **Retry logic**: Podría implementarse reintentos en caso de fallos temporales
5. **Versión**: No hay sistema de versionado actualmente

---

## 📞 Información de Contacto y Soporte

Este proyecto fue desarrollado para automatizar procesos de control SOX en BBVA. Para modificaciones o soporte, referirse a la documentación y código fuente.

---

**Última actualización**: Agosto 2025
**Versión**: 1.0.0 (Portable)
