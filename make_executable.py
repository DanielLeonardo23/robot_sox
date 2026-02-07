import os
import sys
import shutil
import subprocess
import time

def print_header(text):
    print("\n" + "="*60)
    print(f" {text}")
    print("="*60 + "\n")

def install_dependencias():
    print("📦 [1/4] Verificando e instalando dependencias de compilación...")
    requeridos = ["pyinstaller", "pillow", "selenium", "tk"]
    
    for req in requeridos:
        try:
            print(f"   - Verificando {req}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", req], stdout=subprocess.DEVNULL)
        except Exception as e:
            print(f"   ❌ Error instalando {req}: {e}")
            sys.exit(1)
    print("   ✅ Dependencias listas.")

def limpiar_area():
    print("🧹 [2/4] Limpiando archivos temporales...")
    folders = ["build", "dist"]
    files = ["Robot_Control_Sox.spec"]
    
    for folder in folders:
        if os.path.exists(folder):
            shutil.rmtree(folder)
            print(f"   - Eliminada carpeta: {folder}")
            
    for f in files:
        if os.path.exists(f):
            os.remove(f)
            print(f"   - Eliminado archivo: {f}")

def compilar():
    print("🔨 [3/4] Compilando ejecutable (esto puede tardar)...")
    
    # Definir los argumentos de PyInstaller
    args = [
        sys.executable, "-m", "PyInstaller",
        "--noconsole",
        "--onedir",
        "--clean",
        "--name", "Robot_Control_Sox",
        # Incluir carpetas de datos (SRC;DEST)
        "--add-data", f"3. Configuracion{os.pathsep}3. Configuracion",
        "--add-data", f"gui{os.pathsep}gui",
        # Importaciones ocultas necesarias
        "--hidden-import", "PIL",
        "--hidden-import", "PIL._tkinter_finder",
        "--hidden-import", "babel.numbers",
        # Script principal
        "bbva_automation_gui.py"
    ]
    
    try:
        subprocess.check_call(args)
        print("   ✅ Compilación exitosa.")
    except subprocess.CalledProcessError:
        print("   ❌ Error crítico durante la compilación.")
        sys.exit(1)

def copiar_assets():
    print("📂 [4/4] Copiando recursos externos...")
    
    base_dist = os.path.join("dist", "Robot_Control_Sox")
    
    # 1. Copiar chromedriver.exe
    driver_src = "chromedriver.exe"
    driver_dest = os.path.join(base_dist, "chromedriver.exe")
    
    if os.path.exists(driver_src):
        shutil.copy2(driver_src, driver_dest)
        print("   - Copiado: chromedriver.exe")
    else:
        print(f"   ⚠️ ADVERTENCIA: No se encontró {driver_src}. El usuario final deberá tenerlo.")

    # 2. Copiar carpeta de drivers si existe
    drivers_src = "2. ChromeDriver"
    drivers_dest = os.path.join(base_dist, "2. ChromeDriver")
    if os.path.exists(drivers_src):
        if os.path.exists(drivers_dest): shutil.rmtree(drivers_dest)
        shutil.copytree(drivers_src, drivers_dest)
        print(f"   - Copiada carpeta: {drivers_src}")

    # 3. Crear carpetas vacías necesarias
    folders_to_create = ["4. Images", "5. Credentials", "_historial"]
    for folder in folders_to_create:
        path = os.path.join(base_dist, folder)
        os.makedirs(path, exist_ok=True)
        print(f"   - Creada carpeta estrucutral: {folder}")

    # 4. Copiar carpeta de Configuración COMPLETA
    config_src = "3. Configuracion"
    config_dest = os.path.join(base_dist, "3. Configuracion")
    
    if os.path.exists(config_src):
        # Si ya existe en el destino (por PyInstaller), la borramos para asegurar copia fresca
        if os.path.exists(config_dest):
            shutil.rmtree(config_dest)
        
        shutil.copytree(config_src, config_dest)
        print(f"   - Copiada carpeta COMPLETA: {config_src} -> {config_dest}")
    else:
        # Fallback: Crear carpeta y advertir
        os.makedirs(config_dest, exist_ok=True)
        print(f"   ⚠️ ADVERTENCIA: No se encontró la carpeta '{config_src}' en el origen.")


def crear_zip():
    print("\n📦 Creando archivo ZIP portable...")
    shutil.make_archive("Robot_Sox_Portable", 'zip', "dist", "Robot_Control_Sox")
    print("   ✅ Archivo 'Robot_Sox_Portable.zip' creado exitosamente.")

if __name__ == "__main__":
    print_header("GENERADOR DE EJECUTABLE AUTOMÁTICO - ROBOT SOX")
    
    install_dependencias()
    limpiar_area()
    compilar()
    copiar_assets()
    crear_zip()
    
    print_header("PROCESO TERMINADO")
    print("El ejecutable listo para distribuir está en:")
    print(f" -> Carpeta: {os.path.abspath(os.path.join('dist', 'Robot_Control_Sox'))}")
    print(f" -> ZIP:     {os.path.abspath('Robot_Sox_Portable.zip')}")
    print("\nEntregue ese ZIP o carpeta al usuario final. NO necesitan Python instalado.")
    input("\nPresione ENTER para salir...")
