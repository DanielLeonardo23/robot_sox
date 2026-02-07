import logging
import os
import sys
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

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("="*70)
    print("🔍   CAPTURADOR DE HTML DEL MODAL")
    print("="*70)
    print("Este script captura TODO el HTML del modal para investigar")
    print("qué estructura tiene y por qué no aparecen las pestañas.")
    print("="*70)
    
    driver = setup_driver()
    driver.get("https://drive.google.com")
    
    print("\\n✅ Chrome abierto")
    print("\\n📋 INSTRUCCIONES:")
    print("1. Abre el modal de 'Compartir' manualmente")
    print("2. Presiona ENTER aquí")
    print("3. El script capturará TODO el HTML\\n")
    
    input("Presiona ENTER cuando el modal esté abierto...")
    
    print("\\n🔍 Capturando HTML del modal...\\n")
    
    try:
        # Capturar TODO el HTML del modal
        modal_html = driver.execute_script("""
            let modals = document.querySelectorAll('[role="dialog"]');
            if (modals.length === 0) return null;
            
            let result = {
                count: modals.length,
                modals: []
            };
            
            modals.forEach((modal, index) => {
                result.modals.push({
                    index: index,
                    html: modal.outerHTML,
                    ariaLabel: modal.getAttribute('aria-label'),
                    id: modal.id,
                    className: modal.className
                });
            });
            
            return result;
        """)
        
        if not modal_html or modal_html['count'] == 0:
            print("❌ No se encontró ningún modal abierto.")
            print("\\n💡 Asegúrate de:")
            print("   1. Que el modal esté completamente abierto")
            print("   2. Que sea el modal de 'Compartir', no el panel de información")
            input("\\nPresiona ENTER para cerrar...")
            driver.quit()
            return
        
        print(f"✅ Se encontraron {modal_html['count']} modal(es)\\n")
        
        # Guardar HTML en archivos
        for modal_data in modal_html['modals']:
            index = modal_data['index']
            filename = get_relative_path(f"modal_{index}_html.html")
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(modal_data['html'])
            
            print(f"📄 Modal #{index} guardado en: {filename}")
            print(f"   aria-label: {modal_data.get('ariaLabel')}")
            print(f"   id: {modal_data.get('id')}")
            print(f"   Tamaño: {len(modal_data['html'])} caracteres\\n")
        
        # Buscar texto específico en el HTML
        print("="*70)
        print("🔍 BUSCANDO TEXTO CLAVE EN EL HTML:")
        print("="*70)
        
        for modal_data in modal_html['modals']:
            html = modal_data['html'].lower()
            index = modal_data['index']
            
            print(f"\\nModal #{index}:")
            
            keywords = [
                'miembros', 'members',
                'compartida con', 'shared with',
                'todos', 'general', 'anyone',
                'detalles', 'details',
                'comentarios', 'comments'
            ]
            
            found = []
            for keyword in keywords:
                if keyword in html:
                    found.append(keyword)
            
            if found:
                print(f"  ✅ Encontrado: {', '.join(found)}")
            else:
                print(f"  ⚠️  No se encontraron palabras clave")
        
        # Buscar todas las pestañas
        print("\\n" + "="*70)
        print("📑 PESTAÑAS DENTRO DEL MODAL:")
        print("="*70)
        
        tabs_info = driver.execute_script("""
            let modals = document.querySelectorAll('[role="dialog"]');
            let result = [];
            
            modals.forEach((modal, modalIndex) => {
                let tabs = modal.querySelectorAll('[role="tab"]');
                tabs.forEach((tab, tabIndex) => {
                    result.push({
                        modalIndex: modalIndex,
                        tabIndex: tabIndex,
                        text: tab.innerText || tab.textContent,
                        ariaLabel: tab.getAttribute('aria-label'),
                        ariaSelected: tab.getAttribute('aria-selected'),
                        outerHTML: tab.outerHTML.substring(0, 300)
                    });
                });
            });
            
            return result;
        """)
        
        if tabs_info:
            for tab in tabs_info:
                print(f"\\nModal #{tab['modalIndex']}, Pestaña #{tab['tabIndex']}:")
                print(f"  Texto: '{tab['text']}'")
                print(f"  aria-label: '{tab['ariaLabel']}'")
                print(f"  aria-selected: '{tab['ariaSelected']}'")
                print(f"  HTML: {tab['outerHTML'][:150]}...")
        else:
            print("\\n⚠️  No se encontraron pestañas en el modal")
        
        print("\\n" + "="*70)
        print("✅ CAPTURA COMPLETADA")
        print("="*70)
        print("\\n📝 Revisa los archivos modal_X_html.html para ver la estructura completa")
        
    except Exception as e:
        print(f"\\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    input("\\nPresiona ENTER para cerrar...")
    driver.quit()

if __name__ == "__main__":
    main()
