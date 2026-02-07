# 📋 Instrucciones para Actualizar Apps Script

## 🔄 **Paso 1: Actualizar el Código de Apps Script**

1. Ve a [Google Apps Script](https://script.google.com/)
2. Abre tu proyecto existente
3. Reemplaza **TODO** el código actual con el contenido del archivo `apps_script_code.js`

## 🔄 **Paso 2: Verificar Configuración**

El nuevo código ya no usa IDs de carpetas hardcodeados, sino que:

- Busca automáticamente la carpeta `"2. Checklist de IPE"`
- Crea la estructura de carpetas automáticamente
- Organiza por año y mes

## 🔄 **Paso 3: Crear Estructura de Carpetas**

Antes de probar, asegúrate de tener en Google Drive:

```
📁 2. Checklist de IPE/
├── 📄 Plantilla - Checklist IPE - IRD.xlsx
└── 📁 Repositorio/
    └── 📁 2025/
        └── 📁 Julio/
```

## 🔄 **Paso 4: Desplegar Web App**

1. Haz clic en "Deploy" → "New deployment"
2. Tipo: "Web app"
3. Execute as: "Me"
4. Who has access: "Anyone"
5. Haz clic en "Deploy"
6. Copia la nueva URL del Web App

## 🔄 **Paso 5: Actualizar URL en Configuración**

Actualiza la URL en `template_config.json` con la nueva URL del Web App.

## ✅ **Listo para Probar**

Una vez completados estos pasos, puedes ejecutar:

```bash
python test_integration.py
```

## 📝 **Notas Importantes**

- El sistema ahora crea automáticamente la estructura de carpetas
- Las imágenes se guardan en `Repositorio/Año/Mes/`
- Los spreadsheets se guardan en `2. Checklist de IPE/Año/`
- El formato de mes es "MM.YYYY" (ej: "07.2025")
