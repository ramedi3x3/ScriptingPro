"""
👻 DEMOSTRACIÓN ESPECTACULAR - CONTROL TOTAL DE BRAVE
¡Prepárate para ver MAGIA REAL!
"""
import sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from DrissionPage import ChromiumPage

print("="*70)
print("👻 PREPARANDO DEMOSTRACIÓN ESPECTACULAR...")
print("="*70)

# Conectar
print("\n[1/6] Conectando a Brave...")
page = ChromiumPage()
print("✅ ¡Conectado!\n")

print("="*70)
print("✨ ¡COMIENZA EL SHOW! ✨")
print("="*70)
print("\n🎬 Mira el navegador - se mueve SOLO...\n")

time.sleep(1)

# ACT 1: HackerOne
print("🎯 [ACT 1] Navegando a HackerOne...")
page.get('https://hackerone.com/directory/programs')
time.sleep(2)
print(f"   ✅ {page.title}")

# ACT 2: Scroll animado
print("\n📜 [ACT 2] Scroll automático súper fluido...")
for i in range(8):
    page.run_js(f'window.scrollBy(0, {80 + i*20})')
    print(f"   ↓ {i+1}/8")
    time.sleep(0.3)

# ACT 3: Scroll al top
print("\n⬆️  [ACT 3] Volviendo arriba...")
page.run_js('window.scrollTo(0, 0)')
time.sleep(1)

# ACT 4: Extraer programas
print("\n🔍 [ACT 4] Extrayendo programas automáticamente...")

programs = page.run_js('''
    (() => {
        const progs = [];
        document.querySelectorAll('a[href*="/security"]').forEach(a => {
            const text = a.textContent.trim();
            if (text && text.length > 3 && text.length < 50) {
                progs.push(text);
            }
        });
        return [...new Set(progs)].slice(0, 10);
    })()
''')

if programs:
    print(f"   ✅ {len(programs)} programas encontrados:")
    for p in programs[:5]:
        print(f"      → {p}")

# ACT 5: GitLab
print("\n🦊 [ACT 5] Navegando a GitLab bug bounty...")
page.get('https://hackerone.com/gitlab')
time.sleep(2)
print(f"   ✅ {page.title}")

time.sleep(1)

# ACT 6: Shopify
print("\n🛒 [ACT 6] Navegando a Shopify bug bounty...")
page.get('https://hackerone.com/shopify')
time.sleep(2)
print(f"   ✅ {page.title}")

# ACT 7: Screenshot
print("\n📸 [ACT 7] Capturando evidencia...")
page.get_screenshot(path='shopify_bounty.png')
print("   ✅ Screenshot guardado")

# ACT 8: Volver al directory
print("\n↩️  [ACT 8] Regresando al directorio...")
page.get('https://hackerone.com/directory/programs')
time.sleep(1)

# FINALE
print("\n" + "="*70)
print("✨ ¡FINALE ESPECTACULAR! ✨")
print("="*70)

print("""
🎉 ¡DEMOSTRACIÓN COMPLETADA!

Todo lo que viste fue 100% AUTOMATIZADO:
✅ Navegación entre páginas
✅ Scrolls suaves
✅ Extracción de datos
✅ Screenshots automáticos
✅ Control TOTAL del navegador

Ahora imagina usarlo para:
🔥 Reconocimiento en 50 subdominios
🔥 Fuzzing de 10,000 endpoints
🔥 Testing automático de vulnerabilidades
🔥 Extracción masiva de información

¡ESO ES LO QUE HAREMOS PARA BUG BOUNTY! 🚀
""")

print("\n⏳ Navegador permanece abierto en HackerOne...")
print("   Listo para elegir un target\n")

input("Presiona ENTER cuando estés listo para comenzar el ataque real...")
