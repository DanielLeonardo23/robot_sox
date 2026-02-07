# 📧 Actualizar Apps Script con Correo Específico

## 🎯 **Cambio Realizado**

Se modificó la función `sendConfirmationEmail()` para enviar correos a la dirección específica: **nayelymaria.poma@gmail.com**

## 📋 **Pasos para Actualizar**

### 1. **Acceder a Google Apps Script**

- Ve a [script.google.com](https://script.google.com)
- Abre el proyecto del robot de automatización

### 2. **Actualizar el Código**

- Reemplaza todo el contenido del archivo `Code.gs` con el nuevo código de `apps_script_code.js`
- **IMPORTANTE**: El código ahora envía correos a `nayelymaria.poma@gmail.com`

### 3. **Verificar Permisos**

- Al guardar, Google Apps Script te pedirá autorización para:
  - ✅ **Gmail**: Para enviar correos
  - ✅ **Drive**: Para acceder a archivos (ya existente)
  - ✅ **Sheets**: Para modificar hojas de cálculo (ya existente)

### 4. **Desplegar la Nueva Versión**

- Click en **"Deploy"** → **"New deployment"**
- Tipo: **"Web app"**
- Ejecutar como: **"Me"**
- Quien tiene acceso: **"Anyone"** (o según tu configuración)
- Click en **"Deploy"**

### 5. **Actualizar URL en Python**

- Copia la nueva URL del Web App
- Actualiza `template_config.json` con la nueva URL en `web_app_url`

## 📧 **Cambios Específicos**

### **Antes:**

```javascript
const userEmail = Session.getActiveUser().getEmail();
GmailApp.sendEmail(userEmail, ...);
```

### **Después:**

```javascript
const recipientEmail = 'nayelymaria.poma@gmail.com';
GmailApp.sendEmail(recipientEmail, ...);
```

## 🚀 **Probar la Funcionalidad**

### **Después de actualizar:**

```bash
python test_email_confirmation.py
```

### **Verificar:**

- 📧 **Revisa tu correo**: nayelymaria.poma@gmail.com
- 🔍 **Busca el asunto**: "✅ Confirmación: Checklist IPE ejecutado - 09.2025"
- 📱 **Verifica el diseño** profesional con colores BBVA

## ⚠️ **Notas Importantes**

### **Permisos de Gmail:**

- El usuario que ejecuta el Apps Script debe tener permisos para enviar correos
- Si no tienes permisos, puedes:
  1. **Agregar tu correo como destinatario adicional** (enviar a múltiples correos)
  2. **Configurar un trigger** que envíe el correo desde tu cuenta

### **Alternativa - Envío Múltiple:**

Si quieres enviar a múltiples correos, puedes modificar el código así:

```javascript
// Enviar a múltiples destinatarios
const recipientEmails = ["nayelymaria.poma@gmail.com", "otro@correo.com"];
const recipientEmail = recipientEmails.join(", ");

GmailApp.sendEmail(recipientEmail, subject, plainBody, {
  htmlBody: htmlBody,
  name: "Sistema de Automatización Checklist IPE",
});
```

---

**¡Listo! 🎉 Después de actualizar el Apps Script, todos los correos de confirmación se enviarán a nayelymaria.poma@gmail.com**
