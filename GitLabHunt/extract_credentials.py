"""
🔧 EXTRACTOR MANUAL DE CREDENCIALES
Lee el Project ID y Token desde la página de GitLab
"""
import sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from DrissionPage import ChromiumPage

def extract_credentials():
    print("="*70)
    print("🔧 EXTRACTOR DE CREDENCIALES GITLAB")
    print("="*70)
    
    # Conectar a Brave
    print("\n🌐 Conectando a Brave...")
    page = ChromiumPage()
    print("✅ Conectado\n")
    
    current_url = page.url
    print(f"URL actual: {current_url}\n")
    
    # OPCIÓN 1: Si estamos en la página del proyecto
    if 'ramedivenus-project' in current_url:
        print("📋 [PASO 1] Navegando a Settings...")
        
        # Intentar ir a settings
        project_url = current_url.split('/-/')[0] if '/-/' in current_url else current_url
        settings_url = f"{project_url}/-/edit"
        
        print(f"   {settings_url}")
        page.get(settings_url)
        time.sleep(3)
        
        # Buscar Project ID en toda la página
        print("\n🔍 Buscando Project ID...")
        
        # Método 1: Buscar en el HTML
        page_text = page.html
        
        import re
        # Buscar "Project ID: numero" o similar
        patterns = [
            r'Project ID[:\s]*(\d+)',
            r'project[_-]id["\']?[:\s]*["\']?(\d+)',
            r'data-project-id["\']?[:\s]*["\']?(\d+)'
        ]
        
        project_id = None
        for pattern in patterns:
            match = re.search(pattern, page_text, re.IGNORECASE)
            if match:
                project_id = match.group(1)
                break
        
        # Método 2: Via Javascript
        if not project_id:
            project_id = page.run_js('''
                (() => {
                    // Buscar en gon (variable global de GitLab)
                    if (window.gon && window.gon.current_project_id) {
                        return window.gon.current_project_id.toString();
                    }
                    
                    // Buscar en el DOM
                    const bodyText = document.body.innerText;
                    const match = bodyText.match(/Project ID[:\\s]+(\\d+)/i);
                    return match ? match[1] : null;
                })()
            ''')
        
        if project_id:
            print(f"✅ Project ID encontrado: {project_id}\n")
        else:
            print("⚠️ No encontrado automáticamente")
            print("   Mira la pantalla y búscalo manualmente\n")
            
            # Screenshot
            page.get_screenshot(path='GitLabHunt/settings_page.png')
            print("   📸 Screenshot: GitLabHunt/settings_page.png\n")
    
    # OPCIÓN 2: Ir a la página de tokens
    print("📋 [PASO 2] Navegando a Personal Access Tokens...")
    page.get('https://gitlab.com/-/profile/personal_access_tokens')
    time.sleep(3)
    
    print("\n🔍 Buscando token recién creado...")
    
    # Buscar el token en la página
    token = page.run_js('''
        (() => {
            // Buscar input con el token nuevo
            const inputs = document.querySelectorAll('input[readonly], code, pre');
            for (let el of inputs) {
                const value = el.value || el.textContent || '';
                if (value.startsWith('glpat-')) {
                    return value;
                }
            }
            
            // Buscar token en alerts/notifications
            const alerts = document.querySelectorAll('[class*="alert"], [class*="flash"]');
            for (let alert of alerts) {
                const text = alert.textContent;
                const match = text.match(/(glpat-[A-Za-z0-9_-]+)/);
                if (match) return match[1];
            }
            
            return null;
        })()
    ''')
    
    if token:
        print(f"✅ Token encontrado: {token[:20]}...{token[-8:]}\n")
    else:
        print("⚠️ Token no encontrado")
        print("   ¿Ya existe un token creado 'bug-bounty-testing'?\n")
        
        # Verificar si el token ya fue creado antes
        print("📝 Buscando tokens existentes...")
        existing_tokens = page.run_js('''
            (() => {
                const tokens = [];
                const rows = document.querySelectorAll('tr, [class*="token"]');
                rows.forEach(row => {
                    if (row.textContent.includes('bug-bounty-testing')) {
                        tokens.push('bug-bounty-testing (ya existe)');
                    }
                });
                return tokens;
            })()
        ''')
        
        if existing_tokens:
            print(f"   ℹ️  Token 'bug-bounty-testing' ya existe")
            print("   → Necesitas crear uno NUEVO o revocar el anterior\n")
            print("💡 OPCIÓN A: Crear nuevo token")
            print("   1. Scroll down")
            print("   2. Nombre: 'bug-bounty-testing-2'")
            print("   3. Scope: api")
            print("   4. Create personal access token")
            print("   5. COPIA el token que aparece\n")
        else:
            print("   📸 Tomando screenshot...")
            page.get_screenshot(path='GitLabHunt/token_page_full.png')
            print("   Screenshot: GitLabHunt/token_page_full.png\n")
    
    # RESUMEN
    print("="*70)
    print("📊 RESUMEN DE EXTRACCIÓN")
    print("="*70)
    
    if project_id and token:
        print(f"\n✅ TODO EXTRAÍDO:")
        print(f"   Project ID: {project_id}")
        print(f"   Token: {token[:20]}...{token[-8:]}\n")
        
        # Guardar
        with open('GitLabHunt/credentials.txt', 'w') as f:
            f.write(f"PROJECT_ID={project_id}\n")
            f.write(f"TOKEN={token}\n")
        
        print("💾 Guardado en: GitLabHunt/credentials.txt\n")
        
        return project_id, token
        
    elif project_id:
        print(f"\n⚠️ PARCIAL:")
        print(f"   Project ID: {project_id}")
        print(f"   Token: FALTA (cópialo manualmente)\n")
        
        manual_token = input("Pega el token aquí (glpat-...): ").strip()
        
        if manual_token.startswith('glpat-'):
            print("\n✅ Token recibido!")
            
            with open('GitLabHunt/credentials.txt', 'w') as f:
                f.write(f"PROJECT_ID={project_id}\n")
                f.write(f"TOKEN={manual_token}\n")
            
            return project_id, manual_token
        
    else:
        print("\n⚠️ EXTRACCIÓN MANUAL REQUERIDA")
        print("\n   Project ID: Cópialo de Settings → General")
        print("   Token: Cópialo de la página de tokens\n")
        
        manual_id = input("Project ID: ").strip()
        manual_token = input("Token (glpat-...): ").strip()
        
        if manual_id and manual_token:
            with open('GitLabHunt/credentials.txt', 'w') as f:
                f.write(f"PROJECT_ID={manual_id}\n")
                f.write(f"TOKEN={manual_token}\n")
            
            return manual_id, manual_token
    
    return None, None

if __name__ == "__main__":
    project_id, token = extract_credentials()
    
    if project_id and token:
        print("\n" + "="*70)
        print("✅ CREDENCIALES OBTENIDAS")
        print("="*70)
        print(f"\nProject ID: {project_id}")
        print(f"Token: {token[:20]}...{token[-8:]}\n")
        
        print("🔧 Ahora ejecuta:")
        print("   python GitLabHunt\\configure_tools.py\n")
    else:
        print("\n❌ No se pudieron obtener credenciales completas\n")
