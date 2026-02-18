"""
🌐 BRAVE BROWSER - TEMPLATE DE CONEXIÓN
Para usar con DrissionPage en pentesting/automatización

REQUISITOS:
1. Brave Browser instalado
2. Python 3.8+
3. DrissionPage instalado: pip install DrissionPage

AUTOR: Template para compartir
USO: Copia este código como base para tus scripts
"""

import sys, io, subprocess
from datetime import datetime

# Encoding UTF-8 para Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
except ImportError:
    print("ERROR: DrissionPage no instalado")
    print("Instalar con: pip install DrissionPage")
    sys.exit(1)

def connect_brave():
    """
    Conecta al navegador Brave del usuario
    
    IMPORTANTE: Esta función busca una instancia EXISTENTE de Brave
    NO abre un nuevo navegador, se conecta al que está abierto.
    """
    
    # Verificar que Brave esté corriendo
    tasklist = subprocess.run(
        ['tasklist'], 
        capture_output=True, 
        text=True
    ).stdout
    
    if 'brave.exe' not in tasklist:
        print("ERROR: Brave no está corriendo")
        print("SOLUCIÓN: Abre Brave manualmente primero")
        return None
    
    # Configurar opciones para Brave
    co = ChromiumOptions()
    
    # RUTA: Ajustar si Brave está en otra ubicación
    co.set_browser_path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")
    
    # Conectar a instancia existente
    try:
        page = ChromiumPage(addr_or_opts=co)
        print("✅ Conectado a Brave exitosamente")
        return page
    
    except Exception as e:
        print(f"ERROR al conectar: {e}")
        return None

# EJEMPLO DE USO
if __name__ == "__main__":
    print("="*70)
    print("🌐 BRAVE BROWSER - TEST DE CONEXIÓN")
    print("="*70)
    
    # Conectar
    page = connect_brave()
    
    if not page:
        print("\n❌ NO se pudo conectar")
        print("\nPasos para solucionar:")
        print("1. Abre Brave manualmente")
        print("2. Ejecuta este script de nuevo")
        sys.exit(1)
    
    # Test: Navegar a página
    print("\nProbando navegación...")
    page.get('https://www.google.com', timeout=10)
    print("✅ Navegación exitosa")
    
    # Test: Obtener título
    title = page.run_js('document.title')
    print(f"✅ Título de página: {title}")
    
    print("\n" + "="*70)
    print("✅ TODO FUNCIONANDO CORRECTAMENTE")
    print("="*70)
    print("\nAhora puedes usar 'page' para automatizar Brave")
    print("Ejemplo: page.get('https://ejemplo.com')")
