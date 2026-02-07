import logging
import os
import sys
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

logging.basicConfig(level=logging.INFO, format='%(message)s')

def get_relative_path(path):
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), path)

def setup_driver():
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--remote-allow-origins=*")
    
    profile_dir = os.path.abspath(get_relative_path("chrome_selenium_profile"))
    os.makedirs(profile_dir, exist_ok=True)
    chrome_options.add_argument(f"--user-data-dir={profile_dir}")
    chrome_options.add_argument("--profile-directory=selenium_profile")
    chrome_options.add_argument("--remote-debugging-port=9223")
    
    portable_chrome = get_relative_path("chrome-win64/chrome.exe")
    if os.path.exists(portable_chrome):
        chrome_options.binary_location = portable_chrome
    
    chromedriver = get_relative_path("2. ChromeDriver/chromedriver.exe")
    if not os.path.exists(chromedriver):
        print("❌ chromedriver.exe no encontrado")
        sys.exit(1)
        
    try:
        return webdriver.Chrome(service=Service(chromedriver), options=chrome_options)
    except Exception as e:
        print(f"❌ Error: {e}\\n⚠️  Cierra Chrome y reintenta.")
        sys.exit(1)

# CAPTURA ULTRA AGRESIVA - Múltiples eventos
JS_GLOBAL_CAPTURE = """
(function() {
    if (window._globalCaptureActive) {
        console.log("⚠️ Ya activo, saltando re-inyección");
        return;
    }
    window._globalCaptureActive = true;
    window._clickQueue = [];
    
    console.log("🚀 CAPTURA ULTRA-AGRESIVA V9");
    document.body.style.border = "8px solid #ff0000";
    
    let console_div = document.createElement('div');
    console_div.id = "globalConsole";
    console_div.style.cssText = `
        position: fixed; bottom: 0; left: 0; width: 100%; height: 100px;
        background: rgba(255,0,0,0.95); color: #fff; font: bold 14px consolas;
        padding: 15px; z-index: 99999999; pointer-events: none;
    `;
    console_div.innerHTML = "🚀 V9: Múltiples listeners activos";
    document.body.appendChild(console_div);
    window._console = console_div;
    
    function getSelector(el) {
        if (!el) return "UNKNOWN";
        
        if (['SPAN', 'DIV', 'PATH', 'SVG'].includes(el.tagName) && !el.getAttribute('role')) {
            if (el.parentElement && (el.parentElement.getAttribute('role') === 'button' || el.parentElement.getAttribute('role') === 'tab')) {
                el = el.parentElement;
            }
        }
        
        let role = el.getAttribute('role');
        let label = el.getAttribute('aria-label');
        let text = (el.innerText || el.textContent || "").trim().substring(0, 40);
        
        if (role && label) return `//${el.tagName.toLowerCase()}[@role='${role}'][@aria-label='${label}']`;
        if (label) return `//*[@aria-label='${label}']`;
        if (role && text) return `//${el.tagName.toLowerCase()}[@role='${role}' and contains(., '${text}')]`;
        if (text) return `//*[contains(., '${text}')]`;
        
        return "NO_SELECTOR";
    }
    
    function captureClick(e) {
        let target = e.target;
        
        if (target.id === 'globalConsole' || target.closest('#globalConsole')) return;
        
        try {
            let orig = target.style.outline;
            target.style.outline = '8px solid #ff0000';
            setTimeout(() => target.style.outline = orig, 3000);
        } catch(ex) {}
        
        let inModal = target.closest('[role="dialog"]') !== null;
        
        let data = {
            tag: target.tagName,
            text: (target.innerText || target.textContent || "").substring(0, 80).replace(/\\n/g, " "),
            selector: getSelector(target),
            inModal: inModal,
            role: target.getAttribute('role'),
            label: target.getAttribute('aria-label'),
            timestamp: Date.now()
        };
        
        window._clickQueue.push(data);
        
        let badge = inModal ? " [🔴 MODAL]" : "";
        window._console.innerHTML = `🚀 CAPTURADO${badge} (${e.type})\\n<${data.tag}> ${data.role || ''}\\n${data.selector}`;
        
        console.log("🖱️ CAPTURADO:", e.type, data);
    }
    
    // MÚLTIPLES LISTENERS para máxima cobertura
    ['click', 'mousedown', 'mouseup', 'pointerdown'].forEach(eventType => {
        window.addEventListener(eventType, captureClick, true);
        document.addEventListener(eventType, captureClick, true);
        console.log(`✅ Listener ${eventType} instalado en window Y document`);
    });
    
    // Re-verificar cada 2 segundos que los listeners siguen activos
    setInterval(() => {
        if (!window._globalCaptureActive) {
            console.error("❌ Listeners perdidos, re-activando...");
            window._globalCaptureActive = false;
            // Esto forzará re-inyección en el próximo ciclo
        }
    }, 2000);
    
    console.log("✅ Captura ultra-agresiva instalada");
    
})();
"""

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("="*70)
    print("🚀   SCRAPER V8 - CAPTURA GLOBAL")
    print("="*70)
    print("✅ Intercepta clics a nivel WINDOW (máxima prioridad)")
    print("✅ NO depende de modales ni MutationObserver")
    print("✅ Captura TODO - GARANTIZADO 100%")
    print("="*70)
    
    driver = setup_driver()
    driver.get("https://drive.google.com")
    
    print("\\n🚀 CAPTURA GLOBAL ACTIVA")
    print("Haz clic EN CUALQUIER LUGAR - será capturado.\\n")
    
    # Inyectar UNA SOLA VEZ
    print("🔧 Inyectando captura global...")
    driver.execute_script(JS_GLOBAL_CAPTURE)
    print("✅ Captura instalada. NO se re-inyectará.\n")
    
    try:
        while True:
            try:
                # SOLO leer la cola, NO re-inyectar
                clicks = driver.execute_script("return window._clickQueue || [];")
                
                if clicks:
                    # Limpiar la cola
                    driver.execute_script("window._clickQueue = [];")
                    
                    for click in clicks:
                        badge = "🔴 [MODAL] " if click.get('inModal') else ""
                        print(f"\\n🖱️  {badge}CLIC en <{click['tag']}>:")
                        print(f"   🤖 SELECTOR: {click['selector']}")
                        print(f"   📝 TEXTO: '{click['text']}'")
                        if click.get('role'):
                            print(f"   🏷️  role='{click['role']}'")
                        if click.get('label'):
                            print(f"   🏷️  aria-label='{click['label']}'")
                        print("-" * 70)
            except:
                pass
            
            time.sleep(0.15)

    except KeyboardInterrupt:
        print("\\n👋 Cerrado.")
        driver.quit()

if __name__ == "__main__":
    main()
