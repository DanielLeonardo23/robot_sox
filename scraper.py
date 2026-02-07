import logging
import os
import sys
import time
import json
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger("Scraper")

def get_relative_path(path):
    base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, path)

def setup_driver():
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-setuid-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--remote-allow-origins=*")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--no-first-run")
    chrome_options.add_argument("--no-default-browser-check")
    
    profile_dir = get_relative_path("chrome_selenium_profile")
    profile_dir = os.path.abspath(profile_dir)
    os.makedirs(profile_dir, exist_ok=True)
    chrome_options.add_argument(f"--user-data-dir={profile_dir}")
    chrome_options.add_argument("--profile-directory=selenium_profile")
    chrome_options.add_argument("--remote-debugging-port=9223")
    
    d = DesiredCapabilities.CHROME
    d['goog:loggingPrefs'] = { 'browser':'ALL' }
    chrome_options.set_capability('goog:loggingPrefs', { 'browser':'ALL' })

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
        print("\n⚠️  Cierra Chrome y vuelve a intentar.")
        sys.exit(1)

# Script ULTRA ROBUSTO con re-escaneo continuo
JS_INSPECTOR = """
(function() {
    window._eventQueue = window._eventQueue || []; 
    window._attachedElements = window._attachedElements || new Set();
    
    if (!window._scraperInitialized) {
        window._scraperInitialized = true;
        console.log("� SCRAPER ULTRA-ROBUSTO V7 ACTIVO");
        document.body.style.border = "5px solid #ff6600";
        
        let vConsole = document.createElement('div');
        vConsole.id = "vConsole";
        vConsole.style.cssText = `
            position: fixed; bottom: 0; left: 0; width: 100%; height: 120px;
            overflow-y: auto; background: rgba(255,102,0,0.95); color: #fff;
            font: 12px consolas; padding: 10px; z-index: 9999999;
            pointer-events: none; white-space: pre-wrap;
        `;
        vConsole.innerHTML = "� ULTRA-ROBUSTO V7: Re-escaneo continuo de modales";
        document.body.appendChild(vConsole);
        window._vConsole = vConsole;
    }
    
    function getSmartSelector(el) {
        if (!el) return "UNKNOWN";
        
        if (['SPAN', 'DIV', 'PATH', 'SVG', 'I'].includes(el.tagName) && !el.getAttribute('role') && !el.getAttribute('aria-label')) {
             if (el.parentElement && (el.parentElement.tagName === 'BUTTON' || el.parentElement.getAttribute('role') === 'button' || el.parentElement.getAttribute('role') === 'tab')) {
                 el = el.parentElement;
             }
        }

        if (el.id && !el.id.match(/:/) && !el.id.match(/\\d{5}/)) return `//*[@id='${el.id}']`;
        
        let role = el.getAttribute('role');
        let ariaLabel = el.getAttribute('aria-label');
        let title = el.getAttribute('title');
        
        if (role && ariaLabel) return `//${el.tagName.toLowerCase()}[@role='${role}'][@aria-label='${ariaLabel}']`;
        if (ariaLabel) return `//${el.tagName.toLowerCase()}[@aria-label='${ariaLabel}']`;
        if (title) return `//${el.tagName.toLowerCase()}[@title='${title}']`;
        
        let text = el.innerText ? el.innerText.trim().substring(0, 30) : "";
        if (role && text) return `//${el.tagName.toLowerCase()}[@role='${role}' and contains(., '${text}')]`;
        if (text) return `//${el.tagName.toLowerCase()}[contains(., '${text}')]`;
        
        return "XPATH_FALLBACK";
    }

    function inspect(target, eventType) {
        if (!target || target.id === "vConsole") return;

        try {
            let originalOutline = target.style.outline;
            target.style.outline = `5px solid #ff6600`;
            setTimeout(() => target.style.outline = originalOutline, 2000);
        } catch(e) {}

        let isInModal = target.closest('[role="dialog"]') !== null;

        let info = {
            type: eventType,
            tag: target.tagName,
            text: (target.innerText || target.textContent || "").substring(0, 100).replace(/\\n/g, " "),
            smartSelector: getSmartSelector(target),
            inModal: isInModal,
            attributes: {}
        };
        
        if (target.attributes) {
            for (let i = 0; i < target.attributes.length; i++) {
                let attr = target.attributes[i];
                if (['role', 'aria-label', 'title', 'id'].includes(attr.name)) {
                    info.attributes[attr.name] = attr.value;
                }
            }
        }
        
        let modalBadge = isInModal ? " [🔴 MODAL]" : "";
        window._vConsole.innerHTML = `[${eventType.toUpperCase()}]${modalBadge} <${info.tag}>\\n🤖 ${info.smartSelector}\\n� ${info.text.substring(0, 50)}`;
        
        window._eventQueue.push(info);
    }

    function attachToElement(el) {
        let elId = el._scraperId || (el._scraperId = 'el_' + Math.random());
        if (window._attachedElements.has(elId)) return false;
        
        el.addEventListener('mousedown', function(e) {
            let path = e.composedPath();
            let target = path[0];
            if (target !== document && target !== document.documentElement && target !== document.body) {
                inspect(target, "click");
            }
        }, true);
        
        window._attachedElements.add(elId);
        return true;
    }

    // ESCANEO AGRESIVO: Buscar TODOS los elementos interactivos
    function scanAndAttach() {
        let count = 0;
        
        // 1. Documento principal
        if (attachToElement(document)) count++;
        
        // 2. Todos los dialogs
        document.querySelectorAll('[role="dialog"], dialog').forEach(dialog => {
            if (attachToElement(dialog)) {
                count++;
                console.log("🔴 MODAL ENCONTRADO Y ADJUNTADO");
            }
        });
        
        // 3. Todos los botones y tabs
        document.querySelectorAll('button, [role="button"], [role="tab"]').forEach(btn => {
            if (attachToElement(btn)) count++;
        });
        
        // 4. Todos los divs clickeables
        document.querySelectorAll('div[role], span[role]').forEach(div => {
            if (attachToElement(div)) count++;
        });
        
        if (count > 0) {
            window._vConsole.innerHTML = `� Escaneado: +${count} elementos\\n✅ Total monitoreado: ${window._attachedElements.size}`;
        }
    }

    // ESCANEAR INMEDIATAMENTE
    scanAndAttach();
    
    // RE-ESCANEAR CADA SEGUNDO (ULTRA AGRESIVO)
    if (!window._scanInterval) {
        window._scanInterval = setInterval(scanAndAttach, 1000);
        console.log("✅ Re-escaneo cada 1 segundo activo");
    }
    
    // MutationObserver como backup
    if (!window._observer) {
        window._observer = new MutationObserver(() => scanAndAttach());
        window._observer.observe(document.body, { childList: true, subtree: true });
    }
    
})();
"""

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("="*70)
    print("�   SCRAPER V7 - ULTRA ROBUSTO")
    print("="*70)
    print("✅ Re-escanea CADA SEGUNDO buscando modales")
    print("✅ Detecta modales EXISTENTES (no solo nuevos)")
    print("✅ Adjunta listeners a TODOS los elementos interactivos")
    print("✅ GARANTIZA detección de clics en modales")
    print("="*70)
    
    driver = setup_driver()
    driver.get("https://drive.google.com")
    
    print("\n� MONITOR ULTRA-ROBUSTO ACTIVO\n")
    print("Abre cualquier modal y haz clic. GARANTIZADO que detectará.")
    print("="*70)
    
    try:
        while True:
            try:
                # Re-inyectar CONSTANTEMENTE
                driver.execute_script(JS_INSPECTOR)
                
                events = driver.execute_script("let q = window._eventQueue; window._eventQueue = []; return q;")
                
                if events:
                    for data in events:
                        modal_badge = "🔴 [MODAL] " if data.get('inModal') else ""
                        print(f"\n🖱️  {modal_badge}{data['type'].upper()} <{data['tag']}>:")
                        print(f"   🤖 SELECTOR: {data['smartSelector']}")
                        print(f"   📝 TEXTO: '{data['text']}'")
                        
                        if data['attributes']:
                            props = [f"{k}='{v}'" for k, v in data['attributes'].items()]
                            if props:
                                print("   🏷️  " + ", ".join(props))
                        
                        print("-" * 70)
            except Exception as e:
                pass
            
            time.sleep(0.2)

    except KeyboardInterrupt:
        print("\n👋 Monitor cerrado.")
        driver.quit()

if __name__ == "__main__":
    main()
