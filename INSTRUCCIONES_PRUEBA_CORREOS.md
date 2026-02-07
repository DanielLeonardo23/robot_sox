# 📧 Instrucciones para Probar Funcionalidad de Correos

## 🎯 Objetivo
Probar todas las funciones de envío de correos en la Gestión de Archivos Automatizables.

## 📋 Pre-requisitos

1. ✅ Tener Python instalado
2. ✅ Tener Chrome instalado
3. ✅ Haber iniciado sesión en Google al menos una vez
4. ✅ Tener configurado el `apps_script_url` en `template_config.json`

## 🚀 Método 1: Script Automatizado de Pruebas

### Ejecutar el script de pruebas:

```powershell
cd "d:\Ejecutable Robot-20251217T044940Z-1-001\1. Robot_Control_Sox_CF"
python test_email_functionality.py
```

### ¿Qué hace el script?

El script ejecuta automáticamente:

1. ✅ Inicializa la GUI
2. ✅ Crea el robot
3. ✅ Configura el driver de Chrome
4. ✅ Abre la ventana de gestión de archivos
5. ✅ Carga archivos de prueba
6. ✅ Configura correo de prueba (daniel.escribas@bbva.com)
7. ✅ Guarda la configuración
8. ✅ Envía correo de prueba
9. ✅ Verifica plantilla de correo
10. ✅ Prueba edición de plantilla

### Resultados esperados:

```
🎉 ¡TODAS LAS PRUEBAS PASARON EXITOSAMENTE!

✅ Pruebas exitosas: 12
❌ Errores: 0
⚠️  Advertencias: 0
```

## 🧪 Método 2: Prueba Manual Paso a Paso

### Paso 1: Iniciar la aplicación

```powershell
python bbva_automation_gui.py
```

### Paso 2: Iniciar sesión (si es necesario)

1. Haz clic en "🔐 Iniciar Sesión"
2. Espera a que se abra Chrome
3. Inicia sesión en Google Drive
4. Cierra el navegador

### Paso 3: Abrir Gestión de Archivos

1. Haz clic en "📁 Gestión de Archivos"
2. Selecciona plantilla: **checklist_ipe_ird**
3. Selecciona año: **2025**
4. Selecciona mes: **Agosto**
5. Haz clic en "📂 Cargar Archivos"

### Paso 4: Configurar correo para una tarea

1. Haz doble clic en cualquier archivo de la lista
2. En el diálogo que aparece:
   - **Destinatario:** `daniel.escribas@bbva.com`
   - **CC (opcional):** `test.cc@bbva.com`
3. Haz clic en "💾 Guardar"

### Paso 5: Enviar correo de prueba

1. Haz doble clic nuevamente en el mismo archivo
2. Verifica que el correo esté guardado
3. Haz clic en "📧 Enviar Correo"
4. Confirma el envío si aparece un diálogo

### Paso 6: Verificar logs en consola

Deberías ver en la consola:

```
================================================================================
📧 DIAGNÓSTICO: send_individual_email iniciado
================================================================================
📊 task_name = NOMBRE_TAREA
📊 recipient = daniel.escribas@bbva.com
✅ Robot actualizado en file_manager
✅ Robot y driver disponibles
📧 Preparando envío vía JavaScript...
🚀 Ejecutando script JavaScript...
✅ Script ejecutado exitosamente
================================================================================
```

### Paso 7: Verificar correo recibido

1. Abre Gmail de daniel.escribas@bbva.com
2. Busca el correo de recordatorio
3. Verifica:
   - ✅ Asunto correcto
   - ✅ Mensaje correcto
   - ✅ CC recibido (si lo configuraste)

## 🧪 Pruebas Adicionales

### Prueba 1: Correos por tarea (no por mes)

1. Configura correo para tarea "AUTO" en Agosto
2. Cambia a Octubre
3. Carga archivos
4. Verifica que la tarea "AUTO" tenga el mismo correo guardado

### Prueba 2: Editar plantilla de correo

1. En Gestión de Archivos, haz clic en "✏️ Editar Plantilla"
2. Modifica el asunto y mensaje
3. Guarda
4. Envía un correo de prueba
5. Verifica que use la nueva plantilla

### Prueba 3: Verificación de archivos

1. Haz clic en "✓ Verificar Todos"
2. Espera a que se abra Chrome
3. Verifica que marque archivos como ✅ o ❌
4. Los archivos faltantes (❌) son candidatos para envío de correo

## 📊 Checklist de Funcionalidades

- [ ] Robot se inicializa correctamente
- [ ] Driver de Chrome se abre
- [ ] Archivos se cargan correctamente
- [ ] Correos se guardan por tarea
- [ ] Correos persisten entre meses
- [ ] Envío de correo funciona
- [ ] Plantilla de correo es editable
- [ ] Logs muestran información detallada
- [ ] No hay errores en consola
- [ ] Correo llega a destinatario

## ❌ Solución de Problemas

### Error: "Robot no inicializado"

**Solución:** Asegúrate de haber iniciado sesión primero o que el robot se haya creado automáticamente.

### Error: "URL de Apps Script no configurada"

**Solución:** Verifica que `template_config.json` tenga:
```json
{
  "apps_script_config": {
    "web_app_url": "https://script.google.com/macros/s/TU_ID/exec"
  }
}
```

### Error: "Driver del navegador no activo"

**Solución:** Cierra todos los Chrome abiertos y vuelve a intentar.

### El correo no llega

**Posibles causas:**
1. URL de Apps Script incorrecta
2. Apps Script no tiene permisos
3. Correo en spam
4. Error en la función `sendReminderEmail` de app.gs

## 📝 Notas Importantes

1. **Logs extensivos:** Todos los pasos se registran en la consola
2. **Correos por tarea:** Los correos se guardan por nombre de tarea, no por mes
3. **Persistencia:** Los correos se guardan en `saved_emails.json`
4. **Plantillas:** Las plantillas se guardan en `email_templates.json`

## 🎉 Éxito

Si todas las pruebas pasan, verás:

```
🎉 ¡TODAS LAS PRUEBAS PASARON EXITOSAMENTE!
```

Y recibirás un correo en daniel.escribas@bbva.com con el recordatorio.

---

**AUTOR:** Nayely María Poma Quispe  
**Código:** P044293
