@echo off
echo 🤖 Activando Robot de Capturas de Pantalla
echo ========================================

REM Activar entorno virtual
call .venv\Scripts\activate.bat

echo ✅ Entorno virtual activado
echo.
echo 📖 Comandos disponibles:
echo   python web_screenshot_robot.py          - Ejecutar con URLs predefinidas
echo   python run_robot.py mis_urls.txt        - Ejecutar con archivo de URLs
echo   python setup_selenium_profile.py --info - Ver información del perfil
echo.
echo 💡 Para salir del entorno virtual: deactivate
echo.

REM Mantener la ventana abierta
cmd /k 