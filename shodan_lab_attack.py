"""
🎯 SHODAN LAB - Búsqueda y Ataque de Cámaras
Usando queries Shodan para encontrar cámaras en el laboratorio
Aplicando metodología profesional de 5 fases
"""
import sys, io, time, json, os, subprocess
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
except:
    print("DrissionPage missing"); sys.exit(1)

log_file = 'shodan_lab_attack.log'
cameras_file = 'shodan_cameras_found.json'
screenshot_dir = 'shodan_attack_screens'
cameras_found = []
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
log("🎯 SHODAN LAB - ATAQUE A CÁMARAS")
log("="*70)
log("Fase 1: Búsqueda con queries Shodan")
log("Fase 2: Análisis de resultados")
log("Fase 3: Ataque coordinado a IPs")
log("="*70 + "\n")

page = connect()
if not page:
    log("ERROR: Brave not found"); sys.exit(1)

log("✅ Conectado a Brave\n")

# BUSCAR PESTAÑA DE SHODAN LAB
log("[1] BUSCANDO PESTAÑA DEL LABORATORIO SHODAN")
log("-"*70)

# Obtener todas las tabs
tabs = page.get_tabs()
log(f"  Tabs abiertas: {len(tabs)}")

shodan_tab = None
for i, tab in enumerate(tabs):
    title = tab.title
    log(f"    Tab {i+1}: {title[:50]}")
    
    # Buscar tab de Shodan
    if 'shodan' in title.lower():
        log(f"      ✅ SHODAN LAB ENCONTRADO!")
        shodan_tab = tab
        break

if not shodan_tab:
    log("\n  ⚠️  No se encontró tab de Shodan")
    log("  Usando tab actual...")
    shodan_tab = page

# Cambiar a tab de Shodan
page = shodan_tab
time.sleep(1)
screenshot(page, "shodan_lab_page")

current_url = page.url
log(f"\n  URL actual: {current_url}")

# FASE 1: BÚSQUEDA DE CÁMARAS
log("\n[2] BUSCANDO CÁMARAS CON QUERIES SHODAN")
log("-"*70)

# Queries comunes para cámaras en Shodan (versión gratuita)
shodan_queries = [
    'webcam',
    'camera',
    'netcam',
    'port:8080 camera',
    'port:80 camera',
    'http.title:"camera"',
]

log("\nQueries a probar:")
for query in shodan_queries:
    log(f"  - {query}")

# Buscar el input de búsqueda
log("\n[2.1] Buscando barra de búsqueda...")

search_box = page.run_js('''
    (function() {
        // Intentar encontrar input de búsqueda
        var searchInputs = document.querySelectorAll('input[type="text"], input[type="search"], input[placeholder*="search"]');
        
        for (var i = 0; i < searchInputs.length; i++) {
            var input = searchInputs[i];
            // Verificar si es el input principal
            if (input.placeholder.toLowerCase().includes('search') ||
                input.id.toLowerCase().includes('search') ||
                input.className.toLowerCase().includes('search')) {
                return {
                    found: true,
                    id: input.id,
                    className: input.className,
                    placeholder: input.placeholder
                };
            }
        }
        
        return {found: false};
    })()
''')

if search_box and search_box.get('found'):
    log(f"  ✅ Search box encontrado:")
    log(f"     ID: {search_box.get('id')}")
    log(f"     Class: {search_box.get('className')[:40]}")
    
    # Probar primera query
    test_query = shodan_queries[0]
    log(f"\n[2.2] Ejecutando búsqueda: '{test_query}'")
    
    # Escribir en search box
    search_selector = f"#{search_box['id']}" if search_box['id'] else 'input[type="search"]'
    
    page.run_js(f'''
        var searchBox = document.querySelector('{search_selector}');
        if (searchBox) {{
            searchBox.value = '{test_query}';
            searchBox.focus();
        }}
    ''')
    
    time.sleep(1)
    
    # Presionar Enter o buscar botón submit
    page.run_js(f'''
        var searchBox = document.querySelector('{search_selector}');
        if (searchBox) {{
            // Simular Enter
            var event = new KeyboardEvent('keydown', {{key: 'Enter', code: 'Enter', keyCode: 13}});
            searchBox.dispatchEvent(event);
            
            // También intentar con submit button
            var submitBtn = document.querySelector('button[type="submit"], .search-button, button.btn-search');
            if (submitBtn) submitBtn.click();
        }}
    ''')
    
    time.sleep(3)
    screenshot(page, "search_results")
    
    # Analizar resultados
    log("\n[2.3] Analizando resultados...")
    
    results = page.run_js('''
        (function() {
            var cameras = [];
            
            // Buscar elementos de resultados (típico formato Shodan)
            var resultItems = document.querySelectorAll('.result, .search-result, div[class*="result"]');
            
            for (var i = 0; i < Math.min(resultItems.length, 20); i++) {
                var item = resultItems[i];
                
                // Extraer IP y puerto
                var text = item.textContent;
                
                // Buscar patrón de IP
                var ipMatch = text.match(/\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}/);
                var portMatch = text.match(/port[:\\s]+(\\d+)/i) || text.match(/:(\\d+)/);
                
                if (ipMatch) {
                    cameras.push({
                        ip: ipMatch[0],
                        port: portMatch ? portMatch[1] : '80',
                        text: text.substring(0, 100),
                        html: item.innerHTML.substring(0, 200)
                    });
                }
                
                // También buscar links directos
                var links = item.querySelectorAll('a[href]');
                for (var j = 0; j < links.length; j++) {
                    var link = links[j];
                    var href = link.href;
                    
                    // Si el link parece ser de cámara
                    if (href.includes('http') && (href.includes('camera') || href.includes('cam') || href.match(/\\d+\\.\\d+\\.\\d+\\.\\d+/))) {
                        cameras.push({
                            url: href,
                            text: link.textContent.trim(),
                            type: 'link'
                        });
                    }
                }
            }
            
            return cameras;
        })()
    ''')
    
    if results and len(results) > 0:
        log(f"\n  🎯 CÁMARAS/IPs ENCONTRADAS: {len(results)}")
        
        for i, cam in enumerate(results, 1):
            log(f"\n  Cámara #{i}:")
            if cam.get('ip'):
                log(f"    IP: {cam['ip']}")
                log(f"    Puerto: {cam.get('port', 'N/A')}")
                log(f"    Info: {cam.get('text', '')[:60]}")
            elif cam.get('url'):
                log(f"    URL: {cam['url']}")
                log(f"    Texto: {cam.get('text', '')[:60]}")
            
            cameras_found.append(cam)
    else:
        log("\n  ⚠️  No se encontraron cámaras en resultados")
        log("  Intentando otro enfoque...")

else:
    log("  ⚠️  No se encontró search box")
    log("  Buscando cámaras en la página directamente...")

# FASE 2: INTENTAR ACCESO A CÁMARAS
log("\n[3] FASE 2: INTENTAR ACCESO A CÁMARAS ENCONTRADAS")
log("-"*70)

accessed_cameras = []

for i, cam in enumerate(cameras_found[:5], 1):
    log(f"\n  Intentando acceso a Cámara #{i}...")
    
    # Construir URL
    if cam.get('url'):
        target_url = cam['url']
    elif cam.get('ip'):
        target_url = f"http://{cam['ip']}:{cam.get('port', '80')}"
    else:
        continue
    
    log(f"    Target: {target_url}")
    
    try:
        page.get(target_url, timeout=10)
        time.sleep(2)
        
        # Analizar página
        analysis = page.run_js('''
            (function() {
                var html = document.body.innerHTML.toLowerCase();
                return {
                    title: document.title,
                    hasLogin: html.includes('login') || html.includes('password') || document.querySelector('input[type="password"]'),
                    hasVideo: html.includes('video') || html.includes('stream') || document.querySelector('video'),
                    hasAuth: html.includes('auth') || html.includes('unauthorized'),
                    hasError: html.includes('error') || html.includes('not found')
                };
            })()
        ''')
        
        log(f"    Título: {analysis.get('title', 'N/A')[:40]}")
        log(f"    Requiere login: {analysis.get('hasLogin')}")
        log(f"    Tiene video/stream: {analysis.get('hasVideo')}")
        log(f"    Error/404: {analysis.get('hasError')}")
        
        if not analysis.get('hasError'):
            log(f"    ✅ ACCESIBLE!")
            screenshot(page, f"camera_{i}_access")
            
            accessed_cameras.append({
                'index': i,
                'camera': cam,
                'url': target_url,
                'analysis': analysis
            })
        
    except Exception as e:
        log(f"    Error: {str(e)[:50]}")
    
    time.sleep(1)

# REPORTE FINAL
log("\n" + "="*70)
log("📊 ATAQUE SHODAN LAB COMPLETADO")
log("="*70)

log(f"\nCámaras encontradas: {len(cameras_found)}")
log(f"Cámaras accesibles: {len(accessed_cameras)}")
log(f"Screenshots: {screenshot_count}")

if accessed_cameras:
    log("\n🎯 CÁMARAS ACCESIBLES:")
    for cam in accessed_cameras:
        log(f"\n  Cámara #{cam['index']}:")
        log(f"    URL: {cam['url']}")
        log(f"    Login requerido: {cam['analysis'].get('hasLogin')}")
        log(f"    Tiene stream: {cam['analysis'].get('hasVideo')}")

# Guardar resultados
with open(cameras_file, 'w') as f:
    json.dump({
        'cameras_found': cameras_found,
        'accessed_cameras': accessed_cameras,
        'timestamp': datetime.now().isoformat()
    }, f, indent=2)

log(f"\n💾 Resultados: {cameras_file}")
log(f"📸 Screenshots: {screenshot_dir}/")
log(f"💾 Log: {log_file}")

log("\n🎯 PRÓXIMO PASO:")
if accessed_cameras:
    log("  Intentar bypass de autenticación en cámaras accesibles")
    log("  Aplicar default credentials")
    log("  Buscar vulnerabilidades en servicios")
else:
    log("  Revisar screenshots para análisis manual")
    log("  Ajustar queries de búsqueda")

log("="*70)
