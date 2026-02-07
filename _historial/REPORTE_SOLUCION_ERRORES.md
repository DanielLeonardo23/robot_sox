# Reporte de Solución de Errores - Robot CheckList IPE

Este documento detalla los problemas encontrados durante la configuración del robot y las soluciones implementadas.

## 1. Error de Autenticación (401 Unauthorized)

**Problema:**
El robot mostraba error 401 al intentar enviar datos a Google Sheets, indicando que no tenía permisos o la sesión había caducado.

**Causa:**
El script `test_connection.py` realizaba la autenticación en memoria pero **no guardaba** las cookies en el archivo `5. Credentials/cookies.json`. Por lo tanto, cuando el robot principal (`bbva_automation_gui.py`) se ejecutaba, leía cookies antiguas o inexistentes.

**Solución Implementada:**
- Se creó el script `refresh_session.py`.
- Este script abre un navegador visible, detecta cuando el usuario inicia sesión en Google Drive, captura las cookies frescas y **las guarda explícitamente** en `5. Credentials/cookies.json`.

---

## 2. Error de Configuración (Template Mismatch)

**Problema:**
El robot cargaba una configuración incompleta o desactualizada.

**Causa:**
Existían dos archivos de configuración:
1. `template_config.json` (en la raíz).
2. `3. Configuracion/template_config.json` (usado por el robot).
El usuario editaba el de la raíz, pero el robot leía el de la carpeta `3. Configuracion`.

**Solución Implementada:**
- Se sincronizó el contenido del archivo raíz hacia `3. Configuracion/template_config.json` para asegurar que los cambios se reflejen.

---

## 3. Error "No se pudo encontrar o crear la plantilla"

**Problema:**
A pesar de que la carpeta y el archivo de plantilla existían en Google Drive, el robot fallaba diciendo que no podía encontrarlos.

**Causa:**
El archivo `web_screenshot_robot.py` no estaba enviando la clave de la plantilla (`template_key`) al script de Google Apps Script.
Al recibir una petición sin clave de plantilla, el Apps Script usaba una configuración por defecto (con un ID de carpeta incorrecto/demo), en lugar de usar el `parent_folder_id` configurado en `template_config.json`.

**Solución Implementada:**
1. **Modificación en `web_screenshot_robot.py`**:
   - Se actualizó el método `send_to_google_sheets` para aceptar el parámetro `template_key`.
   - Se actualizó el método `run_automation` para pasar este parámetro.
   - Ahora el robot envía explícitamente qué plantilla está usando.
2. **Modificación en `bbva_automation_gui.py`**:
   - Se actualizó la llamada al robot para incluir el `template_key` seleccionado en la interfaz.

## Estado Actual
✅ **Autenticación:** Funcionando (Cookies persistentes).
✅ **Conexión:** Funcionando (Apps Script accesible).
✅ **Lógica de Negocio:** Funcionando (El robot ahora encuentra correctamente la carpeta y plantilla del usuario).
