"""
🎯 ANDURIL INDUSTRIES - RECONOCIMIENTO INICIAL
HackerOne Bug Bounty - $50 a $25,000
0 Reportes = Máxima Oportunidad
"""
import sys, io, time, json, os, subprocess, re
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
except:
    print("DrissionPage missing"); sys.exit(1)

log_file = 'anduril_recon.log'
findings_file = 'anduril_findings.json'
screenshot_dir = 'anduril_screens'
findings = []
screenshot_count = 0

os.makedirs(screenshot_dir, exist_ok=True)
open(log_file, 'w').close()

def log(msg):
    line = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"
    print(line)
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(line + '\n')

def screenshot(page, desc):
    global screenshot_count
    screenshot_count += 1
    filename = f"{screenshot_count:03d}_{desc}.png"
    filepath = os.path.join(screenshot_dir, filename)
    try:
        page.get_screenshot(path=filepath)
        log(f"  📸 {filename}")
    except: pass

def finding(ftype, severity, detail, evidence=''):
    findings.append({
        'type': ftype, 'severity': severity, 'detail': detail,
        'evidence': evidence, 'timestamp': datetime.now().isoformat()
    })
    log(f"  🎯 [{severity}] {ftype}: {detail}")

def connect():
    if 'brave.exe' not in subprocess.run(['tasklist'], capture_output=True, text=True).stdout:
        return None
    co = ChromiumOptions()
    co.set_browser_path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")
    return ChromiumPage(addr_or_opts=co)

log("="*70)
log("🎯 ANDURIL INDUSTRIES - RECONOCIMIENTO")
log("="*70)
log("Target: Empresa de tecnología de defensa")
log("Bounties: $50 - $25,000")
log("Reportes: 0 (VENTANA DE OPORTUNIDAD)")
log("="*70)

page = connect()
if not page:
    log("ERROR: Brave not found"); sys.exit(1)

log("✅ Conectado a Brave\n")

# PASO 1: Leer programa en HackerOne
log("[1] Leyendo política del programa en HackerOne...")
page.get('https://hackerone.com/anduril_industries', timeout=15)
time.sleep(3)
screenshot(page, "hackerone_program")

# Extraer información del programa
program_info = page.run_js('''
    (function() {
        var info = {
            scope: [],
            outOfScope: [],
            bounties: {}
        };
        
        // Intentar extraer scope
        var scopeSection = document.querySelector('[data-testid="scope"]');
        if (scopeSection) {
            var items = scopeSection.querySelectorAll('li, div');
            for (var i = 0; i < Math.min(items.length, 10); i++) {
                var text = items[i].textContent.trim();
                if (text.length > 0 && text.length < 100) {
                    info.scope.push(text);
                }
            }
        }
        
        return info;
    })()
''')

if program_info:
    log(f"\n  Program Info Extracted:")
    if program_info.get('scope'):
        log(f"  Scope items: {len(program_info['scope'])}")
        for item in program_info['scope'][:5]:
            log(f"    - {item[:60]}")
    
    finding('PROGRAM_INFO', 'INFO', f'Scope: {len(program_info.get("scope", []))} items', json.dumps(program_info))

# PASO 2: Buscar dominio principal
log("\n[2] Identificando dominio principal...")

# Buscar anduril.com
log("  Navegando a anduril.com...")
page.get('https://www.anduril.com', timeout=15)
time.sleep(3)
screenshot(page, "anduril_homepage")

# Analizar la página principal
main_analysis = page.run_js('''
    (function() {
        return {
            title: document.title,
            url: window.location.href,
            hasLogin: document.querySelector('a[href*="login"], button[class*="login"]') ? true : false,
            links: Array.from(document.querySelectorAll('a')).slice(0, 30).map(a => a.href).filter(h => h && h.includes('anduril'))
        };
    })()
''')

if main_analysis:
    log(f"\n  Homepage Analysis:")
    log(f"  Title: {main_analysis.get('title')}")
    log(f"  Has Login: {main_analysis.get('hasLogin')}")
    log(f"  Links found: {len(main_analysis.get('links', []))}")
    
    # Extraer subdominios de los links
    subdomains = set()
    for link in main_analysis.get('links', []):
        match = re.search(r'https?://([a-z0-9.-]+\.anduril\.com)', link)
        if match:
            subdomains.add(match.group(1))
    
    if subdomains:
        log(f"\n  Subdominios encontrados en links:")
        for sub in list(subdomains)[:10]:
            log(f"    - {sub}")
            finding('SUBDOMAIN', 'INFO', f'Found: {sub}', link)

# PASO 3: Buscar portal de login
log("\n[3] Buscando portal de autenticación...")

login_urls = [
    'https://portal.anduril.com',
    'https://app.anduril.com',
    'https://login.anduril.com',
    'https://auth.anduril.com',
]

for login_url in login_urls:
    log(f"\n  Probando: {login_url}")
    
    try:
        page.get(login_url, timeout=10)
        time.sleep(2)
        
        current_url = page.url
        title = page.run_js('document.title')
        
        log(f"    URL resultante: {current_url}")
        log(f"    Title: {title}")
        
        # Verificar si hay login form
        has_login = page.run_js('''
            (function() {
                var hasEmail = document.querySelector('input[type="email"], input[name*="email"], input[name*="user"]');
                var hasPass = document.querySelector('input[type="password"]');
                return hasEmail && hasPass;
            })()
        ''')
        
        if has_login:
            log(f"    ✅ LOGIN FORM ENCONTRADO!")
            screenshot(page, f"login_{login_url.split('//')[1].split('.')[0]}")
            finding('LOGIN_FORM', 'INFO', f'Login form en {login_url}', current_url)
            
            # Guardar este URL para testing
            break
    
    except Exception as e:
        log(f"    ❌ No accesible: {str(e)[:50]}")

# PASO 4: Tech Stack Detection
log("\n[4] Detectando tech stack...")

tech_info = page.run_js('''
    (function() {
        var tech = {
            frameworks: [],
            libraries: [],
            headers: {}
        };
        
        // Detectar frameworks comunes
        if (window.React) tech.frameworks.push('React');
        if (window.Angular) tech.frameworks.push('Angular');
        if (window.Vue) tech.frameworks.push('Vue');
        
        // Detectar librerías
        if (window.jQuery) tech.libraries.push('jQuery');
        if (window.axios) tech.libraries.push('Axios');
        
        return tech;
    })()
''')

if tech_info:
    log(f"  Tech Stack:")
    if tech_info.get('frameworks'):
        log(f"    Frameworks: {', '.join(tech_info['frameworks'])}")
    if tech_info.get('libraries'):
        log(f"    Libraries: {', '.join(tech_info['libraries'])}")
    
    finding('TECH_STACK', 'INFO', 'Tech stack identified', json.dumps(tech_info))

# REPORTE
log("\n" + "="*70)
log("📊 RECONOCIMIENTO COMPLETADO")
log("="*70)
log(f"\nFindings: {len(findings)}")
log(f"Screenshots: {screenshot_count}")

if findings:
    log("\n📋 HALLAZGOS:")
    for i, f in enumerate(findings, 1):
        log(f"\n  #{i}: [{f['severity']}] {f['type']}")
        log(f"      {f['detail']}")
    
    with open(findings_file, 'w') as ff:
        json.dump(findings, ff, indent=2)
    
    log(f"\n💾 SAVED: {findings_file}")

log(f"\n📸 Screenshots: {screenshot_dir}/")
log(f"💾 Log: {log_file}")
log("\n✅ PRÓXIMO PASO: Ejecutar testing de vulnerabilidades")
log("="*70)
