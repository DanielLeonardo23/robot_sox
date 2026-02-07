# Especificación Técnica: Migración a "Usuario que accede"

Este documento detalla **exactamente qué cambios de código e infraestructura** se requieren si decides cambiar el modo de ejecución del Apps Script a **"Usuario que accede a la aplicación web"**.

> **⚠️ Advertencia**: Este es un cambio mayor de arquitectura. Requiere programación avanzada en Python y configuración en Google Cloud Platform.

---

## 1. Cambios en Infraestructura (Google Cloud)

Antes de tocar el código, necesitas un proyecto en Google Cloud para gestionar las identidades.

1.  **Crear Proyecto GCP**: Ir a `console.cloud.google.com` y crear un proyecto.
2.  **Habilitar APIs**: Activar `Google Drive API` y `Google Sheets API`.
3.  **Configurar Pantalla de Consentimiento OAuth**:
    *   Tipo: Interno (solo usuarios de tu organización).
    *   Scopes: `/auth/drive.file`, `/auth/spreadsheets`.
4.  **Crear Credenciales**:
    *   Crear "ID de cliente de OAuth" -> Tipo "Aplicación de escritorio".
    *   Descargar el archivo JSON (`client_secret.json`).
    *   **Acción requerida**: Colocar este archivo `client_secret.json` dentro de la carpeta `5. Credentials/` del robot.

---

## 2. Nuevas Dependencias (Python)

El robot necesitará librerías para manejar el "Login con Google".

**Acción requerida**: Agregar a `requirements.txt` e instalar:
```text
google-auth
google-auth-oauthlib
google-auth-httplib2
```

---

## 3. Nuevo Módulo de Autenticación (`auth_manager.py`)

Necesitas crear un nuevo script que maneje el inicio de sesión del usuario.

**Acción requerida**: Crear `auth_manager.py` con lógica para:
1.  Buscar un token guardado (`token.json`).
2.  Si no existe o expiró, abrir el navegador web para que el usuario se loguee.
3.  Recibir el código de autorización de Google.
4.  Guardar el nuevo token para no pedir login cada vez.

```python
# Pseudo-código del nuevo módulo
def get_authenticated_creds():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file('client_secret.json', SCOPES)
        creds = flow.run_local_server(port=0)
        # Guardar token
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    return creds
```

---

## 4. Modificar `google_sheets_integration.py`

El integrador actual solo envía peticiones "mudas". Hay que enseñarle a hablar con el Token de Identidad.

**Acción requerida**: Cambiar el método `_get_http_session` o la llamada `post`:

**Código Actual (A borrar):**
```python
response = http_session.post(self.apps_script_url, json=payload)
```

**Código Nuevo (A implementar):**
```python
import google.auth.transport.requests
from google.oauth2.credentials import Credentials

# Obtener credenciales del auth_manager
creds = auth_manager.get_authenticated_creds()

# Inyectar el token en la cabecera
headers = {
    'Authorization': f'Bearer {creds.token}',
    'Content-Type': 'application/json'
}
response = requests.post(self.apps_script_url, json=payload, headers=headers)
```

---

## 5. Gestión de Permisos (Google Drive)

Este es el cambio operativo más grande.

*   **Antes**: Solo TÚ necesitabas permiso en la carpeta.
*   **Ahora**: Si "Pepito" ejecuta el robot, el script intentará escribir en la carpeta usando la cuenta de "Pepito".
*   **Acción requerida**: Debes entrar a Google Drive y compartir la carpeta `Checklists_Automatizados` (y las plantillas) con **TODOS** los correos de las personas que vayan a usar el robot, dándoles permiso de "Editor".

---

## Resumen de Esfuerzo Estimado

| Tarea | Complejidad | Tiempo Estimado |
| :--- | :--- | :--- |
| Configuración GCP | Media | 2-3 horas |
| Programación Auth | Alta | 4-6 horas |
| Testing/Depuración | Media | 3-4 horas |
| **Total** | **Alta** | **~2 días de trabajo** |
