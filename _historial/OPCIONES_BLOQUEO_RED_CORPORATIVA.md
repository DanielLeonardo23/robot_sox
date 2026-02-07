# 🛡️ Opciones ante Bloqueo de Red Corporativa (Firewall)

## 📊 Análisis de Tráfico del Robot
El robot necesita acceso específico que el Firewall corporativo (Ethernet) está bloqueando.

### ¿Qué envía el robot exactamente?
1.  **Destino:** `https://script.google.com` (Servidor de Google)
2.  **Puerto:** `443` (HTTPS Estándar)
3.  **Método:** `POST` (Envío de datos)
4.  **Contenido:** JSON que incluye:
    *   Cookies de autenticación (Credenciales de usuario).
    *   Imágenes capturadas (codificadas en Base64).
    *   Metadatos (Fecha, nombre de plantilla).

### ¿Por qué falla en Ethernet?
Las redes corporativas suelen tener una "Lista Blanca" estricta. Si `script.google.com` está catalogado como "Almacenamiento Personal" o "Scripting", el firewall "corta" la conexión antes de que salga.

---

## 🛠️ Opciones de Solución (De Inmediata a Largo Plazo)

### Opción 1: Usar la Red WiFi (✅ Solución Inmediata)
Si tu WiFi personal o de invitados **SÍ** funciona:
*   **Acción:** Conecta el PC a esa WiFi para ejecutar el robot.
*   **Ventaja:** Funciona YA. Sin burocracia.
*   **Desventaja:** Requiere cambiar de red.

### Opción 2: Configurar Proxy Manualmente (🔧 Solución Técnica)
Si la empresa tiene un Proxy específico para salir a internet que **no** está configurado automáticamente en Windows:
1.  Pregunta a IT: *"¿Cuál es la IP y Puerto del Proxy para salir a internet?"*
2.  Configúralo en Windows: **Configuración -> Red e Internet -> Proxy**.
    *   El robot detectará esta configuración automáticamente (gracias a mi último parche).

### Opción 3: Solicitar Regla de Firewall (🏢 Solución Corporativa)
Si necesitas usar el Ethernet obligatoriamente, debes pedir a Seguridad/IT que desbloqueen lo siguiente:

| Dato | Valor Requerido |
| :--- | :--- |
| **Dominio a Desbloquear** | `script.google.com` |
| **Subdominio (Opcional)** | `drive.google.com` (Para login inicial) |
| **Puertos** | `443` (HTTPS) |
| **Tipo de Tráfico** | Permitir `POST` requests |
| **Justificación** | "Automatización de reportes (RPA) hacia herramientas oficiales de Google Workspace." |

### Opción 4: Modo "Offline" / Diferido (💡 Alternativa Creativa)
*(Requiere programación adicional)*
Podríamos modificar el robot para que, si no hay internet:
1.  Guarde las imágenes y el JSON en una carpeta local (`/Pendientes`).
2.  Cuando tengas WiFi libre, ejecutes un "Sincronizador" que envíe todo de golpe.

---
**Recomendación:** Usa la **Opción 1 (WiFi)** mientras tramitas la **Opción 3 (Permisos)**.
