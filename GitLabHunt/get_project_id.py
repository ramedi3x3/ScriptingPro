"""
🔍 EXTRACTOR AUTOMÁTICO DE PROJECT ID
Lee el Project ID desde la página actual de GitLab
"""
import sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from DrissionPage import ChromiumPage

print("="*70)
print("🔍 EXTRACTOR DE PROJECT ID")
print("="*70)

# Conectar a Brave
print("\n🌐 Conectando a Brave...")
page = ChromiumPage()
print("✅ Conectado\n")

current_url = page.url
print(f"📍 URL actual: {current_url}\n")

# Ir a Settings → General
print("⚙️  Navegando a Settings → General...")

# Si estamos en la página del proyecto, ir a settings
if 'ramedivenus-project' in current_url:
    settings_url = 'https://gitlab.com/mrnoboddy/ramedivenus-project/-/edit'
    print(f"   {settings_url}\n")
    page.get(settings_url)
    time.sleep(3)
else:
    print("⚠️ No estás en la página del proyecto")
    print("   Navegando manualmente...\n")
    page.get('https://gitlab.com/mrnoboddy/ramedivenus-project/-/edit')
    time.sleep(3)

# Buscar Project ID
print("🔍 Buscando Project ID en la página...\n")

project_id = page.run_js('''
    (() => {
        // Método 1: Variable global gon
        if (window.gon && window.gon.current_project_id) {
            return String(window.gon.current_project_id);
        }
        
        // Método 2: Buscar en el HTML
        const bodyText = document.body.innerText;
        
        // Buscar "Project ID: numero"
        const patterns = [
            /Project ID[:\\s]+(\\d+)/i,
            /ID[:\\s]+(\\d{5,})/
        ];
        
        for (let pattern of patterns) {
            const match = bodyText.match(pattern);
            if (match && match[1]) {
                return match[1];
            }
        }
        
        // Método 3: Buscar en elementos con data-project-id
        const projectElements = document.querySelectorAll('[data-project-id]');
        for (let el of projectElements) {
            const id = el.getAttribute('data-project-id');
            if (id && /^\\d+$/.test(id)) {
                return id;
            }
        }
        
        return null;
    })()
''')

if project_id:
    print(f"✅ PROJECT ID ENCONTRADO: {project_id}\n")
    
    # Guardar
    with open('GitLabHunt/project_id.txt', 'w') as f:
        f.write(project_id)
    
    print(f"💾 Guardado en: GitLabHunt/project_id.txt\n")
    print(f"📋 Project ID: {project_id}\n")
    
else:
    print("⚠️ No se pudo extraer automáticamente\n")
    print("Mira la pantalla y búscalo manualmente")
    print("(Debería decir 'Project ID' seguido de un número)\n")
    
    project_id = input("Ingresa el Project ID: ").strip()

print("="*70)
print(f"✅ Project ID: {project_id}")
print("="*70)

print(f"\n📋 Pega este número en la terminal del otro script:")
print(f"   {project_id}\n")

input("Presiona ENTER para cerrar...")
