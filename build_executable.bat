@echo off
setlocal
echo ========================================================
echo        GENERADOR DE EJECUTABLE (Build Script)
echo ========================================================
echo.

echo 1. Verificando instalacion de PyInstaller...
pip install pyinstaller pillow selenium tk
if %errorlevel% neq 0 (
    echo Error instalando dependencias. Verifica tu conexion a internet.
    pause
    exit /b 1
)

echo.
echo 2. Limpiando compilaciones anteriores...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "*.spec" del "*.spec"

echo.
echo 3. Generando ejecutable...
echo    Esto puede tardar unos minutos. Por favor espere.
echo.

pyinstaller --noconsole --onedir --clean ^
    --name "Robot_Control_Sox" ^
    --icon "robot_icon.ico" ^
    --add-data "3. Configuracion;3. Configuracion" ^
    --add-data "gui;gui" ^
    --hidden-import "PIL" ^
    --hidden-import "PIL._tkinter_finder" ^
    --hidden-import "babel.numbers" ^
    bbva_automation_gui.py

if %errorlevel% neq 0 (
    echo.
    echo X Error durante la compilacion.
    pause
    exit /b 1
)

echo.
echo 4. Copiando archivos adicionales...

echo Copiando ChromeDriver...
copy "chromedriver.exe" "dist\Robot_Control_Sox\chromedriver.exe" >nul
if exist "2. ChromeDriver" (
    xcopy /E /I /Y "2. ChromeDriver" "dist\Robot_Control_Sox\2. ChromeDriver" >nul
)

echo Copiando carpetas de estructura...
if not exist "dist\Robot_Control_Sox\4. Images" mkdir "dist\Robot_Control_Sox\4. Images"
if not exist "dist\Robot_Control_Sox\5. Credentials" mkdir "dist\Robot_Control_Sox\5. Credentials"
if not exist "dist\Robot_Control_Sox\_historial" mkdir "dist\Robot_Control_Sox\_historial"

echo.
echo ========================================================
echo            COMPILACION COMPLETADA CON EXITO
echo ========================================================
echo.
echo El ejecutable se encuentra en:
echo    %CD%\dist\Robot_Control_Sox\Robot_Control_Sox.exe
echo.
echo Puedes copiar la carpeta "dist\Robot_Control_Sox" completa
echo a cualquier otra computadora.
echo.
pause
