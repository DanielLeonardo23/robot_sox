import logging
import os
import sys
import time
import json
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities

# Configuración de logging
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger("ScraperRecorder")

def get_relative_path(path):
    """Obtiene ruta relativa al script"""
    base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, path)

def setup_driver():
    """Configura el driver con perfil persistente"""
    chrome_options = Options()
    
    # Opciones para estabilidad
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-setuid-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--remote-allow-origins=*")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--no-first-run")
    chrome_options.add_argument("--no-default-browser-check")
    
    # Perfil persistente
    profile_dir = get_relative_path("chrome_selenium_profile")
    profile_dir = os.path.abspath(profile_dir)
    os.makedirs(profile_dir, exist_ok=True)
    chrome_options.add_argument(f"--user-data-dir={profile_dir}")
    chrome_options.add_argument("--profile-directory=selenium_profile")
    
    # Puerto de depuración
    chrome_options.add_argument("--remote-debugging-port=9223")
    
    # Habilitar logs
    d = DesiredCapabilities.CHROME
    d['goog:loggingPrefs'] = { 'browser':'ALL' }
    chrome_options.set_capability('goog:loggingPrefs', { 'browser':'ALL' })

    # Buscar Chrome Portable
    portable_chrome_path = get_relative_path("chrome-win64/chrome.exe")
    if os.path.exists(portable_chrome_path):
        chrome_options.binary_location = portable_chrome_path
    
    chromedriver_path = get_relative_path("2. ChromeDriver/chromedriver.exe")
    if not os.path.exists(chromedriver_path):
        print("❌ chromedriver.exe no encontrado en carpeta '2. ChromeDriver'")
        sys.exit(1)
        
    service = Service(chromedriver_path)
    try:
        driver = webdriver.Chrome(service=service, options=chrome_options)
        return driver
    except Exception as e:
        print("\n❌ NO SE PUDO ABRIR CHROME")
        print(f"Error: {e}")
        print("\n⚠️  SOLUCIÓN: Cierra TODAS las ventanas de Chrome y vuelve a intentar.")
        sys.exit(1)

# Script JS mejorado para grabar acciones
JS_RECORDER = """
(function() {
    if (window.hasRecorder) return;
    window.hasRecorder = true;
    window._recordedActions = []; 
    window._isRecording = true;
    
    console.log("🔴 GRABADOR DE TAREAS ACTIVO");

    // Feedback visual
    document.body.style.border = "5px solid #ff0000";
    
    let vConsole = document.createElement('div');
    vConsole.id = "recorderConsole";
    vConsole.style.position = "fixed";
    vConsole.style.bottom = "0";
    vConsole.style.left = "0";
    vConsole.style.width = "100%";
    vConsole.style.height = "120px"; 
    vConsole.style.overflowY = "auto";
    vConsole.style.backgroundColor = "rgba(255,0,0,0.9)";
    vConsole.style.color = "#ffffff"; 
    vConsole.style.fontFamily = "consolas, monospace";
    vConsole.style.fontSize = "14px";
    vConsole.style.padding = "10px";
    vConsole.style.zIndex = "9999999";
    vConsole.style.pointerEvents = "none"; 
    vConsole.style.whiteSpace = "pre-wrap";
    vConsole.innerHTML = "🔴 GRABANDO... Haz tus acciones normalmente.\\n📝 Acciones grabadas: 0";
    document.body.appendChild(vConsole);
    
    function getSmartSelector(el) {
        if (!el) return "UNKNOWN";
        
        // Subir a elemento interactivo si es necesario
        if (['SPAN', 'DIV', 'PATH', 'SVG', 'I'].includes(el.tagName) && !el.getAttribute('role') && !el.getAttribute('aria-label')) {
             if (el.parentElement && (el.parentElement.tagName === 'BUTTON' || el.parentElement.getAttribute('role') === 'button' || el.parentElement.getAttribute('role') === 'tab')) {
                 el = el.parentElement;
             }
        }

        // Prioridad 1: ID Semántico
        if (el.id && !el.id.match(/:/) && !el.id.match(/\\d{5}/)) return {type: 'id', value: el.id};
        
        // Prioridad 2: Role + Label
        let role = el.getAttribute('role');
        let ariaLabel = el.getAttribute('aria-label');
        let title = el.getAttribute('title');
        
        if (role && ariaLabel) return {type: 'role_label', role: role, label: ariaLabel};
        if (ariaLabel) return {type: 'aria_label', value: ariaLabel};
        if (title) return {type: 'title', value: title};
        
        // Prioridad 3: Role + Texto
        let text = el.innerText ? el.innerText.trim().substring(0, 50) : "";
        if (role && text) return {type: 'role_text', role: role, text: text};
        if (text) return {type: 'text', value: text};
        
        // Fallback: XPath
        return {type: 'xpath', value: getXPath(el)};
    }
    
    function getXPath(element) {
        if (!element || element.nodeType !== 1) return "";
        if (element.id && element.id.length > 2 && !element.id.match(/\\d/)) return `//*[@id="${element.id}"]`;
        if (element === document.body) return element.tagName;
        
        var ix = 0;
        var siblings = element.parentNode ? element.parentNode.childNodes : [];
        for (var i = 0; i < siblings.length; i++) {
            var sibling = siblings[i];
            if (sibling === element) return getXPath(element.parentNode) + '/' + element.tagName + '[' + (ix + 1) + ']';
            if (sibling.nodeType === 1 && sibling.tagName === element.tagName) ix++;
        }
        return "/" + element.tagName;
    }

    function recordAction(target, actionType) {
        if (!target || !window._isRecording) return;
        if (target.id === "recorderConsole" || (target.parentElement && target.parentElement.id === "recorderConsole")) return;

        // Visual feedback
        try {
            let originalOutline = target.style.outline;
            target.style.outline = `4px solid #ff0000`;
            setTimeout(() => target.style.outline = originalOutline, 800);
        } catch(e) {}

        let action = {
            timestamp: Date.now(),
            type: actionType,
            url: window.location.href,
            tag: target.tagName,
            text: (target.innerText || target.textContent || "").substring(0, 100).replace(/\\n/g, " "),
            selector: getSmartSelector(target),
            attributes: {}
        };
        
        if (target.attributes) {
            for (let i = 0; i < target.attributes.length; i++) {
                let attr = target.attributes[i];
                if (['role', 'aria-label', 'title', 'type', 'id', 'class'].includes(attr.name)) {
                    action.attributes[attr.name] = attr.value;
                }
            }
        }
        
        window._recordedActions.push(action);
        
        vConsole.innerHTML = `🔴 GRABANDO...\\n📝 Acciones grabadas: ${window._recordedActions.length}\\n🖱️ Última: ${actionType.toUpperCase()} en <${action.tag}>`;
        vConsole.scrollTop = vConsole.scrollHeight;
    }

    // Listener para clics
    document.addEventListener('click', function(e) {
        let path = e.composedPath();
        let target = path[0];
        
        if (target === document || target === document.documentElement || target === document.body) return;
        
        recordAction(target, "click");
    }, true);
    
    // Listener para navegación
    let lastUrl = window.location.href;
    setInterval(() => {
        if (window.location.href !== lastUrl) {
            window._recordedActions.push({
                timestamp: Date.now(),
                type: "navigate",
                url: window.location.href,
                from: lastUrl
            });
            lastUrl = window.location.href;
            vConsole.innerHTML = `🔴 GRABANDO...\\n📝 Acciones grabadas: ${window._recordedActions.length}\\n🌐 Navegó a: ${window.location.href}`;
        }
    }, 500);
    
})();
"""

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("="*70)
    print("🔴   GRABADOR DE TAREAS - SCRAPER RECORDER")
    print("="*70)
    print("Este script te permite:")
    print("1. Abrir Chrome con tu perfil")
    print("2. Hacer las acciones que quieras (abrir carpetas, hacer clic, etc.)")
    print("3. Todas tus acciones se GRABAN automáticamente")
    print("4. Al terminar, se guarda un archivo JSON con la secuencia")
    print("5. Luego puedes reproducir esas acciones automáticamente")
    print("="*70)
    print("\n📝 Ingresa un nombre para esta grabación:")
    task_name = input("Nombre de la tarea: ").strip()
    if not task_name:
        task_name = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    print(f"\n✅ Grabando tarea: {task_name}")
    print("🌐 Abriendo Chrome...")
    
    driver = setup_driver()
    driver.get("https://drive.google.com")
    
    print("\n🔴 GRABACIÓN INICIADA")
    print("="*70)
    print("Haz tus acciones normalmente en Chrome.")
    print("Presiona CTRL+C cuando termines para guardar la grabación.")
    print("="*70)
    
    recorded_actions = []
    
    try:
        while True:
            try:
                # Inyectar script grabador
                driver.execute_script(JS_RECORDER)
                
                # Leer acciones grabadas
                actions = driver.execute_script("let a = window._recordedActions; window._recordedActions = []; return a;")
                
                if actions:
                    for action in actions:
                        recorded_actions.append(action)
                        icon = "🖱️" if action['type'] == 'click' else "🌐"
                        if action['type'] == 'click':
                            print(f"{icon} CLIC en <{action['tag']}>: {action['text'][:50]}")
                        else:
                            print(f"{icon} NAVEGÓ a: {action['url']}")
                
            except Exception as e:
                pass
            
            time.sleep(0.3)

    except KeyboardInterrupt:
        print("\n\n⏹️  GRABACIÓN DETENIDA")
        print(f"📊 Total de acciones grabadas: {len(recorded_actions)}")
        
        # Guardar en JSON
        output_file = get_relative_path(f"3. Configuracion/recorded_tasks/{task_name}.json")
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        recording_data = {
            "task_name": task_name,
            "recorded_at": datetime.now().isoformat(),
            "total_actions": len(recorded_actions),
            "actions": recorded_actions
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(recording_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ Grabación guardada en: {output_file}")
        print("\n📋 Resumen de acciones:")
        click_count = sum(1 for a in recorded_actions if a['type'] == 'click')
        nav_count = sum(1 for a in recorded_actions if a['type'] == 'navigate')
        print(f"   🖱️  Clics: {click_count}")
        print(f"   🌐 Navegaciones: {nav_count}")
        
        driver.quit()

if __name__ == "__main__":
    main()
