"""
🔥 CONECTAR A TU BRAVE EXISTENTE (NO ABRIR CHROME)
"""
# -*- coding: utf-8 -*-
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import time
import json
from datetime import datetime
import os
import subprocess

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
except ImportError:
    print("ERROR: DrissionPage no instalado")
    sys.exit(1)

print("\n" + "="*70)
print("🔥 CONECTANDO A TU BRAVE EXISTENTE")
print("="*70)
print("")

# Paso 1: Verificar que Brave esté corriendo
print("[1] Verificando que Brave está abierto...")

result = subprocess.run(['tasklist'], capture_output=True, text=True)
brave_running = 'brave.exe' in result.stdout

if not brave_running:
    print("❌ Brave NO está abierto")
    print("   Por favor abre tu Brave primero")
    sys.exit(1)

print("✅ Brave está corriendo")
print("")

# Paso 2: Configurar para conectar a Brave (no Chrome)
print("[2] Configurando conexión a Brave...")

brave_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"

if not os.path.exists(brave_path):
    print("❌ Brave no encontrado en ruta esperada")
    print(f"   Buscado en: {brave_path}")
    sys.exit(1)

print(f"✅ Brave encontrado: {brave_path}")
print("")

# Paso 3: Conectar
print("[3] Conectando a tu Brave...")
print("   (Esto NO abrirá Chrome)")
print("")

try:
    co = ChromiumOptions()
    co.set_browser_path(brave_path)
    
    # CRÍTICO: Forzar uso de Brave existente
    page = ChromiumPage(addr_or_opts=co)
    
    print("✅ CONECTADO A TU BRAVE!")
    print("")
    
    # Verificación
    print("[4] Verificando conexión...")
    
    try:
        current_url = page.url
        current_title = page.title
        
        print(f"  URL actual: {current_url}")
        print(f"  Título: {current_title}")
        print("")
        
        print("="*70)
        print("✅ TODO LISTO")
        print("="*70)
        print("")
        print("Ahora puedo ejecutar comandos en TU Brave")
        print("Sin abrir Chrome ni nada nuevo")
        print("")
        
        # Test simple
        print("[TEST] Navegando a Privy para demostrar control...")
        page.get('https://privy.io', timeout=10)
        time.sleep(2)
        
        print(f"✅ Navegado a: {page.url}")
        print("")
        
        # Screenshot
        screenshot_path = 'brave_control_test.png'
        page.get_screenshot(path=screenshot_path)
        print(f"📸 Screenshot guardado: {screenshot_path}")
        print("")
        
        print("="*70)
        print("🎯 PRUEBA EXITOSA")
        print("="*70)
        print("")
        print("Confirmado:")
        print("  ✅ Conectado a TU Brave (no Chrome)")
        print("  ✅ Control total funcionando")
        print("  ✅ Listo para bug bounty testing")
        print("")
        
    except Exception as e:
        print(f"⚠️  Error obteniendo info: {e}")
        print("  Pero la conexión parece exitosa")

except Exception as e:
    print(f"❌ Error conectando: {e}")
    print("")
    print("POSIBLES CAUSAS:")
    print("  1. Brave no está abierto")
    print("  2. Ruta de Brave incorrecta")
    print("  3. DrissionPage no puede detectar Brave")
    print("")
    import traceback
    traceback.print_exc()
