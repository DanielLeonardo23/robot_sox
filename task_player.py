import logging
import os
import sys
import time
import json
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger("TaskPlayer")

def get_relative_path(path):
    """Obtiene ruta relativa al script"""
    base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, path)

def setup_driver():
    """Configura el driver con perfil persistente"""
    chrome_options = Options()
    
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-setuid-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--remote-allow-origins=*")
    
    profile_dir = get_relative_path("chrome_selenium_profile")
    profile_dir = os.path.abspath(profile_dir)
    os.makedirs(profile_dir, exist_ok=True)
    chrome_options.add_argument(f"--user-data-dir={profile_dir}")
    chrome_options.add_argument("--profile-directory=selenium_profile")
    chrome_options.add_argument("--remote-debugging-port=9224")
    
    portable_chrome_path = get_relative_path("chrome-win64/chrome.exe")
    if os.path.exists(portable_chrome_path):
        chrome_options.binary_location = portable_chrome_path
    
    chromedriver_path = get_relative_path("2. ChromeDriver/chromedriver.exe")
    if not os.path.exists(chromedriver_path):
        print("❌ chromedriver.exe no encontrado")
        sys.exit(1)
        
    service = Service(chromedriver_path)
    try:
        driver = webdriver.Chrome(service=service, options=chrome_options)
        return driver
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n⚠️  Cierra todas las ventanas de Chrome y vuelve a intentar.")
        sys.exit(1)

def find_element_by_selector(driver, selector_data):
    """Encuentra un elemento usando el selector grabado"""
    try:
        if selector_data['type'] == 'id':
            return driver.find_element(By.ID, selector_data['value'])
        
        elif selector_data['type'] == 'aria_label':
            return driver.find_element(By.XPATH, f"//*[@aria-label='{selector_data['value']}']")
        
        elif selector_data['type'] == 'title':
            return driver.find_element(By.XPATH, f"//*[@title='{selector_data['value']}']")
        
        elif selector_data['type'] == 'role_label':
            return driver.find_element(By.XPATH, f"//*[@role='{selector_data['role']}'][@aria-label='{selector_data['label']}']")
        
        elif selector_data['type'] == 'role_text':
            return driver.find_element(By.XPATH, f"//*[@role='{selector_data['role']}' and contains(., '{selector_data['text']}')]")
        
        elif selector_data['type'] == 'text':
            return driver.find_element(By.XPATH, f"//*[contains(., '{selector_data['value']}')]")
        
        elif selector_data['type'] == 'xpath':
            return driver.find_element(By.XPATH, selector_data['value'])
        
        else:
            return None
    except Exception as e:
        logger.warning(f"⚠️  No se pudo encontrar elemento: {e}")
        return None

def play_action(driver, action, index, total):
    """Reproduce una acción grabada"""
    print(f"\n[{index}/{total}] Ejecutando: {action['type'].upper()}")
    
    if action['type'] == 'navigate':
        print(f"   🌐 Navegando a: {action['url']}")
        driver.get(action['url'])
        time.sleep(2)
        return True
    
    elif action['type'] == 'click':
        print(f"   🖱️  Haciendo clic en: {action['text'][:50]}")
        element = find_element_by_selector(driver, action['selector'])
        
        if element:
            try:
                # Intentar clic directo
                element.click()
                print("   ✅ Clic exitoso")
                time.sleep(1)
                return True
            except:
                # Fallback: JavaScript click
                try:
                    driver.execute_script("arguments[0].click();", element)
                    print("   ✅ Clic exitoso (JS)")
                    time.sleep(1)
                    return True
                except Exception as e:
                    print(f"   ❌ Error al hacer clic: {e}")
                    return False
        else:
            print("   ❌ Elemento no encontrado")
            return False
    
    return False

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("="*70)
    print("▶️   REPRODUCTOR DE TAREAS - TASK PLAYER")
    print("="*70)
    
    # Listar tareas disponibles
    tasks_dir = get_relative_path("3. Configuracion/recorded_tasks")
    if not os.path.exists(tasks_dir):
        print("❌ No hay tareas grabadas. Usa scraper_recorder.py primero.")
        sys.exit(1)
    
    task_files = [f for f in os.listdir(tasks_dir) if f.endswith('.json')]
    
    if not task_files:
        print("❌ No hay tareas grabadas. Usa scraper_recorder.py primero.")
        sys.exit(1)
    
    print("\n📋 Tareas disponibles:")
    for i, task_file in enumerate(task_files, 1):
        print(f"   {i}. {task_file.replace('.json', '')}")
    
    print("\n📝 Selecciona una tarea (número):")
    try:
        choice = int(input("Opción: ").strip())
        if choice < 1 or choice > len(task_files):
            print("❌ Opción inválida")
            sys.exit(1)
        
        selected_file = task_files[choice - 1]
    except:
        print("❌ Entrada inválida")
        sys.exit(1)
    
    # Cargar tarea
    task_path = os.path.join(tasks_dir, selected_file)
    with open(task_path, 'r', encoding='utf-8') as f:
        task_data = json.load(f)
    
    print(f"\n✅ Tarea cargada: {task_data['task_name']}")
    print(f"📊 Total de acciones: {task_data['total_actions']}")
    print(f"📅 Grabada el: {task_data['recorded_at']}")
    
    input("\n⏸️  Presiona ENTER para comenzar la reproducción...")
    
    driver = setup_driver()
    
    print("\n▶️  REPRODUCIENDO TAREA...")
    print("="*70)
    
    success_count = 0
    fail_count = 0
    
    for i, action in enumerate(task_data['actions'], 1):
        if play_action(driver, action, i, task_data['total_actions']):
            success_count += 1
        else:
            fail_count += 1
            print(f"\n⚠️  Acción {i} falló. ¿Continuar? (s/n)")
            if input().lower() != 's':
                break
    
    print("\n" + "="*70)
    print("🏁 REPRODUCCIÓN COMPLETADA")
    print(f"✅ Exitosas: {success_count}")
    print(f"❌ Fallidas: {fail_count}")
    print("="*70)
    
    input("\nPresiona ENTER para cerrar...")
    driver.quit()

if __name__ == "__main__":
    main()
