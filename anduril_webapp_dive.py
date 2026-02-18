"""
🌐 ANDURIL - WEBAPP DEEP DIVE (FASE 3)
Análisis profundo siguiendo metodología profesional
Objetivo: Encontrar punto de entrada para cadenas de ataque
"""
import sys, io, time, json, os, subprocess
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
except:
    print("DrissionPage missing"); sys.exit(1)

log_file = 'anduril_webapp_dive.log'
findings_file = 'anduril_webapp_findings.json'
screenshot_dir = 'anduril_webapp_screens'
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

def finding(ftype, detail, data=''):
    findings.append({
        'type': ftype, 'detail': detail, 'data': data,
        'timestamp': datetime.now().isoformat()
    })
    log(f"  ✅ FINDING: {ftype} - {detail}")

def connect():
    if 'brave.exe' not in subprocess.run(['tasklist'], capture_output=True, text=True).stdout:
        return None
    co = ChromiumOptions()
    co.set_browser_path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")
    return ChromiumPage(addr_or_opts=co)

log("="*70)
log("🌐 ANDURIL - WEBAPP DEEP DIVE")
log("="*70)
log("Metodología: 5 Fases Profesionales (Fase 3 - Ataques Coordinados)")
log("Objetivo: Encontrar punto de entrada para cadenas")
log("="*70 + "\n")

page = connect()
if not page:
    log("ERROR: Brave not found"); sys.exit(1)

log("✅ Connected to Brave\n")

# PASO 1: JavaScript Bundle Analysis
log("[1] ANALIZANDO JAVASCRIPT BUNDLES")
log("-"*70)

page.get('https://www.anduril.com', timeout=15)
time.sleep(3)
screenshot(page, "homepage")

# Extraer todos los scripts
scripts = page.run_js('''
    (function() {
        var s = document.querySelectorAll('script[src]');
        var result = [];
        for (var i = 0; i < s.length; i++) {
            result.push(s[i].src);
        }
        return result;
    })()
''')

if scripts:
    log(f"\n  Scripts encontrados: {len(scripts)}")
    
    for i, script in enumerate(scripts[:10], 1):
        log(f"    {i}. {script[:80]}")
        
        # Buscar keywords críticos en URL del script
        keywords = ['api', 'auth', 'login', 'graphql', 'rest', 'admin']
        for kw in keywords:
            if kw in script.lower():
                finding('JS_BUNDLE', f'Script contiene: {kw}', script)
                log(f"       🎯 KEYWORD: {kw}")

# PASO 2: Network Traffic Interception
log("\n[2] INTERCEPTANDO NETWORK TRAFFIC")
log("-"*70)

log("  Navegando por sitio para generar traffic...")

# Navegar por varias secciones
sections = [
    'https://www.anduril.com/about',
    'https://www.anduril.com/products', 
    'https://www.anduril.com/careers'
]

api_calls = []

for section in sections:
    try:
        log(f"\n  Visitando: {section}")
        page.get(section, timeout=10)
        time.sleep(2)
        
        # Intentar capturar requests de la página
        # (esto es limitado comparado con Burp, pero intentamos)
        
    except Exception as e:
        log(f"    Error: {str(e)[:50]}")

# PASO 3: API Endpoint Discovery
log("\n[3] DESCUBRIENDO API ENDPOINTS")
log("-"*70)

# Buscar en window object por APIs
api_discovery = page.run_js('''
    (function() {
        var apis = [];
        
        // Buscar en window
        if (window.API_URL) apis.push({type: 'window.API_URL', url: window.API_URL});
        if (window.apiUrl) apis.push({type: 'window.apiUrl', url: window.apiUrl});
        if (window.API_ENDPOINT) apis.push({type: 'window.API_ENDPOINT', url: window.API_ENDPOINT});
        
        // Buscar GraphQL
        if (window.GraphQL) apis.push({type: 'GraphQL', found: true});
        if (window.__APOLLO_STATE__) apis.push({type: 'Apollo GraphQL', found: true});
        
        return apis;
    })()
''')

if api_discovery and len(api_discovery) > 0:
    log("  🎯 APIs DESCUBIERTAS:")
    for api in api_discovery:
        log(f"    {api}")
        finding('API_ENDPOINT', f"API found: {api.get('type')}", json.dumps(api))
else:
    log("  No se encontraron APIs obvias en window")

# PASO 4: Buscar endpoints comunes
log("\n[4] PROBANDO ENDPOINTS COMUNES")
log("-"*70)

common_endpoints = [
    '/api',
    '/api/v1',
    '/api/v2',
    '/graphql',
    '/rest',
    '/api/users',
    '/api/auth',
    '/api/login',
]

for endpoint in common_endpoints:
    url = f'https://www.anduril.com{endpoint}'
    log(f"\n  Testing: {endpoint}")
    
    try:
        # Usar fetch para probar
        result = page.run_js(f'''
            (async () => {{
                try {{
                    const resp = await fetch('{url}');
                    return {{
                        status: resp.status,
                        statusText: resp.statusText,
                        accessible: resp.status !== 404
                    }};
                }} catch(e) {{
                    return {{error: e.toString()}};
                }}
            }})()
        ''')
        
        if result and result.get('accessible'):
            log(f"    ✅ STATUS: {result.get('status')}")
            finding('ENDPOINT_FOUND', f'{endpoint} accessible', url)
        else:
            log(f"    404 / Not Found")
    
    except Exception as e:
        pass
    
    time.sleep(0.3)

# PASO 5: Login Form Discovery
log("\n[5] BUSCANDO LOGIN FORMS O AUTH FLOWS")
log("-"*70)

# Buscar en toda la página
login_indicators = page.run_js('''
    (function() {
        var indicators = {
            loginLinks: [],
            signupLinks: [],
            authButtons: []
        };
        
        // Buscar links con palabras clave
        var links = document.querySelectorAll('a');
        for (var i = 0; i < links.length; i++) {
            var text = links[i].textContent.toLowerCase();
            var href = links[i].href;
            
            if (text.includes('login') || text.includes('sign in') || href.includes('login')) {
                indicators.loginLinks.push({text: text.substring(0, 30), href: href});
            }
            if (text.includes('sign up') || text.includes('register')) {
                indicators.signupLinks.push({text: text.substring(0, 30), href: href});
            }
        }
        
        // Buscar botones de auth
        var buttons = document.querySelectorAll('button');
        for (var i = 0; i < buttons.length; i++) {
            var text = buttons[i].textContent.toLowerCase();
            if (text.includes('login') || text.includes('sign')) {
                indicators.authButtons.push(text.substring(0, 30));
            }
        }
        
        return indicators;
    })()
''')

if login_indicators:
    if login_indicators.get('loginLinks'):
        log("\n  🎯 LOGIN LINKS ENCONTRADOS:")
        for link in login_indicators['loginLinks'][:5]:
            log(f"    - {link['text']}: {link['href']}")
            finding('LOGIN_LINK', link['text'], link['href'])
    
    if login_indicators.get('signupLinks'):
        log("\n  📝 SIGNUP LINKS ENCONTRADOS:")
        for link in login_indicators['signupLinks'][:5]:
            log(f"    - {link['text']}: {link['href']}")

# REPORTE
log("\n" + "="*70)
log("📊 WEBAPP DEEP DIVE COMPLETADO")
log("="*70)
log(f"\nFindings: {len(findings)}")
log(f"Screenshots: {screenshot_count}")

if findings:
    log("\n🎯 HALLAZGOS:")
    
    by_type = {}
    for f in findings:
        ftype = f['type']
        if ftype not in by_type:
            by_type[ftype] = []
        by_type[ftype].append(f)
    
    for ftype, items in by_type.items():
        log(f"\n  {ftype}: {len(items)}")
        for item in items[:3]:
            log(f"    - {item['detail'][:60]}")
    
    # Guardar
    with open(findings_file, 'w') as f:
        json.dump(findings, f, indent=2)
    
    log(f"\n💾 SAVED: {findings_file}")

log(f"\n📸 Screenshots: {screenshot_dir}/")
log(f"💾 Log: {log_file}")

log("\n🎯 PRÓXIMO PASO:")
log("  Basado en findings, ejecutar cadenas de ataque planificadas")
log("="*70)
