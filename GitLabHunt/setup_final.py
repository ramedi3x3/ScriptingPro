"""
✅ SOLUCIÓN SIMPLE - GITLAB TOKEN
URL correcta + Configuración automática
"""
import sys, io, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from DrissionPage import ChromiumPage

print("="*70)
print("✅ GITLAB TOKEN - SOLUCIÓN DIRECTA")
print("="*70)

# Conectar
print("\n🌐 Conectando a Brave...")
try:
    page = ChromiumPage()
    print("✅ Conectado\n")
except Exception as e:
    print(f"❌ Error: {e}\n")
    exit(1)

# URL CORRECTA (gracias al browser subagent)
TOKEN_URL = 'https://gitlab.com/-/user_settings/personal_access_tokens'

print(f"📍 Navegando a: {TOKEN_URL}\n")
page.get(TOKEN_URL)
time.sleep(3)

# Verificar que estamos en la página correcta
current_url = page.url
print(f"✅ URL actual: {current_url}\n")

if '404' in page.html or 'not found' in page.html.lower():
    print("⚠️ Todavía da 404!")
    print("   Esto significa que no estás logueado en GitLab\n")
    print("💡 SOLUCIÓN:")
    print("   1. En el navegador, ve a: https://gitlab.com")
    print("   2. Haz login con tu cuenta")
    print("   3. Vuelve a ejecutar este script\n")
    input("Presiona ENTER para cerrar...")
    exit(1)

# Scroll down
print("📜 Scrolling al formulario...")
page.scroll.to_bottom()
time.sleep(1)

# Rellenar formulario
print("\n📝 Llenando formulario de token...\n")

print("[1/3] Nombre...")
success = page.run_js('''
    (() => {
        const input = document.querySelector('input[name*="name"]');
        if (input) {
            input.value = 'bug-bounty-final';
            input.dispatchEvent(new Event('input', { bubbles: true }));
            return true;
        }
        return false;
    })()
''')
print(f"   {'✅' if success else '⚠️'} bug-bounty-final")
time.sleep(0.5)

print("\n[2/3] Scope API...")
success = page.run_js('''
    (() => {
        const checkbox = document.querySelector('input[value="api"]');
        if (checkbox) {
            if (!checkbox.checked) {
                checkbox.click();
            }
            return true;
        }
        return false;
    })()
''')
print(f"   {'✅' if success else '⚠️'} Marcado")
time.sleep(0.5)

print("\n[3/3] Creando...")
success = page.run_js('''
    (() => {
        const buttons = document.querySelectorAll('button, input[type="submit"]');
        for (let btn of buttons) {
            const text = (btn.textContent || btn.value || '').toLowerCase();
            if (text.includes('create') && text.includes('token')) {
                btn.click();
                return true;
            }
        }
        return false;
    })()
''')

if success:
    print("   ✅ Submit enviado")
    time.sleep(4)
else:
    print("   ⚠️ Botón no encontrado, intentando alternativa...")
    page.run_js('document.querySelector("form").submit()')
    time.sleep(4)

# Extraer token
print("\n" + "="*70)
print("🔑 EXTRAYENDO TOKEN")
print("="*70 + "\n")

token = page.run_js('''
    (() => {
        // Buscar en todos los inputs readonly
        const inputs = Array.from(document.querySelectorAll('input'));
        for (let input of inputs) {
            const val = input.value || '';
            if (val.startsWith('glpat-') && val.length > 20) {
                return val;
            }
        }
        
        //  Buscar en code/pre
        const codes = Array.from(document.querySelectorAll('code, pre'));
        for (let code of codes) {
            const text = code.textContent.trim();
            if (text.startsWith('glpat-')) {
                return text;
            }
        }
        
        // Buscar en DIVs con el token
        const divs = Array.from(document.querySelectorAll('div'));
        for (let div of divs) {
            const text = div.textContent;
            const match = text.match(/(glpat-[A-Za-z0-9_-]{20,})/);
            if (match) return match[1];
        }
        
        return null;
    })()
''')

if token:
    print(f"✅ TOKEN OBTENIDO!")
    print(f"   {token[:35]}...{token[-12:]}\n")
    
    with open('GitLabHunt/token.txt', 'w') as f:
        f.write(token)
    
    print("💾 Guardado en: GitLabHunt/token.txt\n")
else:
    print("⚠️ No se pudo extraer automáticamente\n")
    print("🔍 Mira la pantalla del navegador")
    print("   Busca el token que empieza con 'glpat-'\n")
    
    token = input("Pega el token aquí: ").strip()
    
    if not token or not token.startswith('glpat-'):
        print("\n❌ Token inválido\n")
        input("Presiona ENTER...")
        exit(1)

# Obtener Project ID
print("="*70)
print("📋 OBTENIENDO PROJECT ID")
print("="*70 + "\n")

PROJECT_URL = 'https://gitlab.com/mrnoboddy/ramedivenus-project/-/edit'
print(f"📂 Navegando a: {PROJECT_URL}\n")
page.get(PROJECT_URL)
time.sleep(3)

project_id = page.run_js('''
    (() => {
        // gon global variable
        if (window.gon && window.gon.current_project_id) {
            return String(window.gon.current_project_id);
        }
        
        // Buscar en texto
        const text = document.body.innerText;
        const patterns = [
            /Project ID[:\\s]+(\\d+)/i,
            /^ID[:\\s]+(\\d{5,})/m
        ];
        
        for (let pattern of patterns) {
            const match = text.match(pattern);
            if (match && match[1]) {
                return match[1];
            }
        }
        
        return null;
    })()
''')

if project_id:
    print(f"✅ Project ID: {project_id}\n")
else:
    print("⚠️ No encontrado\n")
    print("Busca 'Project ID' en la página")
    project_id = input("Ingresa el Project ID: ").strip()

# Configurar Scripts
print("="*70)
print("🔧 CONFIGURANDO SCRIPTS")
print("="*70 + "\n")

scripts = [
    'GitLabHunt/gitlab_ssrf_tester.py',
    'GitLabHunt/gitlab_upload_tester.py'
]

for script_path in scripts:
    print(f"📝 {script_path.split('/')[-1]}...")
    
    try:
        with open(script_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        content = re.sub(r'token = None.*', f'token = "{token}"  # ✅', content)
        content = re.sub(r'project_id = None.*', f'project_id = "{project_id}"  # ✅', content)
        
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"   ✅ Configurado\n")
    except Exception as e:
        print(f"   ❌ Error: {e}\n")

# Guardar credenciales
with open('GitLabHunt/credentials.txt', 'w') as f:
    f.write(f"PROJECT_ID={project_id}\n")
    f.write(f"TOKEN={token}\n")

# Final
print("="*70)
print("✅ ¡COMPLETADO!")
print("="*70)
print(f"\n📊 Resumen:")
print(f"   Project ID: {project_id}")
print(f"   Token: {token[:30]}...{token[-10:]}")
print(f"   Scripts: Configurados\n")

print("🚀 AHORA EJECUTA LOS TESTS:\n")
print("   python GitLabHunt\\gitlab_ssrf_tester.py")
print("   python GitLabHunt\\gitlab_upload_tester.py\n")

run_now = input("¿Ejecutar tests AHORA? (s/n): ").strip().lower()

if run_now == 's':
    import subprocess
    
    print("\n" + "="*70)
    print("🔥 SSRF TESTER")
    print("="*70 + "\n")
    
    subprocess.run(['python', 'GitLabHunt/gitlab_ssrf_tester.py'])
    
    print("\n" + "="*70)
    print("📁 UPLOAD TESTER")  
    print("="*70 + "\n")
    
    subprocess.run(['python', 'GitLabHunt/gitlab_upload_tester.py'])
    
    print("\n✅ Tests completados!\n")

print("\n⏳ Navegador permanece abierto...")
input("Presiona ENTER para cerrar...")
