import logging
import os
import sys
import time
import json
import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities

# Configuración básica de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger("Recorder")

OUTPUT_FILE = "recorded_interactions.jsonl"

def get_relative_path(path):
    """Obtiene ruta relativa al script"""
    base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, path)

def setup_driver():
    """Configura el driver con perfil persistente"""
    chrome_options = Options()
    
    # Mismas opciones que el robot real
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
    
    # Puerto de depuración (Usar uno diferente al principal 9222 para evitar conflictos)
    chrome_options.add_argument("--remote-debugging-port=9223")
    
    # Logging
    d = DesiredCapabilities.CHROME
    d['goog:loggingPrefs'] = { 'browser':'ALL' }
    chrome_options.set_capability('goog:loggingPrefs', { 'browser':'ALL' })

    # Chrome Portable
    portable_chrome_path = get_relative_path("chrome-win64/chrome.exe")
    if os.path.exists(portable_chrome_path):
        chrome_options.binary_location = portable_chrome_path
    
    chromedriver_path = get_relative_path("2. ChromeDriver/chromedriver.exe")
    if not os.path.exists(chromedriver_path):
        logger.error("❌ chromedriver.exe no encontrado")
        sys.exit(1)
        
    service = Service(chromedriver_path)
    try:
        driver = webdriver.Chrome(service=service, options=chrome_options)
        return driver
    except Exception as e:
        print("\n" + "!"*60)
        print("❌ ERROR CRÍTICO AL INICIAR CHROME")
        print("!"*60)
        print(f"Detalle: {e}")
        print("-" * 60)
        print("🔍 DIAGNÓSTICO:")
        print("1. Es muy probable que 'chromedrive.exe' o 'chrome.exe' sigan abiertos en segundo plano.")
        print("2. El perfil de usuario está bloqueado por el proceso anterior.")
        print("-" * 60)
        print("�️  SOLUCIÓN:")
        print("1. Abre el Administrador de Tareas.")
        print("2. Busca y cierra TODOS los procesos 'Google Chrome' y 'chromedriver'.")
        print("3. Intenta ejecutar este script de nuevo.")
        print("!"*60 + "\n")
        sys.exit(1)

JS_RECORDER_CODE = """
(function() {
    if (window.hasRecorder) return;
    window.hasRecorder = true;
    
    console.log("🔴 RECORDER V3 MEJORADO: Escuchando Clics yMouseDown...");
    
    // Feedback visual para el usuario
    document.body.style.border = "5px solid red";
    document.body.style.boxSizing = "border-box";
    let badge = document.createElement("div");
    badge.innerHTML = "🔴 RECORDER ACTIVO";
    badge.style.position = "fixed";
    badge.style.top = "10px";
    badge.style.right = "10px";
    badge.style.backgroundColor = "red";
    badge.style.color = "white";
    badge.style.padding = "5px 10px";
    badge.style.zIndex = "999999";
    badge.style.fontSize = "16px";
    badge.style.fontWeight = "bold";
    badge.style.pointerEvents = "none";
    document.body.appendChild(badge);

    function getXPath(element) {
        if (element.id !== '') return `//*[@id="${element.id}"]`;
        if (element === document.body) return element.tagName;

        var ix = 0;
        var siblings = element.parentNode.childNodes;
        for (var i = 0; i < siblings.length; i++) {
            var sibling = siblings[i];
            if (sibling === element) return getXPath(element.parentNode) + '/' + element.tagName + '[' + (ix + 1) + ']';
            if (sibling.nodeType === 1 && sibling.tagName === element.tagName) ix++;
        }
    }
    
    function logInter(e, eventType) {
        let target = e.target;
        // Ignorar clics genéricos en body/html a menos que sean intencionales
        if (target === document.body || target === document.documentElement) return;
        
        console.log(JSON.stringify({
            event: eventType,
            timestamp: new Date().toISOString(),
            tag: target.tagName,
            text: (target.innerText || target.textContent || "").substring(0, 100).replace(/\\n/g, " "),
            id: target.id,
            className: target.className,
            attributes: Array.from(target.attributes).reduce((acc, attr) => { acc[attr.name] = attr.value; return acc; }, {}),
            xpath: getXPath(target),
            html: target.outerHTML.substring(0, 500), // Trim HTML
            parentHtml: target.parentElement ? target.parentElement.outerHTML.substring(0, 500) : null
        }));
    }

    // Usamos mousedown también porque a veces 'click' es interceptado por React/Angular
    document.addEventListener('mousedown', function(e) { logInter(e, 'mousedown'); }, true);
})();
"""

def main():
    print("="*70)
    print("🕵️  GRABADORA DE INTERACCIONES V3 - MODO DETALLADO")
    print("="*70)
    print("� INSTRUCCIONES:")
    print("1. El navegador se abrirá. Navega a donde necesites.")
    print("2. HAZ CLIC en los botones/pestañas.")
    print("3. Mira aquí abajo 👇 para ver qué elemento detectó el robot.")
    print("="*70)
    
    # Limpiar archivo anterior
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write("") 
    
    driver = setup_driver()
    driver.get("https://drive.google.com")
    
    click_counter = 0
    
    try:
        while True:
            try:
                if not driver.execute_script("return window.hasRecorder"):
                    driver.execute_script(JS_RECORDER_CODE)
            except: pass
                
            logs = driver.get_log('browser')
            for entry in logs:
                message = entry['message']
                try:
                    json_idx = message.find('{')
                    if json_idx == -1: continue
                    
                    json_str = message[json_idx:message.rfind('}')+1]
                    if not json_str: continue
                    
                    data = json.loads(json_str)
                    
                    # Filtramos solo eventos mousedown para evitar duplicados visuales (click vs mousedown)
                    # Pero guardamos ambos si quieres. Para visualización, mousedown es más rápido.
                    if data.get('event') == 'mousedown':
                        click_counter += 1
                        data['order_id'] = click_counter
                        
                        # Guardar a archivo
                        with open(OUTPUT_FILE, 'a', encoding='utf-8') as f:
                            f.write(json.dumps(data, ensure_ascii=False) + "\n")
                        
                        print(f"\n[{click_counter}] 🖱️  DETECTADO: <{data['tag']}>")
                        print(f"    📝 Texto: '{data['text']}'")
                        print(f"    🆔 ID: {data['id']} | Class: {data['className']}")
                        print(f"    📍 XPath: {data['xpath']}")
                        print("-" * 50)
                        
                except Exception:
                    pass 
            
            time.sleep(0.1) # Más rápido
            
    except KeyboardInterrupt:
        print(f"\n🛑 Grabación finalizada. Total: {click_counter}")
        driver.quit()

if __name__ == "__main__":
    main()
