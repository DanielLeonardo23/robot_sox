#!/usr/bin/env python3
"""
Script simple para ejecutar el robot de capturas de pantalla
"""

from web_screenshot_robot import WebScreenshotRobot
import json
import sys

def load_urls_from_file(filename):
    """Carga URLs desde un archivo de texto"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        return urls
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo {filename}")
        return []

def load_urls_from_json(filename):
    """Carga URLs desde un archivo JSON"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data.get('urls', [])
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo {filename}")
        return []
    except json.JSONDecodeError:
        print(f"Error: El archivo {filename} no es un JSON válido")
        return []

def main():
    print("🤖 Robot de Capturas de Pantalla Web")
    print("=" * 40)
    
    # URLs de ejemplo (puedes modificar esta lista)
    urls = [
        "https://www.google.com",
        "https://www.github.com",
        "https://www.stackoverflow.com"
    ]
    
    # Verificar si se proporcionó un archivo de URLs
    if len(sys.argv) > 1:
        filename = sys.argv[1]
        if filename.endswith('.json'):
            urls = load_urls_from_json(filename)
        else:
            urls = load_urls_from_file(filename)
    
    if not urls:
        print("No se encontraron URLs para procesar.")
        print("Uso: python run_robot.py [archivo_urls.txt]")
        print("O crea un archivo 'urls.txt' con una URL por línea")
        return
    
    print(f"📋 URLs a procesar: {len(urls)}")
    for i, url in enumerate(urls, 1):
        print(f"  {i}. {url}")
    
    print("\n🚀 Iniciando robot...")
    
    # Crear instancia del robot
    robot = WebScreenshotRobot(headless=True)
    
    try:
        # Procesar URLs
        results = robot.process_urls(urls, "webpage")
        
        # Mostrar resultados
        print("\n" + "=" * 40)
        print("📊 RESULTADOS")
        print("=" * 40)
        
        successful = 0
        failed = 0
        
        for result in results:
            if result['success']:
                print(f"✅ {result['url']}")
                print(f"   📁 Guardado: {result['file']}")
                successful += 1
            else:
                print(f"❌ {result['url']}")
                if 'error' in result:
                    print(f"   💥 Error: {result['error']}")
                failed += 1
            print()
        
        print(f"📈 Resumen: {successful} exitosas, {failed} fallidas")
        
    except Exception as e:
        print(f"💥 Error en la ejecución: {str(e)}")
    
    finally:
        # Cerrar el robot
        robot.close()
        print("🔚 Robot finalizado")

if __name__ == "__main__":
    main() 