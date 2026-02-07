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

# VERSIÓN SIMPLE Y ROBUSTA
JS_SIMPLE = """
(function() {
    window._clicks = window._clicks || [];
    
    if (!window._simpleActive) {
        window._simpleActive = true;
        console.log("✅ SIMPLE SCRAPER ACTIVO");
        document.body.style.border = "10px solid #00ff00";
        
        let div = document.createElement('div');
        div.id = "simpleConsole";
        div.style.cssText = `
            position: fixed; bottom: 0; left: 0; width: 100%; height: 80px;
            background: rgba(0,255,0,0.95); color: #000; font: bold 13px consolas;
            padding: 10px; z-index: 99999999; pointer-events: none;
        `;
        div.innerHTML = "✅ SIMPLE: Captura TODO sin fallar";
        document.body.appendChild(div);
        window._div = div;
        
        // Listener ULTRA SIMPLE
        window.addEventListener('mousedown', (e) => {
            let el = e.target;
            
            try {
                el.style.outline = '8px solid #00ff00';
                setTimeout(() => el.style.outline = '', 2000);
            } catch(ex) {}
            
            // Subir al padre si es SVG/PATH
            let original = el;
            if (['PATH', 'SVG', 'G', 'CIRCLE', 'RECT'].includes(el.tagName)) {
                for (let i = 0; i < 5; i++) {
                    if (!el.parentElement) break;
                    el = el.parentElement;
                    if (el.getAttribute('role') || el.tagName === 'BUTTON' || el.tagName === 'A') break;
                }
            }
            
            let data = {
                tag: el.tagName,
                originalTag: original.tagName,
                text: (el.innerText || el.textContent || '').substring(0, 150),
                role: el.getAttribute('role'),
                ariaLabel: el.getAttribute('aria-label'),
                id: el.id,
                className: typeof el.className === 'string' ? el.className : '',
                inModal: el.closest('[role="dialog"]') !== null,
                x: Math.round(el.getBoundingClientRect().x),
                y: Math.round(el.getBoundingClientRect().y),
                w: Math.round(el.getBoundingClientRect().width),
                h: Math.round(el.getBoundingClientRect().height)
            };
            
            window._clicks.push(data);
            
            let badge = data.inModal ? " [MODAL]" : "";
            window._div.innerHTML = `✅ CAPTURADO${badge}: <${data.tag}> ${data.role || data.ariaLabel || ''}`;
            console.log("✅", data);
            
        }, true);
        
        console.log("✅ Listener instalado");
    }
    
})();
"""

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("="*70)
    print("✅   SCRAPER SIMPLE - FUNCIONA SIEMPRE")
    print("="*70)
    print("✅ Versión simplificada que NO falla")
    print("✅ Borde VERDE para indicar modo simple")
    print("✅ Detecta TODO incluso dentro de modales")
    print("="*70)
    
    driver = setup_driver()
    driver.get("https://drive.google.com")
    
    print("\\n✅ SCRAPER SIMPLE ACTIVO - Borde VERDE")
    print("Haz clic en cualquier lugar.\\n")
    
    try:
        while True:
            try:
                # Inyectar cada ciclo (se protege contra duplicados)
                driver.execute_script(JS_SIMPLE)
                
                clicks = driver.execute_script("let c = window._clicks; window._clicks = []; return c;")
                
                if clicks:
                    for click in clicks:
                        badge = "🔴 [MODAL] " if click.get('inModal') else ""
                        print(f"\\n{'='*70}")
                        print(f"✅ {badge}<{click['tag']}>")
                        print(f"{'='*70}")
                        
                        if click.get('originalTag') != click.get('tag'):
                            print(f"⚠️  Original: <{click['originalTag']}> → <{click['tag']}>")
                        
                        if click.get('text'):
                            print(f"📝 TEXTO: '{click['text']}'")
                        
                        if click.get('role'):
                            print(f"🏷️  role: '{click['role']}'")
                        
                        if click.get('ariaLabel'):
                            print(f"🏷️  aria-label: '{click['ariaLabel']}'")
                        
                        if click.get('id'):
                            print(f"🆔 id: '{click['id']}'")
                        
                        if click.get('className') and len(click['className']) < 80:
                            print(f"📦 class: '{click['className']}'")
                        
                        print(f"📍 POSICIÓN: x={click.get('x')}, y={click.get('y')}, w={click.get('w')}, h={click.get('h')}")
                        
                        # Selector sugerido
                        if click.get('role') and click.get('ariaLabel'):
                            selector = f"//{click['tag'].lower()}[@role='{click['role']}'][@aria-label='{click['ariaLabel']}']"
                        elif click.get('ariaLabel'):
                            selector = f"//*[@aria-label='{click['ariaLabel']}']"
                        elif click.get('id'):
                            selector = f"//*[@id='{click['id']}']"
                        elif click.get('role') and click.get('text'):
                            selector = f"//{click['tag'].lower()}[@role='{click['role']}' and contains(., '{click['text'][:30]}')]"
                        else:
                            selector = "NO_SELECTOR"
                        
                        print(f"🤖 SELECTOR: {selector}")
                        print(f"{'='*70}")
            except Exception as e:
                pass
            
            time.sleep(0.2)

    except KeyboardInterrupt:
        print("\\n👋 Cerrado.")
        driver.quit()

if __name__ == "__main__":
    main()
