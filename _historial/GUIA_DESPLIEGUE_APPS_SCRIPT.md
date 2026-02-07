# Guía de Despliegue: Backend Google Apps Script

Esta guía detalla paso a paso cómo crear, configurar y desplegar el script de servidor (Google Apps Script) necesario para que el **Robot Control SOX** funcione correctamente (creación de plantillas, inserción de imágenes, etc.).

## 1. Crear el Proyecto

1.  Abre tu navegador (Chrome recomendado) y asegúrate de haber iniciado sesión con tu cuenta corporativa (BBVA) o la cuenta de Google que gestionará los archivos de Drive.
2.  Ve a [script.google.com](https://script.google.com/).
3.  Haz clic en el botón grande **"Nuevo proyecto"** (arriba a la izquierda).
4.  En la nueva pestaña, haz clic donde dice "Proyecto sin título" (arriba) y ponle un nombre reconocible, por ejemplo: `Backend_Robot_SOX`.

## 2. Copiar el Código

1.  En el editor de Apps Script, verás un archivo llamado `Código.gs` con una función vacía `myFunction()`. Borra todo ese contenido.
2.  Abre el archivo `apps_script_code.js` que viene con este proyecto (está en la carpeta del robot).
3.  Copia **todo** el contenido de `apps_script_code.js`.
4.  Pégalo en el editor de Apps Script (en `Código.gs`).
5.  Haz clic en el icono de **Guardar** (disquete 💾) o presiona `Ctrl + S`.

## 3. Despliegue (Importante)

Para que el robot pueda comunicarse con este script, debes publicarlo como una aplicación web.

1.  Haz clic en el botón azul **"Implantar"** (arriba a la derecha) -> **"Nueva implantación"**.
2.  En la ventana que aparece, haz clic en el engranaje (⚙️) al lado de "Seleccionar tipo" y elige **"Aplicación web"**.
3.  Configura los campos **EXACTAMENTE** así:
    *   **Descripción**: `Version 2 - Emails propios` (o lo que quieras).
    *   **Ejecutar como**: `Usuario que accede a la aplicación web` (User accessing the web app).
        *   *ESTO ES CLAVE:* Hace que el script "se convierta" en el usuario que está ejecutando el robot.
        *   Los correos saldrán desde *su* cuenta de Gmail/BBVA.
    *   **Quién tiene acceso**: 
        *   **"Cualquier usuario que tenga una cuenta de Google"**.
        *   *Nota:* NO elijas "Solo yo", o nadie más podrá usarlo.

4.  Haz clic en **"Implantar"**.

## 4. Autorización

Al implantar por primera vez, Google te pedirá permisos:

1.  Haz clic en **"Autorizar acceso"**.
2.  Selecciona tu cuenta de Google.
3.  Es probable que veas una pantalla de advertencia: *"Google no ha verificado esta aplicación"*. Esto es normal porque es un script privado.
    *   Haz clic en **"Advanced"** (Configuración avanzada) abajo a la izquierda (texto pequeño).
    *   Haz clic en **"Go to Backend_Robot_SOX (unsafe)"** (Ir a ... no seguro).
4.  En la siguiente pantalla, verás los permisos que pide (Ver y administrar archivos de Drive, hojas de cálculo, enviar correos). Haz clic en **"Allow"** (Permitir).

## 5. Obtener la URL

Una vez autorizado, verás una ventana con "La implantación se ha actualizado".

1.  Busca el campo **"Aplicación web"** que muestra una URL larga terminada en `/exec`.
2.  Haz clic en **"Copiar"**.

## 6. Configurar el Robot

Ahora necesitas decirle a tu robot que use este nuevo "cerebro":

1.  Abre la aplicación del robot (`bbva_automation_gui.py` o el ejecutable).
2.  Haz clic en el botón azul **"Editar Configuración"**.
3.  Ve a la nueva pestaña **"🛠️ Técnico"**.
4.  En el campo **"URL del Web App (Apps Script)"**, borra lo que haya y **PEGA** la URL que copiaste en el paso 5.
5.  (Opcional) Si configuraste un espacio de Google Chat nuevo, pega también su Webhook aquí.
6.  Haz clic en **"Guardar Configuración"**.

¡Listo! Tu robot ahora está conectado a tu propio backend de Apps Script.

### Nota sobre Webhook de Google Chat
Si también deseas configurar las notificaciones de chat:
1. Ve al espacio de Google Chat.
2. Haz clic en el nombre del espacio (arriba) -> "Apps e integraciones".
3. "Gestionar webhooks".
4. Crea uno nuevo (nombre "Robot", avatar opcional).
5. Copia la URL que te da y pégala en el campo "Webhook de Google Chat" en la pestaña "Técnico".
