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

# Script que inspecciona el modal automáticamente
JS_INSPECTOR = """
(function() {
    let results = {
        modals: [],
        tabs: [],
        buttons: [],
        allInteractive: []
    };
    
    // 1. Buscar TODOS los modales
    let modals = document.querySelectorAll('[role="dialog"]');
    results.modals = Array.from(modals).map(m => ({
        tag: m.tagName,
        ariaLabel: m.getAttribute('aria-label'),
        id: m.id,
        className: m.className,
        childCount: m.children.length
    }));
    
    // 2. Buscar TODAS las pestañas (tabs)
    let tabs = document.querySelectorAll('[role="tab"]');
    results.tabs = Array.from(tabs).map(t => ({
        tag: t.tagName,
        text: t.innerText || t.textContent,
        ariaLabel: t.getAttribute('aria-label'),
        ariaSelected: t.getAttribute('aria-selected'),
        id: t.id,
        className: t.className,
        x: Math.round(t.getBoundingClientRect().x),
        y: Math.round(t.getBoundingClientRect().y)
    }));
    
    // 3. Buscar TODOS los botones dentro de modales
    modals.forEach(modal => {
        let buttons = modal.querySelectorAll('button, [role="button"]');
        buttons.forEach(b => {
            results.buttons.push({
                tag: b.tagName,
                text: (b.innerText || b.textContent || '').substring(0, 50),
                ariaLabel: b.getAttribute('aria-label'),
                role: b.getAttribute('role'),
                id: b.id,
                className: b.className
            });
        });
    });
    
    // 4. Buscar TODOS los elementos interactivos
    let interactive = document.querySelectorAll('[role="tab"], [role="button"], button, [role="tablist"]');
    results.allInteractive = Array.from(interactive).map(el => ({
        tag: el.tagName,
        role: el.getAttribute('role'),
        text: (el.innerText || el.textContent || '').substring(0, 50),
        ariaLabel: el.getAttribute('aria-label'),
        ariaSelected: el.getAttribute('aria-selected'),
        inModal: el.closest('[role="dialog"]') !== null
    }));
    
    return results;
})();
"""

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("="*70)
    print("🔍   INSPECTOR AUTOMÁTICO DE MODALES")
    print("="*70)
    print("Este script inspecciona automáticamente el modal y te muestra")
    print("TODA la información de pestañas, botones y elementos interactivos.")
    print("="*70)
    
    driver = setup_driver()
    driver.get("https://drive.google.com")
    
    print("\\n✅ Chrome abierto")
    print("\\n📋 INSTRUCCIONES:")
    print("1. Abre el modal de 'Compartir' manualmente")
    print("2. Presiona ENTER aquí cuando el modal esté abierto")
    print("3. El script inspeccionará TODO automáticamente\\n")
    
    input("Presiona ENTER cuando el modal esté abierto...")
    
    print("\\n🔍 Inspeccionando modal...\\n")
    
    try:
        results = driver.execute_script(JS_INSPECTOR)
        
        if not results:
            print("❌ No se pudo ejecutar el script. Intentando método alternativo...")
            
            # Método alternativo más simple
            tabs = driver.execute_script("""
                let tabs = document.querySelectorAll('[role="tab"]');
                return Array.from(tabs).map(t => ({
                    text: t.innerText || t.textContent,
                    ariaLabel: t.getAttribute('aria-label'),
                    ariaSelected: t.getAttribute('aria-selected')
                }));
            """)
            
            print("\n" + "="*70)
            print("📑 PESTAÑAS ENCONTRADAS (método alternativo):")
            print("="*70)
            
            if tabs:
                for i, tab in enumerate(tabs, 1):
                    print(f"\nPestaña #{i}:")
                    print(f"  Texto: '{tab.get('text')}'")
                    print(f"  aria-label: '{tab.get('ariaLabel')}'")
                    print(f"  aria-selected: '{tab.get('ariaSelected')}'")
                    
                    if tab.get('ariaLabel'):
                        print(f"  🤖 SELECTOR: //div[@role='tab'][@aria-label='{tab['ariaLabel']}']")
            else:
                print("\n⚠️  No se encontraron pestañas. ¿Está el modal abierto?")
                print("\n💡 Intenta:")
                print("   1. Asegúrate de que el modal esté completamente abierto")
                print("   2. Espera 2-3 segundos después de abrirlo")
                print("   3. Luego presiona ENTER")
            
            input("\nPresiona ENTER para cerrar...")
            driver.quit()
            return
        
        # Mostrar modales
        print("="*70)
        print("🔴 MODALES ENCONTRADOS:")
        print("="*70)
        if results.get('modals'):
            for i, modal in enumerate(results['modals'], 1):
                print(f"\nModal #{i}:")
                print(f"  Tag: {modal.get('tag')}")
                print(f"  aria-label: {modal.get('ariaLabel')}")
                print(f"  id: {modal.get('id')}")
                print(f"  Hijos: {modal.get('childCount')}")
        else:
            print("\n⚠️  No se encontraron modales")
        
        # Mostrar pestañas
        print("\n" + "="*70)
        print("📑 PESTAÑAS (TABS) ENCONTRADAS:")
        print("="*70)
        if results.get('tabs'):
            for i, tab in enumerate(results['tabs'], 1):
                print(f"\nPestaña #{i}:")
                print(f"  Texto: '{tab.get('text')}'")
                print(f"  aria-label: '{tab.get('ariaLabel')}'")
                print(f"  aria-selected: '{tab.get('ariaSelected')}'")
                print(f"  Tag: {tab.get('tag')}")
                print(f"  Posición: x={tab.get('x')}, y={tab.get('y')}")
                
                # Generar selector
                if tab.get('ariaLabel'):
                    selector = f"//div[@role='tab'][@aria-label='{tab['ariaLabel']}']"
                elif tab.get('text'):
                    selector = f"//div[@role='tab' and contains(., '{tab['text']}')]"
                else:
                    selector = "NO_SELECTOR"
                
                print(f"  🤖 SELECTOR: {selector}")
        else:
            print("\n⚠️  No se encontraron pestañas")
        
        # Mostrar botones
        print("\n" + "="*70)
        print("🔘 BOTONES EN MODAL:")
        print("="*70)
        if results.get('buttons'):
            for i, btn in enumerate(results['buttons'][:10], 1):
                print(f"\nBotón #{i}:")
                print(f"  Texto: '{btn.get('text')}'")
                print(f"  aria-label: '{btn.get('ariaLabel')}'")
                print(f"  Tag: {btn.get('tag')}")
        else:
            print("\n⚠️  No se encontraron botones")
        
        print("\n" + "="*70)
        print("✅ INSPECCIÓN COMPLETADA")
        print("="*70)
        
        # Guardar en archivo
        output_file = get_relative_path("modal_inspection.txt")
        with open(output_file, 'w', encoding='utf-8') as f:
            import json
            f.write(json.dumps(results, indent=2, ensure_ascii=False))
        
        print(f"\n📄 Resultados guardados en: {output_file}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    input("\nPresiona ENTER para cerrar...")
    driver.quit()

if __name__ == "__main__":
    main()
