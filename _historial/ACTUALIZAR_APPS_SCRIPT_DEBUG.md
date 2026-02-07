# 🔧 Actualizar Apps Script con Debug de Correos

## 🎯 **Problema Identificado**

El payload se está enviando correctamente desde Python, pero el Apps Script no está enviando los correos. Necesitamos agregar logs de debug para identificar dónde está fallando.

## 📋 **Cambios Realizados en Apps Script**

### **1. Logs de Debug Agregados:**

```javascript
// En handleInsertImages
console.log("📧 Intentando enviar correo de confirmación...");
console.log("📧 Email config recibido:", JSON.stringify(data.email_config));

try {
  sendConfirmationEmail(templateConfig, monthYear, response, data.email_config);
  console.log("📧 Correo de confirmación enviado exitosamente");
} catch (emailError) {
  console.error("❌ Error al enviar correo de confirmación:", emailError);
}
```

### **2. Función Actualizada:**

```javascript
function sendConfirmationEmail(
  templateConfig,
  monthYear,
  response,
  emailConfig
) {
  // Ahora recibe emailConfig como parámetro
  const recipients = emailConfig.recipients || ["nayelymaria.poma@gmail.com"];
  const senderName =
    emailConfig.sender_name || "Sistema de Automatización Checklist IPE";
}
```

## 🚀 **Pasos para Actualizar**

### **1. Acceder a Google Apps Script**

- Ve a [script.google.com](https://script.google.com)
- Abre el proyecto del robot de automatización

### **2. Actualizar el Código**

- Reemplaza todo el contenido del archivo `Code.gs` con el nuevo código de `apps_script_code.js`
- **IMPORTANTE**: El código ahora incluye logs de debug para correos

### **3. Desplegar la Nueva Versión**

- Click en **"Deploy"** → **"New deployment"**
- Tipo: **"Web app"**
- Ejecutar como: **"Me"**
- Quien tiene acceso: **"Anyone"** (o según tu configuración)
- Click en **"Deploy"**

### **4. Actualizar URL en Python**

- Copia la nueva URL del Web App
- Actualiza `template_config.json` con la nueva URL en `web_app_url`

## 🧪 **Probar la Funcionalidad**

### **Después de actualizar:**

```bash
python debug_email_payload.py
```

### **Verificar en los logs del Apps Script:**

1. Ve a Apps Script → **"Ejecuciones"**
2. Busca la ejecución más reciente
3. Verifica que aparezcan los logs:
   - `📧 Intentando enviar correo de confirmación...`
   - `📧 Email config recibido: {...}`
   - `📧 Correo de confirmación enviado exitosamente`

## 🔍 **Posibles Problemas**

### **Si no aparecen los logs:**

- La función `sendConfirmationEmail` no se está llamando
- Hay un error en la lógica de `handleInsertImages`

### **Si aparecen logs pero no se envían correos:**

- Problema de permisos de Gmail
- Error en la configuración de destinatarios
- Problema con el formato del correo

### **Si hay errores en los logs:**

- Revisar el mensaje de error específico
- Verificar permisos de Gmail
- Comprobar formato de correos

---

**¡Después de actualizar el Apps Script, podremos ver exactamente dónde está fallando el envío de correos! 🔧**
