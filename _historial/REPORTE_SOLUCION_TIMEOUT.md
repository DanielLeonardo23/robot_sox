# 🛠️ Reporte de Solución: Error de Conexión (Timeout)

## 🚨 El Problema
Al ejecutar el robot (`.exe`) en un entorno corporativo o diferente al de desarrollo, se producía el siguiente error al intentar enviar datos a Google Sheets:
`HTTPSConnectionPool ... Max retries exceeded ... (Caused by ConnectTimeoutError)`

**Causa:**
El ejecutable no estaba detectando automáticamente la configuración de **Proxy** de la red corporativa. Mientras que Chrome lo hace automático, la librería de Python (`requests`) necesita instrucciones explícitas cuando corre empaquetada.

## ✅ La Solución Implementada
Se ha aplicado un "Parche de Proxy" en el núcleo del robot (`web_screenshot_robot.py`).

### Detalles Técnicos
1.  **Detección Automática:** Se añadió código para leer la configuración del sistema Windows:
    ```python
    import urllib.request
    system_proxies = urllib.request.getproxies()
    ```
2.  **Inyección de Proxy:** Si se detectan proxies, se inyectan forzosamente en la sesión de conexión:
    ```python
    session.proxies.update(system_proxies)
    session.trust_env = True
    ```
3.  **Logging:** Se agregaron trazas (`INFO` y `WARNING`) para verificar si el robot está detectando los proxies correctamente.

## 🚀 Cómo aplicar
La solución ya está aplicada en el código y el ejecutable ha sido reconstruido.

1.  **Copiar:** Llevar la carpeta **`1. Robot_Control_Sox`** completa al equipo destino.
2.  **Ejecutar:** Iniciar `BBVA_Control_Sox.exe`.
3.  **Verificar:** En el log, deberías ver un mensaje como:
    *   `🌐 Proxies detectados en el sistema: {...}` (Si hay proxy)
    *   `🌐 No se detectaron proxies...` (Si es conexión directa)

---
*Autor: Asistente de IA - Team Automatización*
*Fecha: 18/12/2025*
