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

# AUTO-MANTENIMIENTO con setInterval
JS_AUTOFIX = """
(function() {
    window._clickQueue = window._clickQueue || [];
    window._lastClicks = window._lastClicks || new Map();
    
    if (!window._scraperInstalled) {
        window._scraperInstalled = true;
        console.log("🔥 SCRAPER AUTO-FIX instalado");
        document.body.style.border = "10px solid #0000ff"; // AZUL
        
        let console_div = document.createElement('div');
        console_div.id = "autoConsole";
        console_div.style.cssText = `
            position: fixed; bottom: 0; left: 0; width: 100%; height: 80px;
            background: rgba(0,0,255,0.95); color: #fff; font: bold 12px consolas;
            padding: 10px; z-index: 99999999; pointer-events: none;
        `;
        console_div.innerHTML = "🔥 AUTO-FIX: Se auto-repara cada 1s";
        document.body.appendChild(console_div);
        window._console = console_div;
    }
    
    function getAllData(el) {
        if (!el) return {};
        
        // Subir al elemento interactivo
        let original = el;
        if (['SPAN', 'DIV', 'PATH', 'SVG', 'G', 'CIRCLE', 'RECT', 'POLYGON'].includes(el.tagName)) {
            let parent = el.parentElement;
            let depth = 0;
            while (parent && parent !== document.body && depth < 5) {
                if (parent.getAttribute('role') || parent.tagName === 'BUTTON' || parent.tagName === 'A') {
                    el = parent;
                    break;
                }
                parent = parent.parentElement;
                depth++;
            }
        }
        
        let data = {
            tag: el.tagName,
            id: el.id || null,
            className: typeof el.className === 'string' ? el.className : null,
            innerText: (el.innerText || '').substring(0, 150),
            textContent: (el.textContent || '').substring(0, 150),
            
            // ARIA completo
            role: el.getAttribute('role'),
            ariaLabel: el.getAttribute('aria-label'),
            ariaDescribedBy: el.getAttribute('aria-describedby'),
            ariaExpanded: el.getAttribute('aria-expanded'),
            ariaSelected: el.getAttribute('aria-selected'),
            ariaHidden: el.getAttribute('aria-hidden'),
            ariaDisabled: el.getAttribute('aria-disabled'),
            
            // Otros atributos importantes
            title: el.getAttribute('title'),
            name: el.getAttribute('name'),
            type: el.getAttribute('type'),
            href: el.getAttribute('href'),
            dataTooltip: el.getAttribute('data-tooltip'),
            tabindex: el.getAttribute('tabindex'),
            
            // Posición
            rect: {
                x: Math.round(el.getBoundingClientRect().x),
                y: Math.round(el.getBoundingClientRect().y),
                width: Math.round(el.getBoundingClientRect().width),
                height: Math.round(el.getBoundingClientRect().height)
            },
            
            // Contexto
            inModal: el.closest('[role="dialog"]') !== null,
            inButton: el.closest('button') !== null,
            inLink: el.closest('a') !== null,
            inTab: el.closest('[role="tab"]') !== null,
            inTablist: el.closest('[role="tablist"]') !== null,
            
            // Padres (hasta 3 niveles)
            parent1: {
                tag: el.parentElement?.tagName,
                role: el.parentElement?.getAttribute('role'),
                id: el.parentElement?.id,
                ariaLabel: el.parentElement?.getAttribute('aria-label')
            },
            parent2: {
                tag: el.parentElement?.parentElement?.tagName,
                role: el.parentElement?.parentElement?.getAttribute('role'),
                id: el.parentElement?.parentElement?.id
            },
            
            // Original
            originalTag: original.tagName,
            wasModified: original !== el,
            
            // Todos los atributos
            allAttributes: {}
        };
        
        if (el.attributes) {
            for (let attr of el.attributes) {
                if (attr.value.length < 200) {
                    data.allAttributes[attr.name] = attr.value;
                }
            }
        }
        
        return data;
    }
    
    function captureClick(e) {
        let target = e.target;
        
        if (target.id === 'autoConsole' || target.closest('#autoConsole')) return;
        
        let elementId = target.tagName + '_' + (target.getAttribute('aria-label') || target.textContent?.substring(0,15) || Math.random());
        let now = Date.now();
        
        if (window._lastClicks.has(elementId)) {
            let lastTime = window._lastClicks.get(elementId);
            if (now - lastTime < 800) return;
        }
        
        window._lastClicks.set(elementId, now);
        
        for (let [key, time] of window._lastClicks.entries()) {
            if (now - time > 2000) window._lastClicks.delete(key);
        }
        
        try {
            let orig = target.style.outline;
            target.style.outline = '8px solid #0000ff';
            setTimeout(() => target.style.outline = orig, 2000);
        } catch(ex) {}
        
        let data = getAllData(target);
        
        // Agregar selector simple para compatibilidad
        let role = data.role;
        let label = data.ariaLabel;
        let text = data.innerText || data.textContent || '';
        
        if (role && label) {
            data.selector = `//${data.tag.toLowerCase()}[@role='${role}'][@aria-label='${label}']`;
        } else if (label) {
            data.selector = `//*[@aria-label='${label}']`;
        } else if (role && text.length > 3) {
            data.selector = `//${data.tag.toLowerCase()}[@role='${role}' and contains(., '${text.substring(0,30)}')]`;
        } else if (text.length > 3) {
            data.selector = `//*[contains(., '${text.substring(0,30)}')]`;
        } else {
            data.selector = `${data.tag}_NO_SELECTOR`;
        }
        
        // Agregar campos para compatibilidad con output
        data.text = text.substring(0, 100);
        data.label = label;
        data.class = data.className;
        
        window._clickQueue.push(data);
        
        let badge = data.inModal ? " [🔴 MODAL]" : "";
        window._console.innerHTML = `🔥 CAPTURADO${badge}\\n<${data.tag}> ${data.role || data.ariaLabel || data.id || ''}\\n${data.selector}`;
        
        console.log("🖱️ AUTO:", data);
    }
    
    // Reinstalar listeners cada 1 segundo (AUTO-FIX)
    if (!window._autoFixInterval) {
        window._autoFixInterval = setInterval(() => {
            // Remover listeners viejos
            window.removeEventListener('mousedown', captureClick, true);
            document.removeEventListener('mousedown', captureClick, true);
            
            // Reinstalar
            window.addEventListener('mousedown', captureClick, true);
            document.addEventListener('mousedown', captureClick, true);
            
            console.log("🔄 Listeners reinstalados");
        }, 1000);
        
        console.log("✅ AUTO-FIX interval activo (1s)");
    }
    
    // Instalar inicialmente
    window.addEventListener('mousedown', captureClick, true);
    document.addEventListener('mousedown', captureClick, true);
    
})();
"""

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("="*70)
    print("🔥   SCRAPER AUTO-FIX - SE AUTO-REPARA")
    print("="*70)
    print("✅ Reinstala listeners cada 1 segundo automáticamente")
    print("✅ Borde AZUL para indicar AUTO-FIX")
    print("✅ Más información en cada clic (id, class, role)")
    print("="*70)
    
    driver = setup_driver()
    driver.get("https://drive.google.com")
    
    print("\\n🔥 AUTO-FIX ACTIVO - Borde AZUL en Chrome")
    print("Se auto-repara cada 1 segundo.\\n")
    
    try:
        while True:
            try:
                # Inyectar cada ciclo (el script se protege contra duplicados)
                driver.execute_script(JS_AUTOFIX)
                
                clicks = driver.execute_script("return window._clickQueue || [];")
                
                if clicks:
                    driver.execute_script("window._clickQueue = [];")
                    
                    for click in clicks:
                        badge = "🔴 [MODAL] " if click.get('inModal') else ""
                        print(f"\n{'='*70}")
                        print(f"🖱️  {badge}<{click['tag']}>")
                        print(f"{'='*70}")
                        
                        # Texto
                        if click.get('text'):
                            print(f"📝 TEXTO: '{click['text']}'")
                        
                        # Identificadores
                        if click.get('id'):
                            print(f"🆔 id: '{click['id']}'")
                        if click.get('class') and len(str(click.get('class'))) < 80:
                            print(f"📦 class: '{click['class']}'")
                        
                        # ARIA
                        if click.get('role'):
                            print(f"🏷️  role: '{click['role']}'")
                        if click.get('label'):
                            print(f"🏷️  aria-label: '{click['label']}'")
                        
                        # Selector
                        print(f"🤖 SELECTOR: {click['selector']}")
                        
                        # Contexto adicional
                        contexts = []
                        if click.get('inModal'):
                            contexts.append("MODAL")
                        if click.get('inButton'):
                            contexts.append("BUTTON")
                        if click.get('inTab'):
                            contexts.append("TAB")
                        if click.get('inTablist'):
                            contexts.append("TABLIST")
                        
                        if contexts:
                            print(f"🌳 CONTEXTO: {', '.join(contexts)}")
                        
                        # Posición
                        if click.get('rect'):
                            r = click['rect']
                            print(f"📍 POSICIÓN: x={r.get('x')}, y={r.get('y')}, w={r.get('width')}, h={r.get('height')}")
                        
                        # Padres
                        if click.get('parent1'):
                            p1 = click['parent1']
                            if p1.get('tag'):
                                parent_info = f"<{p1['tag']}>"
                                if p1.get('role'):
                                    parent_info += f" role={p1['role']}"
                                if p1.get('id'):
                                    parent_info += f" id={p1['id']}"
                                print(f"👪 PADRE: {parent_info}")
                        
                        # Modificado
                        if click.get('wasModified'):
                            print(f"⚠️  Original: <{click.get('originalTag')}> → Modificado a: <{click['tag']}>")
                        
                        print(f"{'='*70}")
            except:
                pass
            
            time.sleep(0.2)

    except KeyboardInterrupt:
        print("\\n👋 Cerrado.")
        driver.quit()

if __name__ == "__main__":
    main()
