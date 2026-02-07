# 📧 Instrucciones para Actualizar Apps Script con Envío de Correos

## 🎯 **Objetivo**

Agregar funcionalidad de envío automático de correos de confirmación después de cada ejecución exitosa del robot.

## 📋 **Pasos para Actualizar Apps Script**

### 1. **Acceder a Google Apps Script**

- Ve a [script.google.com](https://script.google.com)
- Abre el proyecto del robot de automatización

### 2. **Actualizar el Código**

- Reemplaza todo el contenido del archivo `Code.gs` con el nuevo código de `apps_script_code.js`
- **IMPORTANTE**: El nuevo código incluye la función `sendConfirmationEmail()` al final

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

## 📧 **Funcionalidad del Correo**

### **Contenido del Correo:**

- ✅ **Asunto**: "✅ Confirmación: Checklist IPE ejecutado - MM.YYYY"
- ✅ **Plantilla específica** ejecutada
- ✅ **Período** (mes/año)
- ✅ **Nombre del archivo** creado
- ✅ **Fecha y hora** de ejecución
- ✅ **Estadísticas** de imágenes procesadas
- ✅ **Enlace directo** a la plantilla en Google Sheets
- ✅ **Diseño profesional** con colores BBVA

### **Destinatario:**

- 📧 Se envía automáticamente al **correo del usuario** que ejecuta el Apps Script
- 🔒 **Seguro**: Solo el usuario autorizado recibe el correo

### **Características:**

- 🎨 **Diseño HTML** profesional con colores BBVA (#004481)
- 📱 **Responsive** para móviles y desktop
- 📊 **Estadísticas visuales** de la ejecución
- 🔗 **Enlace directo** a la plantilla creada
- ⏰ **Timestamp** de ejecución

## 🚀 **Prueba de Funcionamiento**

### **Después de actualizar:**

1. Ejecuta el robot desde la GUI
2. Completa una ejecución exitosa
3. Verifica que recibas el correo de confirmación
4. El correo debe contener todos los detalles de la ejecución

## ⚠️ **Notas Importantes**

### **Permisos Requeridos:**

- El usuario debe autorizar el acceso a Gmail
- Solo se envía al correo del usuario que ejecuta el script
- No se requiere configuración adicional de correo

### **Manejo de Errores:**

- Si falla el envío del correo, **NO afecta** la ejecución principal
- Los errores de correo se registran en los logs del Apps Script
- La plantilla se crea normalmente aunque falle el correo

### **Personalización:**

- Los colores y diseño están configurados con la identidad BBVA
- El contenido se adapta automáticamente según la plantilla ejecutada
- Se puede modificar el diseño HTML en la función `sendConfirmationEmail()`

## 🔧 **Solución de Problemas**

### **Si no recibes el correo:**

1. Verifica que autorizaste Gmail en Apps Script
2. Revisa la carpeta de spam
3. Verifica los logs del Apps Script para errores

### **Si hay errores de permisos:**

1. Ve a Apps Script → Configuración
2. Verifica que Gmail esté habilitado
3. Re-autoriza los permisos si es necesario

---

**¡Listo! 🎉 Después de seguir estos pasos, cada ejecución exitosa enviará automáticamente un correo de confirmación profesional.**
