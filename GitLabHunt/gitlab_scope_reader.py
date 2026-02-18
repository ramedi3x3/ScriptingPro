"""
🦊 GITLAB SCOPE READER
Lee automáticamente el scope del programa de GitLab en HackerOne
"""
import sys, io, time, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from DrissionPage import ChromiumPage

print("="*70)
print("🦊 GITLAB BUG BOUNTY - SCOPE READER")
print("="*70)

# Conectar a Brave
print("\n[1/4] Conectando a Brave...")
page = ChromiumPage()
print("✅ Conectado\n")

# Navegar a GitLab program
print("[2/4] Navegando a HackerOne/GitLab...")
page.get('https://hackerone.com/gitlab')
time.sleep(3)

print(f"✅ {page.title}\n")

# Screenshot
page.get_screenshot(path='gitlab_hackerone.png')
print("📸 Screenshot: gitlab_hackeone.png\n")

# Extraer información del programa
print("="*70)
print("EXTRAYENDO INFORMACIÓN DEL PROGRAMA")
print("="*70)

# Scroll para cargar todo
print("\n[3/4] Scrolling para cargar contenido...")
for i in range(5):
    page.run_js(f'window.scrollBy(0, {300})')
    time.sleep(0.5)

time.sleep(2)

# Extraer bounty range
print("\n[4/4] Extrayendo datos del programa...\n")

program_data = page.run_js('''
    (() => {
        const data = {
            title: document.title,
            url: window.location.href,
            bounty_range: '',
            response_time: '',
            resolved_reports: '',
            scope_items: [],
            out_of_scope: []
        };
        
        // Buscar bounty range
        document.querySelectorAll('[class*="bounty"], [class*="reward"]').forEach(el => {
            const text = el.textContent;
            if (text.includes('$') && !data.bounty_range) {
                data.bounty_range = text.trim();
            }
        });
        
        // Buscar estadísticas
        document.querySelectorAll('[class*="statistic"], [class*="metric"]').forEach(el => {
            const text = el.textContent;
            if (text.includes('response')) {
                data.response_time = text.trim();
            }
            if (text.includes('resolved') || text.includes('reports')) {
                data.resolved_reports = text.trim();
            }
        });
        
        // Buscar scope
        document.querySelectorAll('table tr, [class*="scope"] li, [class*="asset"]').forEach(el => {
            const text = el.textContent.trim();
            
            // URLs y dominios
            if (text.includes('gitlab.com') || text.includes('*.') || text.includes('http')) {
                if (!data.scope_items.includes(text) && text.length < 200) {
                    data.scope_items.push(text);
                }
            }
        });
        
        return data;
    })()
''')

if program_data:
    print("📊 INFORMACIÓN DEL PROGRAMA:")
    print(f"\n   Bounty Range: {program_data.get('bounty_range', 'N/A')}")
    print(f"   Response Time: {program_data.get('response_time', 'N/A')}")
    print(f"   Resolved Reports: {program_data.get('resolved_reports', 'N/A')}")
    
    if program_data.get('scope_items'):
        print(f"\n   🎯 SCOPE ({len(program_data['scope_items'])} items encontrados):")
        for item in program_data['scope_items'][:20]:
            if 'gitlab.com' in item or item.startswith('http') or item.startswith('*.'):
                print(f"      ✅ {item}")
    
    # Guardar
    with open('GitLabHunt/gitlab_scope.json', 'w', encoding='utf-8') as f:
        json.dump(program_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 Guardado: GitLabHunt/gitlab_scope.json")

# Buscar el botón/link de Policy
print("\n" + "="*70)
print("BUSCANDO POLÍTICA Y REGLAS")
print("="*70)

policy_links = page.run_js('''
    (() => {
        const links = [];
        document.querySelectorAll('a').forEach(a => {
            const text = (a.textContent || '').toLowerCase();
            if (text.includes('policy') || text.includes('scope') || text.includes('rules')) {
                links.push({
                    text: a.textContent.trim(),
                    href: a.href
                });
            }
        });
        return links;
    })()
''')

if policy_links:
    print(f"\n📋 {len(policy_links)} links de política encontrados:")
    for link in policy_links[:5]:
        print(f"   → {link['text']}")
        print(f"     {link['href']}")

print("\n" + "="*70)
print("✅ SCOPE CAPTURADO")
print("="*70)

print("""
🎯 INFORMACIÓN CLAVE PARA RECORDAR:

✅ SIEMPRE en scope:
   - gitlab.com
   - *.gitlab.com
   - GitLab self-hosted instances (tu propia instalación)

❌ USUALMENTE fuera de scope:
   - about.gitlab.com (marketing)
   - Instancias de clientes (sin permiso)
   - DoS/spam
   - Social engineering

🚨 REGLA DE ORO:
   Si no estás 100% seguro que algo está en scope,
   PREGUNTA en HackerOne antes de testear.
   
   Nosotros solo rompemos muros que sabemos que podemos romper.
""")

print("\n⏳ Navegador permanece abierto en GitLab program...")
print("   Revisa visualmente el scope antes de continuar\n")

input("Presiona ENTER cuando hayas confirmado el scope...")
