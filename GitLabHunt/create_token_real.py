"""
🔧 GITLAB TOKEN - FIX PARA URL CORRECTA
Versión corregida para la URL real de GitLab
"""
import sys, io, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from DrissionPage import ChromiumPage

print("="*70)
print("🔧 GITLAB TOKEN CREATOR - FIXED")
print("="*70)

# Conectar
print("\n🌐 Conectando a Brave...")
page = ChromiumPage()
print("✅ Conectado\n")

current_url = page.url
print(f"📍 URL actual: {current_url}\n")

# Lista de URLs posibles para tokens
token_urls = [
    'https://gitlab.com/-/user_settings/personal_access_tokens',
    'https://gitlab.com/-/profile/personal_access_tokens',
    'https://gitlab.com/profile/personal_access_tokens'
]

token_page_url = None

print("🔍 Buscando la URL correcta de tokens...\n")

for url in token_urls:
    print(f"   Probando: {url}")
    page.get(url)
    time.sleep(2)
    
    # Verificar si es 404
    if '404' not in page.html and 'not found' not in page.html.lower():
        print(f"   ✅ ¡Encontrada!\n")
        token_page_url = url
        break
    else:
        print(f"   ❌ 404\n")

if not token_page_url:
    print("⚠️ No se encontró la página de tokens")
    print("   Posibles causas:")
    print("   1. No estás logueado en GitLab")
    print("   2. La URL cambió\n")
    
    print("💡 SOLUCIÓN MANUAL:")
    print("   1. Ve a tu perfil en GitLab")
    print("   2. Click en 'Preferences' o 'Settings'")
    print("   3. Busca 'Access Tokens' en el menú")
    print("   4. Copia la URL correcta\n")
    
    manual_url = input("Pega la URL correcta aquí (o ENTER para salir): ").strip()
    
    if manual_url:
        page.get(manual_url)
        time.sleep(2)
        token_page_url = manual_url
    else:
        print("\n❌ Cancelado\n")
        exit(1)

# Ahora estamos en la página correcta
print("="*70)
print("📝 CREANDO TOKEN")
print("="*70)

# Scroll para ver el formulario
print("\n📜 Scrolling al formulario...")
page.run_js('window.scrollTo(0, document.body.scrollHeight)')
time.sleep(1)

# Llenar nombre
print("\n[1/3] Nombre del token...")
page.run_js('''
    const nameInput = document.querySelector('input[name*="name"]');
    if (nameInput) {
        nameInput.value = 'bug-bounty-auto';
        nameInput.dispatchEvent(new Event('input', { bubbles: true }));
    }
''')
time.sleep(0.5)
print("   ✅ Nombre: bug-bounty-auto")

# Marcar scope api
print("\n[2/3] Scope 'api'...")
page.run_js('''
    const apiCheckbox = document.querySelector('input[value="api"]');
    if (apiCheckbox && !apiCheckbox.checked) {
        apiCheckbox.click();
    }
''')
time.sleep(0.5)
print("   ✅ Marcado")

# Screenshot antes de crear
page.get_screenshot(path='GitLabHunt/before_create_token.png')
print("\n📸 Screenshot guardado")

# Click en crear
print("\n[3/3] Creando token...")
page.run_js('''
    const button = document.querySelector('button[type="submit"], input[value*="Create"]');
    if (button) button.click();
''')
time.sleep(4)

# Extraer token
print("\n🔑 Extrayendo token generado...")

token = page.run_js('''
    (() => {
        // Buscar en inputs
        const inputs = document.querySelectorAll('input[readonly]');
        for (let input of inputs) {
            if (input.value && input.value.startsWith('glpat-')) {
                return input.value;
            }
        }
        
        // Buscar en code
        const codes = document.querySelectorAll('code');
        for (let code of codes) {
            if (code.textContent.startsWith('glpat-')) {
                return code.textContent.trim();
            }
        }
        
        return null;
    })()
''')

if token:
    print(f"✅ TOKEN: {token[:30]}...{token[-10:]}\n")
    
    with open('GitLabHunt/token.txt', 'w') as f:
        f.write(token)
    
    print("💾 Guardado en: GitLabHunt/token.txt\n")
else:
    print("⚠️ No se pudo extraer")
    page.get_screenshot(path='GitLabHunt/after_token_create.png')
    
    print("\n🔍 Busca el token en la pantalla")
    token = input("Pégalo aquí (glpat-...): ").strip()

if not token:
    print("\n❌ Sin token, cancelando...\n")
    exit(1)

# Obtener Project ID
print("\n" + "="*70)
print("📋 OBTENIENDO PROJECT ID")
print("="*70)

page.get('https://gitlab.com/mrnoboddy/ramedivenus-project/-/edit')
time.sleep(3)

project_id = page.run_js('''
    (() => {
        if (window.gon && window.gon.current_project_id) {
            return window.gon.current_project_id.toString();
        }
        
        const text = document.body.innerText;
        const match = text.match(/Project ID[:\\s]+(\\d+)/i);
        return match ? match[1] : null;
    })()
''')

if project_id:
    print(f"\n✅ Project ID: {project_id}\n")
else:
    print("\n⚠️ No encontrado")
    project_id = input("Ingresa Project ID: ").strip()

# Configurar scripts
print("="*70)
print("🔧 CONFIGURANDO SCRIPTS")
print("="*70)

scripts = ['GitLabHunt/gitlab_ssrf_tester.py', 'GitLabHunt/gitlab_upload_tester.py']

for script in scripts:
    try:
        with open(script, 'r', encoding='utf-8') as f:
            content = f.read()
        
        content = re.sub(r'token = None.*', f'token = "{token}"', content)
        content = re.sub(r'project_id = None.*', f'project_id = "{project_id}"', content)
        
        with open(script, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ {script}")
    except Exception as e:
        print(f"❌ {script}: {e}")

# Guardar credenciales
with open('GitLabHunt/credentials.txt', 'w') as f:
    f.write(f"PROJECT_ID={project_id}\nTOKEN={token}\n")

print("\n" + "="*70)
print("✅ COMPLETADO!")
print("="*70)
print(f"\nProject ID: {project_id}")
print(f"Token: {token[:30]}...{token[-10:]}")
print("\n🚀 Ejecuta:")
print("   python GitLabHunt\\gitlab_ssrf_tester.py\n")

input("Presiona ENTER para cerrar...")
