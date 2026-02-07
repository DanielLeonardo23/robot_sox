"""
INSPECTOR AVANZADO CON PLAYWRIGHT
Captura TODOS los datos posibles de cada elemento clickeado
"""
import asyncio
import json
from playwright.async_api import async_playwright
import os

def get_relative_path(path):
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), path)

# Script de captura ULTRA DETALLADO
JS_ULTRA_DETAILED = """
(function() {
    if (window._inspectorActive) return;
    window._inspectorActive = true;
    window._clickData = [];
    
    console.log("🔍 INSPECTOR ULTRA-DETALLADO ACTIVO");
    document.body.style.border = "12px solid #ff00ff";
    
    let console_div = document.createElement('div');
    console_div.style.cssText = `
        position: fixed; bottom: 0; left: 0; width: 100%; height: 100px;
        background: rgba(255,0,255,0.95); color: #fff; font: bold 14px consolas;
        padding: 12px; z-index: 99999999; pointer-events: none;
    `;
    console_div.innerHTML = "🔍 ULTRA-DETALLADO: Captura TODO";
    document.body.appendChild(console_div);
    
    function getAllData(el) {
        if (!el) return {};
        
        // Subir al elemento interactivo
        let original = el;
        if (['SPAN', 'DIV', 'PATH', 'SVG', 'G', 'CIRCLE', 'RECT'].includes(el.tagName)) {
            let parent = el.parentElement;
            while (parent && parent !== document.body) {
                if (parent.getAttribute('role') || parent.tagName === 'BUTTON' || parent.tagName === 'A') {
                    el = parent;
                    break;
                }
                parent = parent.parentElement;
            }
        }
        
        let data = {
            // Básico
            tag: el.tagName,
            id: el.id || null,
            className: el.className || null,
            
            // Texto
            innerText: (el.innerText || '').substring(0, 150),
            textContent: (el.textContent || '').substring(0, 150),
            
            // ARIA
            role: el.getAttribute('role'),
            ariaLabel: el.getAttribute('aria-label'),
            ariaDescribedBy: el.getAttribute('aria-describedby'),
            ariaExpanded: el.getAttribute('aria-expanded'),
            ariaSelected: el.getAttribute('aria-selected'),
            
            // Otros atributos
            title: el.getAttribute('title'),
            name: el.getAttribute('name'),
            type: el.getAttribute('type'),
            href: el.getAttribute('href'),
            dataTooltip: el.getAttribute('data-tooltip'),
            
            // Posición
            rect: {
                x: el.getBoundingClientRect().x,
                y: el.getBoundingClientRect().y,
                width: el.getBoundingClientRect().width,
                height: el.getBoundingClientRect().height
            },
            
            // Contexto
            inModal: el.closest('[role="dialog"]') !== null,
            inButton: el.closest('button') !== null,
            inLink: el.closest('a') !== null,
            
            // Padres
            parentTag: el.parentElement?.tagName,
            parentRole: el.parentElement?.getAttribute('role'),
            parentId: el.parentElement?.id,
            
            // Original (si cambió)
            originalTag: original.tagName,
            wasModified: original !== el
        };
        
        // Todos los atributos
        data.allAttributes = {};
        if (el.attributes) {
            for (let attr of el.attributes) {
                data.allAttributes[attr.name] = attr.value;
            }
        }
        
        return data;
    }
    
    window.addEventListener('mousedown', (e) => {
        let target = e.target;
        
        try {
            target.style.outline = '10px solid #ff00ff';
            setTimeout(() => target.style.outline = '', 2000);
        } catch(ex) {}
        
        let data = getAllData(target);
        window._clickData.push(data);
        
        console_div.innerHTML = `🔍 CAPTURADO: <${data.tag}> ${data.role || data.ariaLabel || data.id || ''}`;
        console.log("🔍 ULTRA:", data);
        
    }, true);
    
})();
"""

async def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("="*70)
    print("🔍   INSPECTOR ULTRA-DETALLADO (PLAYWRIGHT)")
    print("="*70)
    print("✅ Captura TODOS los datos posibles")
    print("✅ Borde MAGENTA para indicar modo ultra")
    print("✅ Usa Playwright (más potente que Selenium)")
    print("="*70)
    
    profile_dir = os.path.abspath(get_relative_path("chrome_selenium_profile"))
    
    async with async_playwright() as p:
        print("\n🚀 Abriendo Chrome con Playwright...")
        
        browser = await p.chromium.launch_persistent_context(
            user_data_dir=profile_dir,
            headless=False,
            args=['--no-sandbox', '--disable-dev-shm-usage'],
            viewport={'width': 1920, 'height': 1080}
        )
        
        page = browser.pages[0] if browser.pages else await browser.new_page()
        await page.goto('https://drive.google.com')
        
        print("✅ Chrome abierto - Borde MAGENTA")
        print("Haz clic en cualquier elemento.\n")
        
        # Inyectar script
        await page.evaluate(JS_ULTRA_DETAILED)
        
        try:
            while True:
                # Leer datos
                clicks = await page.evaluate("window._clickData || []")
                
                if clicks:
                    await page.evaluate("window._clickData = []")
                    
                    for click in clicks:
                        print("\n" + "="*70)
                        print(f"🔍 ELEMENTO CLICKEADO: <{click['tag']}>")
                        print("="*70)
                        
                        if click.get('wasModified'):
                            print(f"⚠️  Original: <{click['originalTag']}> → Modificado a: <{click['tag']}>")
                        
                        print(f"\n📝 TEXTO:")
                        if click.get('innerText'):
                            print(f"   innerText: '{click['innerText']}'")
                        if click.get('textContent'):
                            print(f"   textContent: '{click['textContent']}'")
                        
                        print(f"\n🏷️  IDENTIFICADORES:")
                        if click.get('id'):
                            print(f"   id: '{click['id']}'")
                        if click.get('className'):
                            print(f"   class: '{click['className']}'")
                        if click.get('name'):
                            print(f"   name: '{click['name']}'")
                        
                        print(f"\n♿ ARIA:")
                        if click.get('role'):
                            print(f"   role: '{click['role']}'")
                        if click.get('ariaLabel'):
                            print(f"   aria-label: '{click['ariaLabel']}'")
                        if click.get('ariaExpanded'):
                            print(f"   aria-expanded: '{click['ariaExpanded']}'")
                        if click.get('ariaSelected'):
                            print(f"   aria-selected: '{click['ariaSelected']}'")
                        
                        print(f"\n📍 POSICIÓN:")
                        rect = click.get('rect', {})
                        print(f"   x={rect.get('x'):.0f}, y={rect.get('y'):.0f}, w={rect.get('width'):.0f}, h={rect.get('height'):.0f}")
                        
                        print(f"\n🌳 CONTEXTO:")
                        if click.get('inModal'):
                            print("   🔴 DENTRO DE MODAL")
                        if click.get('inButton'):
                            print("   🔘 Dentro de botón")
                        if click.get('inLink'):
                            print("   🔗 Dentro de link")
                        
                        print(f"\n👪 PADRES:")
                        print(f"   Parent: <{click.get('parentTag')}> role={click.get('parentRole')} id={click.get('parentId')}")
                        
                        print(f"\n📦 TODOS LOS ATRIBUTOS:")
                        attrs = click.get('allAttributes', {})
                        for key, value in attrs.items():
                            if len(str(value)) < 100:
                                print(f"   {key}='{value}'")
                        
                        print("\n" + "="*70)
                
                await asyncio.sleep(0.2)
                
        except KeyboardInterrupt:
            print("\n👋 Cerrado.")
            await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
