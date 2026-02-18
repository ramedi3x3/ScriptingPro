"""
🤖 GITLAB SETUP AUTOMÁTICO
Completa el setup del proyecto y obtiene las credenciales
"""
import sys, io, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from DrissionPage import ChromiumPage

def banner():
    print("="*70)
    print("🤖 GITLAB SETUP AUTOMÁTICO")
    print("="*70)
    print("Tomando control del navegador...\n")

def complete_project_creation(page):
    """Completar la creación del proyecto"""
    print("[1/5] Completando creación del proyecto...")
    print("="*70)
    
    current_url = page.url
    print(f"URL actual: {current_url}\n")
    
    # Si estamos en la página de nuevo proyecto
    if 'projects/new' in current_url or 'new' in current_url:
        print("✅ Estamos en la página de creación de proyecto\n")
        
        # Verificar que el nombre esté puesto
        project_name = page.ele('@id=project_name', timeout=2)
        if project_name:
            name_value = project_name.attr('value') or ''
            print(f"📝 Nombre del proyecto: '{name_value}'")
            
            if not name_value or len(name_value) < 3:
                print("   Escribiendo nombre...")
                project_name.input('SSRF-Test-Project')
                time.sleep(0.5)
        
        # Buscar y marcar como Private
        print("\n🔒 Configurando visibilidad como Private...")
        
        # Buscar radio button de Private
        private_radio = page.ele('@value=private', timeout=2)
        if private_radio:
            private_radio.click()
            print("   ✅ Marcado como Private")
            time.sleep(0.5)
        
        # Buscar botón de Create project
        print("\n🚀 Buscando botón 'Create project'...")
        
        create_buttons = page.eles('tag:button')
        for btn in create_buttons:
            text = (btn.text or '').lower()
            if 'create' in text and 'project' in text:
                print(f"   Encontrado: '{btn.text}'")
                print("   Haciendo click...")
                btn.click()
                time.sleep(3)
                break
        
        # Esperar a que se cree
        print("\n⏳ Esperando que el proyecto se cree...")
        time.sleep(5)
        
        new_url = page.url
        print(f"✅ Nueva URL: {new_url}\n")
        
        return new_url
    else:
        print("⚠️ No estamos en la página de creación")
        print(f"   URL: {current_url}\n")
        return current_url

def get_project_id(page):
    """Obtener el Project ID"""
    print("[2/5] Obteniendo Project ID...")
    print("="*70)
    
    current_url = page.url
    
    # Si estamos en la página del proyecto
    if 'gitlab.com' in current_url and '/projects/' not in current_url:
        print("\n📋 Navegando a Settings → General...")
        
        # Buscar link de Settings
        settings_link = page.ele('text:Settings', timeout=3)
        if settings_link:
            settings_link.click()
            time.sleep(2)
        else:
            # Intentar navegar directamente
            # URL formato: https://gitlab.com/username/project/-/settings/general
            project_path = current_url.replace('https://gitlab.com/', '')
            settings_url = f"https://gitlab.com/{project_path}/-/edit"
            print(f"   Navegando a: {settings_url}")
            page.get(settings_url)
            time.sleep(3)
    
    # Buscar el Project ID en la página
    print("\n🔍 Buscando Project ID en la página...")
    
    # Ejecutar JS para encontrar el Project ID
    project_id = page.run_js('''
        (() => {
            // Buscar en el texto de la página
            const text = document.body.innerText;
            const match = text.match(/Project ID[:\\s]+(\\d+)/i);
            if (match) return match[1];
            
            // Buscar en elementos específicos
            const elements = document.querySelectorAll('[data-project-id], [data-qa-selector*="project"]');
            for (let el of elements) {
                const id = el.getAttribute('data-project-id');
                if (id && /^\\d+$/.test(id)) return id;
            }
            
            return null;
        })()
    ''')
    
    if project_id:
        print(f"✅ Project ID: {project_id}\n")
        return project_id
    else:
        print("⚠️ No se pudo encontrar automáticamente")
        print("   Revisando página manualmente...\n")
        
        # Screenshot para debug
        page.get_screenshot(path='GitLabHunt/project_page.png')
        print("   📸 Screenshot guardado: GitLabHunt/project_page.png\n")
        
        return None

def create_access_token(page):
    """Crear Personal Access Token"""
    print("[3/5] Creando Personal Access Token...")
    print("="*70)
    
    # Navegar a la página de tokens
    token_url = 'https://gitlab.com/-/profile/personal_access_tokens'
    print(f"\n📋 Navegando a: {token_url}")
    page.get(token_url)
    time.sleep(3)
    
    print("\n📝 Llenando formulario de token...")
    
    # Rellenar nombre del token
    token_name_input = page.ele('@id=personal_access_token_name', timeout=3)
    if token_name_input:
        token_name_input.input('bug-bounty-testing')
        print("   ✅ Token name: bug-bounty-testing")
        time.sleep(0.5)
    
    # Marcar scope 'api'
    api_checkbox = page.ele('@id=personal_access_token_scopes_api', timeout=3)
    if api_checkbox:
        if not api_checkbox.attr('checked'):
            api_checkbox.click()
            print("   ✅ Scope 'api' marcado")
            time.sleep(0.5)
    
    # Buscar botón Create
    print("\n🚀 Creando token...")
    create_btn = page.ele('text:Create personal access token', timeout=3)
    if create_btn:
        create_btn.click()
        time.sleep(3)
        print("   ✅ Token creation submitted")
    
    # Extraer el token generado
    print("\n🔑 Extrayendo token...")
    
    # El token aparece en un input de solo lectura
    token = page.run_js('''
        (() => {
            // Buscar el input con el token
            const tokenInput = document.querySelector('[data-qa-selector="created_personal_access_token"], [id*="new_token"], [class*="new-token"]');
            if (tokenInput) return tokenInput.value;
            
            // Buscar en código
            const code = document.querySelector('code');
            if (code && code.textContent.startsWith('glpat-')) {
                return code.textContent;
            }
            
            return null;
        })()
    ''')
    
    if token:
        print(f"✅ Token: {token[:15]}...{token[-5:]}\n")
        print(f"   (Token completo guardado en archivo)\n")
        
        # Guardar token completo
        with open('GitLabHunt/gitlab_token.txt', 'w') as f:
            f.write(token)
        
        return token
    else:
        print("⚠️ No se pudo extraer automáticamente")
        print("   Por favor, copia el token manualmente\n")
        
        # Screenshot
        page.get_screenshot(path='GitLabHunt/token_page.png')
        print("   📸 Screenshot: GitLabHunt/token_page.png\n")
        
        return None

def configure_scripts(project_id, token):
    """Configurar scripts con las credenciales"""
    print("[4/5] Configurando scripts...")
    print("="*70)
    
    if not project_id or not token:
        print("\n⚠️ Faltan credenciales, configuración manual requerida\n")
        return False
    
    scripts = [
        'GitLabHunt/gitlab_ssrf_tester.py',
        'GitLabHunt/gitlab_upload_tester.py'
    ]
    
    for script_path in scripts:
        try:
            print(f"\n📝 Configurando: {script_path}")
            
            # Leer script
            with open(script_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Reemplazar credenciales
            content = re.sub(
                r'token = None\s*#.*',
                f'token = "{token}"  # Auto-configured',
                content
            )
            content = re.sub(
                r'project_id = None\s*#.*',
                f'project_id = "{project_id}"  # Auto-configured',
                content
            )
            
            # Guardar
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"   ✅ Configurado")
            
        except Exception as e:
            print(f"   ⚠️ Error: {e}")
    
    print("\n✅ Scripts configurados con credenciales\n")
    return True

def run_tests():
    """Ejecutar los tests"""
    print("[5/5] Ejecutando tests...")
    print("="*70)
    
    print("\n🔥 Lanzando SSRF Tester...\n")
    print("="*50)
    
    import subprocess
    
    # Ejecutar SSRF tester
    result = subprocess.run(
        ['python', 'GitLabHunt/gitlab_ssrf_tester.py'],
        capture_output=True,
        text=True,
        timeout=30
    )
    
    print(result.stdout)
    if result.stderr:
        print("Errors:", result.stderr)
    
    print("\n" + "="*50)
    print("📁 Lanzando Upload Tester...\n")
    print("="*50)
    
    # Ejecutar upload tester
    result2 = subprocess.run(
        ['python', 'GitLabHunt/gitlab_upload_tester.py'],
        capture_output=True,
        text=True,
        timeout=30
    )
    
    print(result2.stdout)
    if result2.stderr:
        print("Errors:", result2.stderr)

def main():
    banner()
    
    # Conectar a Brave
    print("🌐 Conectando a Brave...")
    page = ChromiumPage()
    print("✅ Conectado\n")
    
    # Step 1: Completar creación del proyecto
    project_url = complete_project_creation(page)
    
    # Step 2: Obtener Project ID
    project_id = get_project_id(page)
    
    # Step 3: Crear token
    token = create_access_token(page)
    
    # Step 4: Configurar scripts
    if project_id and token:
        configure_scripts(project_id, token)
        
        print("\n" + "="*70)
        print("✅ SETUP COMPLETO!")
        print("="*70)
        print(f"\n📊 Resumen:")
        print(f"   Project ID: {project_id}")
        print(f"   Token: {token[:15]}...{token[-5:]}")
        print(f"   Scripts: Configurados\n")
        
        # Step 5: Ejecutar tests
        proceed = input("¿Ejecutar tests ahora? (s/n): ").strip().lower()
        if proceed == 's':
            run_tests()
    else:
        print("\n" + "="*70)
        print("⚠️ SETUP PARCIAL")
        print("="*70)
        
        if not project_id:
            print("\n❌ Falta Project ID")
            print("   → Ve a Settings → General y cópialo manualmente")
        
        if not token:
            print("\n❌ Falta Token")
            print("   → Copia el token de la página\n")
    
    print("\n⏳ Navegador permanece abierto...")
    input("Presiona ENTER para cerrar...")

if __name__ == "__main__":
    main()
