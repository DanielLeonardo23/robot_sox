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

# VERSIÓN FINAL con deduplicación
JS_FINAL = """
(function() {
    if (window._scraperV10Active) {
        console.log("⚠️ V10 ya activo");
        return;
    }
    window._scraperV10Active = true;
    window._clickQueue = [];
    window._lastClicks = new Map(); // Para deduplicar
    
    console.log("✅ SCRAPER V10 FINAL - Con deduplicación");
    document.body.style.border = "10px solid #00ff00";
    
    let console_div = document.createElement('div');
    console_div.id = "scraperConsole";
    console_div.style.cssText = `
        position: fixed; bottom: 0; left: 0; width: 100%; height: 90px;
        background: rgba(0,255,0,0.95); color: #000; font: bold 13px consolas;
        padding: 12px; z-index: 99999999; pointer-events: none;
    `;
    console_div.innerHTML = "✅ V10 FINAL: Captura única por elemento";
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
        
        if (target.id === 'scraperConsole' || target.closest('#scraperConsole')) return;
        
        // DEDUPLICACIÓN: Generar ID único para el elemento
        let elementId = target.tagName + '_' + (target.getAttribute('aria-label') || target.textContent?.substring(0,20) || Math.random());
        let now = Date.now();
        
        // Si ya capturamos este elemento en el último segundo, ignorar
        if (window._lastClicks.has(elementId)) {
            let lastTime = window._lastClicks.get(elementId);
            if (now - lastTime < 1000) {
                return; // Duplicado, ignorar
            }
        }
        
        window._lastClicks.set(elementId, now);
        
        // Limpiar entradas antiguas (más de 2 segundos)
        for (let [key, time] of window._lastClicks.entries()) {
            if (now - time > 2000) {
                window._lastClicks.delete(key);
            }
        }
        
        try {
            let orig = target.style.outline;
            target.style.outline = '6px solid #00ff00';
            setTimeout(() => target.style.outline = orig, 2000);
        } catch(ex) {}
        
        let inModal = target.closest('[role="dialog"]') !== null;
        
        let data = {
            tag: target.tagName,
            text: (target.innerText || target.textContent || "").substring(0, 80).replace(/\\n/g, " "),
            selector: getSelector(target),
            inModal: inModal,
            role: target.getAttribute('role'),
            label: target.getAttribute('aria-label')
        };
        
        window._clickQueue.push(data);
        
        let badge = inModal ? " [🔴 MODAL]" : "";
        window._console.innerHTML = `✅ CAPTURADO${badge}\\n<${data.tag}> ${data.role || ''}\\n${data.selector}`;
        
        console.log("🖱️ V10:", data);
    }
    
    // Solo mousedown para evitar duplicados
    window.addEventListener('mousedown', captureClick, true);
    document.addEventListener('mousedown', captureClick, true);
    
    console.log("✅ V10 instalado (mousedown only)");
    
})();
"""

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("="*70)
    print("✅   SCRAPER V10 FINAL - SIN DUPLICADOS")
    print("="*70)
    print("✅ Captura única por elemento (deduplicación inteligente)")
    print("✅ Solo mousedown (evita múltiples eventos)")
    print("✅ Borde VERDE para indicar V10")
    print("="*70)
    
    driver = setup_driver()
    driver.get("https://drive.google.com")
    
    print("\n✅ V10 ACTIVO - Borde verde en Chrome")
    print("Haz clic en cualquier lugar.\n")
    
    try:
        iteration = 0
        while True:
            try:
                # RE-INYECTAR cada 2 segundos para asegurar que sigue activo
                if iteration % 13 == 0:  # Cada ~2 segundos (13 * 0.15s)
                    driver.execute_script(JS_FINAL)
                
                iteration += 1
                
                clicks = driver.execute_script("return window._clickQueue || [];")
                
                if clicks:
                    driver.execute_script("window._clickQueue = [];")
                    
                    for click in clicks:
                        badge = "🔴 [MODAL] " if click.get('inModal') else ""
                        print(f"\n🖱️  {badge}<{click['tag']}>:")
                        print(f"   🤖 {click['selector']}")
                        print(f"   📝 '{click['text']}'")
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
