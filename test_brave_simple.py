"""
🚀 CONEXIÓN DIRECTA A BRAVE - VERSIÓN SIMPLIFICADA
"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("Intentando importar DrissionPage...")

try:
    from DrissionPage import ChromiumPage
    print("✅ DrissionPage importado con éxito\n")
except Exception as e:
    print(f"❌ Error importando: {e}")
    sys.exit(1)

print("Intentando crear ChromiumPage...")

try:
    # Crear página (intentará conectarse a Chromium/Brave abierto)
    page = ChromiumPage()
    print("✅ ¡CONECTADO A BRAVE!\n")
    
    print("Navegando a HackerOne...")
    page.get('https://hackerone.com/directory/programs')
    
    print(f"✅ Título: {page.title}")
    print(f"✅ URL: {page.url}")
    
    print("\n✨ ¡Funcionó! Mira el navegador - debería estar en HackerOne\n")
    
    input("Presiona ENTER para cerrar...")
    
except Exception as e:
    print(f"❌ Error: {e}")
    print("\nPosibles soluciones:")
    print("1. Asegúrate de que Brave esté abierto")
    print("2. Cierra otras instancias de Python")
    print("3. Reinicia Brave")
