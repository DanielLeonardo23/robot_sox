# 🤖 Robot de Control SOX - Automatización de Checklists

Este proyecto es una herramienta de automatización que captura evidencias (pantallazos) de diversas páginas web, las procesa y las inserta automáticamente en una hoja de Google Sheet mensual usando una plantilla predefinida.

## ✨ Características Principales

*   **GUI Amigable**: Interfaz gráfica moderna para configurar plantillas, URLs y tareas.
*   **Gestión de Plantillas**: Editor visual para mapear URLs a hojas y celdas específicas en Excel/Google Sheets.
*   **Integración Google Apps Script**: Conexión directa con Google Drive para crear carpetas mensuales y hojas de cálculo automáticamente.
*   **Notificaciones**: Envío de correos de confirmación y alertas a Google Chat.
*   **Modo Ejecución**: Capacidad de ejecutarse visualmente (Chrome) o en segundo plano (Headless).
*   **Persistencia de Sesión**: Mantiene las credenciales de SSO/Google activas para evitar re-logueos constantes.

---

## 📋 Requisitos Previos

1.  **Windows 10/11**.
2.  **Google Chrome** instalado.
3.  **Python 3.9+**.
4.  Acceso a **Google Drive** y permiso para crear archivos.

---

## 🚀 Instalación y Ejecución

### 1. Preparar el Entorno
Ejecuta el siguiente comando para instalar las librerías necesarias:
```bash
pip install -r requirements.txt
```

### 2. Iniciar la Aplicación
Para abrir la interfaz gráfica:
```bash
python bbva_automation_gui.py
```

---

## ⚙️ Configuración del Backend (Apps Script)

Para que el robot pueda crear hojas y guardar imágenes, necesita un "cerebro" en la nube. Sigue la guía detallada en:
👉 **[GUIA_DESPLIEGUE_APPS_SCRIPT.md](GUIA_DESPLIEGUE_APPS_SCRIPT.md)**

**Resumen Rápido:**
1.  Crea un proyecto en [script.google.com](https://script.google.com).
2.  Copia el código de `apps_script_code.js`.
3.  Despliégalo como "Aplicación web".
4.  **IMPORTANTE**: Configura "Ejecutar como: **Yo**" (Execute as Me).
5.  Copia la URL resultante.

### ¿Dónde pongo la URL?
1.  Abre el robot (`python bbva_automation_gui.py`).
2.  Clic en **"Editar Configuración"**.
3.  Ve a la pestaña **"🛠️ Técnico"**.
4.  Pega la URL en el campo **"URL del Web App"**.
5.  Guarda los cambios.

---

## 📸 Modos de Captura (Tipos de Funcionalidad)

El robot ofrece varios "modos" o comportamientos para tomar la captura, dependiendo de qué evidencia necesites recolectar. Puedes seleccionar estos modos en la pestaña **"Tareas de Captura"** del editor.

| Modo (Código) | Nombre en Editor | Descripción | ¿Cuándo usarlo? |
| :--- | :--- | :--- | :--- |
| **simple** | `simple` | **Captura Simple** | Toma una foto directa de lo que se ve en la pantalla al cargar el enlace. | Para páginas web estáticas, reportes o dashboards donde no hay que interactuar. |
| **focus** | `focus` | **Enfocar Elemento** | En Google Drive, busca un archivo o carpeta específico, hace scroll hasta él y lo **resalta** (selección azul). | Para demostrar que un archivo específico EXISTE dentro de una carpeta llena de cosas. |
| **focus_details** | `focus_details` | **Focus + Detalles** | Igual que el anterior, pero además abre el panel lateral de **"Detalles" (i)**. | Para mostrar metadatos: fecha de creación, ubicación, o quién es el propietario. |
| **focus_activity** | `focus_activity` | **Focus + Actividad** | Enfoca el archivo, abre el panel lateral y cambia a la pestaña **"Actividad"**. | **Vital para SOX**. Muestra el historial de quién modificó el archivo y cuándo. |
| **share_list** | `share_list` | **Lista de Compartidos** | Abre el modal de "Compartir" de la carpeta/archivo actual para ver quién tiene acceso. | Para auditar permisos de acceso. Muestra la lista completa de usuarios. |
| **focus_sharelist** | `focus_sharelist...` | **Resaltar Miembros** | Dentro del modal de compartir, resalta secciones específicas (Miembros o Invitados). | Para señalar grupos específicos de usuarios dentro de una lista larga de permisos. |

### 📂 Gestión de Carpetas
Ahora puedes organizar estas tareas en **Carpetas/Grupos**.
*   Al crear una tarea, usa el campo "Grupo" para asignarla.
*   Puedes "Apagar" (desactivar) carpetas enteras haciendo clic en su estado en la lista. Si una carpeta está apagada, el robot saltará todas sus tareas.

---

## 🧠 Arquitectura y Modos de Ejecución

El robot utiliza una arquitectura híbrida **Python + Google Apps Script**.

### ¿Por qué "Execute as: Me"?
El script está diseñado para ejecutarse con los permisos del **propietario del script** (Tú).
*   **Ventaja**: No necesitas gestionar permisos complejos para cada usuario que use el robot. Si tú tienes acceso a la carpeta Drive, el robot funciona.
*   **Limitación**: Todas las ediciones en el Excel aparecerán hechas por ti.

### ¿Se puede usar "Execute as: User accessing"?
**No con la versión actual.**
Cambiar a este modo requeriría una reescritura completa del sistema de autenticación para incluir OAuth2 (Login con Google dentro del robot), lo cual añade una complejidad innecesaria para esta herramienta interna.
*Para más detalles, ver: `ANALISIS_MODO_EJECUCION.md`*

---

## 🛠️ Solución de Problemas Frecuentes

### Error 401 / No Autorizado
*   Verifica que la URL del Apps Script sea correcta en la pestaña "Técnico".
*   Asegúrate de haber desplegado el script con acceso "Cualquiera" (Anyone) o "Cualquiera en BBVA".

### El navegador se cierra solo
*   El robot intenta reutilizar sesiones. Si hay conflicto, cierra las ventanas de Chrome abiertas manualmente y reintenta.

### Caracteres extraños en la configuración
*   El sistema usa codificación UTF-8. Evita abrir los archivos JSON con editores que no soporten UTF-8 (como el Notepad antiguo). Usa Notepad++, VS Code o el propio editor integrado del robot.

---

## 📞 Soporte
Desarrollado para el equipo de Control SOX.
Para reportar bugs, contactar al administrador del repositorio.
