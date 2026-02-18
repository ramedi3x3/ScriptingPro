"""
🎯 RETO SHODAN LAB - Encontrar Cámara Web Real
Aplicando Metodología Profesional de 5 Fases
"""
import sys, io, time, json, os, subprocess
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
except:
    print("DrissionPage missing"); sys.exit(1)

log_file = 'shodan_lab_challenge.log'
findings_file = 'shodan_lab_findings.json'
screenshot_dir = 'shodan_lab_screens'
cameras_analyzed = []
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
        return filepath
    except: 
        return None

def connect():
    if 'brave.exe' not in subprocess.run(['tasklist'], capture_output=True, text=True).stdout:
        return None
    co = ChromiumOptions()
    co.set_browser_path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")
    return ChromiumPage(addr_or_opts=co)

log("="*70)
log("🎯 SHODAN LAB - CHALLENGE: Encontrar Cámara Real")
log("="*70)
log("Metodología: 5 Fases Profesionales")
log("Objetivo: Identificar y acceder a cámara web REAL")
log("="*70 + "\n")

page = connect()
if not page:
    log("ERROR: Brave not found"); sys.exit(1)

log("✅ Conectado a Brave con sesión activa\n")

# FASE 1: RECONOCIMIENTO
log("="*70)
log("FASE 1: RECONOCIMIENTO")
log("="*70)

# Capturar estado actual
current_url = page.url
log(f"\nURL actual: {current_url}")
screenshot(page, "shodan_lab_initial")

# Analizar página
log("\n[1.1] ANALIZANDO ESTRUCTURA DE LA PÁGINA")
log("-"*70)

page_info = page.run_js('''
    (function() {
        return {
            title: document.title,
            url: window.location.href,
            links: document.querySelectorAll('a').length,
            images: document.querySelectorAll('img').length,
            forms: document.querySelectorAll('form').length,
            iframes: document.querySelectorAll('iframe').length
        };
    })()
''')

if page_info:
    log(f"  Título: {page_info.get('title')}")
    log(f"  Links: {page_info.get('links')}")
    log(f"  Imágenes: {page_info.get('images')}")
    log(f"  Forms: {page_info.get('forms')}")
    log(f"  iFrames: {page_info.get('iframes')}")

# Buscar cámaras
log("\n[1.2] BUSCANDO CÁMARAS EN LA PÁGINA")
log("-"*70)

cameras = page.run_js('''
    (function() {
        var cams = [];
        
        // Buscar por diferentes patrones
        var links = document.querySelectorAll('a');
        for (var i = 0; i < links.length; i++) {
            var link = links[i];
            var text = link.textContent.toLowerCase();
            var href = link.href;
            
            // Detectar si es cámara
            if (text.includes('camera') || text.includes('cam') || 
                text.includes('webcam') || text.includes('cctv') ||
                href.includes('camera') || href.includes('cam')) {
                
                cams.push({
                    index: i,
                    text: link.textContent.trim().substring(0, 50),
                    href: href,
                    className: link.className,
                    id: link.id || ''
                });
            }
        }
        
        // También buscar en cualquier elemento con keywords
        var allElements = document.querySelectorAll('[class*="camera"], [class*="cam"], [id*="camera"]');
        for (var i = 0; i < allElements.length; i++) {
            var elem = allElements[i];
            if (elem.tagName === 'A' || elem.tagName === 'DIV') {
                cams.push({
                    index: -1,
                    text: elem.textContent.trim().substring(0, 50),
                    href: elem.href || '',
                    className: elem.className,
                    id: elem.id || '',
                    tag: elem.tagName
                });
            }
        }
        
        return cams;
    })()
''')

if cameras and len(cameras) > 0:
    log(f"\n  🎥 CÁMARAS ENCONTRADAS: {len(cameras)}")
    
    for i, cam in enumerate(cameras, 1):
        log(f"\n  Cámara #{i}:")
        log(f"    Texto: {cam.get('text')}")
        log(f"    URL: {cam.get('href', 'N/A')[:60]}")
        log(f"    ID: {cam.get('id', 'None')}")
        log(f"    Class: {cam.get('className', 'None')[:40]}")
        
        cameras_analyzed.append(cam)
else:
    log("\n  ℹ️  No se encontraron cámaras con keywords obvias")
    log("  Buscando de otra manera...")

# FASE 2: MODELADO DE AMENAZAS
log("\n" + "="*70)
log("FASE 2: MODELADO - Identificar diferencias Real vs Fake")
log("="*70)

log("\n[2.1] ANALIZANDO PATRONES PARA IDENTIFICAR LA REAL")
log("-"*70)

log("\nBuscando diferencias:")
log("  1. Comportamiento diferente (JavaScript, eventos)")
log("  2. Atributos únicos (IDs, clases especiales)")
log("  3. URLs con patrones reales")
log("  4. Timestamps o datos dinámicos")

# Analizar cada cámara en detalle
for i, cam in enumerate(cameras_analyzed[:10], 1):
    log(f"\n  Analizando Cámara #{i} en detalle...")
    
    # Si tiene URL, intentar obtener más info
    if cam.get('href'):
        # Analizar URL
        url = cam['href']
        log(f"    URL: {url[:80]}")
        
        # Buscar patrones sospechosos
        if 'real' in url.lower():
            log(f"    ⚠️  KEYWORD 'real' en URL!")
        if 'fake' not in url.lower():
            log(f"    ✅ No contiene 'fake'")

# FASE 3: ESTRATEGIA DE ATAQUE
log("\n" + "="*70)
log("FASE 3: ESTRATEGIA DE ATAQUE")
log("="*70)

log("\nEstrategias a probar:")
log("  1. Click en cada cámara y analizar respuesta")
log("  2. Verificar si alguna requiere credenciales (sign de real)")
log("  3. Buscar diferencias en comportamiento")
log("  4. Timing - la real puede cargar diferente")

# Probar cada cámara
log("\n[3.1] PROBANDO CADA CÁMARA")
log("-"*70)

real_camera_candidates = []

for i, cam in enumerate(cameras_analyzed[:5], 1):
    log(f"\n  Probando Cámara #{i}...")
    
    href = cam.get('href')
    if not href or not href.startswith('http'):
        log(f"    Skip - No URL válida")
        continue
    
    try:
        # Navegar a la cámara
        page.get(href, timeout=10)
        time.sleep(2)
        
        # Analizar resultado
        new_url = page.url
        log(f"    Resultado URL: {new_url[:60]}")
        
        # Buscar indicadores de cámara real
        indicators = page.run_js('''
            (function() {
                var html = document.body.innerHTML.toLowerCase();
                return {
                    hasLogin: html.includes('login') || html.includes('password'),
                    hasStream: html.includes('stream') || html.includes('video'),
                    hasAuth: html.includes('auth') || html.includes('credential'),
                    hasError: html.includes('error') || html.includes('denied'),
                    title: document.title
                };
            })()
        ''')
        
        if indicators:
            log(f"    Título: {indicators.get('title')}")
            log(f"    Tiene login: {indicators.get('hasLogin')}")
            log(f"    Tiene stream: {indicators.get('hasStream')}")
            log(f"    Requiere auth: {indicators.get('hasAuth')}")
            
            # Si requiere auth, es candidata a real
            if indicators.get('hasLogin') or indicators.get('hasAuth'):
                log(f"    🎯 CANDIDATA A REAL (requiere auth)")
                real_camera_candidates.append({
                    'index': i,
                    'camera': cam,
                    'url': new_url,
                    'indicators': indicators
                })
                screenshot(page, f"camera_{i}_candidate")
        
        # Volver
        page.back()
        time.sleep(1)
        
    except Exception as e:
        log(f"    Error: {str(e)[:50]}")

# REPORTE
log("\n" + "="*70)
log("📊 ANÁLISIS COMPLETADO")
log("="*70)

log(f"\nCámaras analizadas: {len(cameras_analyzed)}")
log(f"Candidatas a REAL: {len(real_camera_candidates)}")

if real_camera_candidates:
    log("\n🎯 CÁMARAS CANDIDATAS A SER LA REAL:")
    for i, candidate in enumerate(real_camera_candidates, 1):
        log(f"\n  Candidata #{i}:")
        log(f"    Index original: {candidate['index']}")
        log(f"    URL: {candidate['url'][:60]}")
        log(f"    Requiere login: {candidate['indicators'].get('hasLogin')}")
        log(f"    Requiere auth: {candidate['indicators'].get('hasAuth')}")
else:
    log("\n  ℹ️  No se identificaron candidatas obvias")
    log("  Recomendación: Exploración manual")

log(f"\n📸 Screenshots: {screenshot_dir}/")
log(f"💾 Log: {log_file}")

log("\n🎯 PRÓXIMO PASO:")
log("  Revisar screenshots y probar acceso a candidatas")
log("="*70)

# Guardar findings
with open(findings_file, 'w') as f:
    json.dump({
        'cameras_found': len(cameras_analyzed),
        'candidates': real_camera_candidates,
        'timestamp': datetime.now().isoformat()
    }, f, indent=2)

log(f"\n💾 Findings: {findings_file}")
