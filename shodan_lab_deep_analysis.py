"""
🔍 SHODAN LAB - ANÁLISIS PROFUNDO DE PÁGINA ACTUAL
Extrayendo TODO: cámaras, IPs, links, resultados
Lab controlado que parece Shodan real
"""
import sys, io, time, json, os, subprocess
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
except:
    print("DrissionPage missing"); sys.exit(1)

log_file = 'shodan_lab_deep_analysis.log'
results_file = 'shodan_lab_results.json'
screenshot_dir = 'shodan_lab_analysis'
all_findings = []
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

def connect():
    if 'brave.exe' not in subprocess.run(['tasklist'], capture_output=True, text=True).stdout:
        return None
    co = ChromiumOptions()
    co.set_browser_path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")
    return ChromiumPage(addr_or_opts=co)

log("="*70)
log("🔍 SHODAN LAB - ANÁLISIS PROFUNDO")
log("="*70)
log("Extrayendo TODA la información de la página actual")
log("="*70 + "\n")

page = connect()
if not page:
    log("ERROR: Brave not found"); sys.exit(1)

log("✅ Conectado\n")

# Ir a tab de Shodan
tabs = page.get_tabs()
for tab in tabs:
    if 'shodan' in tab.title.lower():
        page = tab
        break

current_url = page.url
log(f"URL: {current_url}")
screenshot(page, "page_complete")

# EXTRACCIÓN EXHAUSTIVA
log("\n[1] EXTRAYENDO TODO EL CONTENIDO")
log("-"*70)

# Extraer TODO de la página
comprehensive_data = page.run_js('''
    (function() {
        var data = {
            allText: document.body.innerText,
            allLinks: [],
            allIPs: [],
            allPorts: [],
            cameras: [],
            devices: []
        };
        
        // TODOS los links
        var links = document.querySelectorAll('a[href]');
        for (var i = 0; i < links.length; i++) {
            data.allLinks.push({
                text: links[i].textContent.trim(),
                href: links[i].href,
                id: links[i].id,
                className: links[i].className
            });
        }
        
        // Buscar IPs en TODO el texto
        var text = document.body.innerText;
        var ipPattern = /\\b\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\b/g;
        var ips = text.match(ipPattern);
        if (ips) {
            data.allIPs = [...new Set(ips)];
        }
        
        // Buscar puertos
        var portPattern = /port[:\\s]+(\\d+)|:(\\d{2,5})\\b/gi;
        var ports = text.match(portPattern);
        if (ports) {
            data.allPorts = [...new Set(ports)];
        }
        
        // Buscar palabras clave de cámaras
        var cameraKeywords = ['camera', 'webcam', 'cam', 'cctv', 'netcam', 'ipcam'];
        for (var i = 0; i < cameraKeywords.length; i++) {
            var keyword = cameraKeywords[i];
            if (text.toLowerCase().includes(keyword)) {
                data.cameras.push({keyword: keyword, found: true});
            }
        }
        
        // Buscar en elementos específicos
        var allDivs = document.querySelectorAll('div');
        for (var i = 0; i < allDivs.length; i++) {
            var div = allDivs[i];
            var innerText = div.innerText;
            
            // Si contiene IP
            if (innerText.match(/\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}/)) {
                data.devices.push({
                    text: innerText.substring(0, 200),
                    className: div.className,
                    id: div.id
                });
            }
        }
        
        return data;
    })()
''')

if comprehensive_data:
    log(f"\n📊 DATOS EXTRAÍDOS:")
    log(f"  Links totales: {len(comprehensive_data.get('allLinks', []))}")
    log(f"  IPs encontradas: {len(comprehensive_data.get('allIPs', []))}")
    log(f"  Referencias de puertos: {len(comprehensive_data.get('allPorts', []))}")
    log(f"  Keywords de cámaras: {len(comprehensive_data.get('cameras', []))}")
    log(f"  Dispositivos potenciales: {len(comprehensive_data.get('devices', []))}")
    
    # Mostrar IPs
    if comprehensive_data.get('allIPs'):
        log(f"\n🎯 IPs ENCONTRADAS:")
        for ip in comprehensive_data['allIPs'][:20]:
            log(f"    - {ip}")
    
    # Mostrar links interesantes
    log(f"\n🔗 LINKS INTERESANTES:")
    for link in comprehensive_data.get('allLinks', [])[:30]:
        text = link.get('text', '')[:50]
        href = link.get('href', '')[:80]
        if text:
            log(f"    - {text}")
            log(f"      {href}")
            
            # Si el link contiene palabras clave
            if any(kw in text.lower() or kw in href.lower() for kw in ['camera', 'cam', 'device', 'ip']):
                log(f"      🎯 KEYWORD DETECTADO!")
                all_findings.append({
                    'type': 'camera_link',
                    'text': text,
                    'url': href
                })
    
    # Dispositivos
    if comprehensive_data.get('devices'):
        log(f"\n📱 DISPOSITIVOS CON IPs:")
        for i, device in enumerate(comprehensive_data['devices'][:10], 1):
            log(f"\n  Dispositivo #{i}:")
            log(f"    {device.get('text', '')[:100]}")
            all_findings.append({
                'type': 'device',
                'data': device
            })

# Buscar resultados de búsqueda pre-cargados
log("\n[2] BUSCANDO RESULTADOS PRE-CARGADOS")
log("-"*70)

search_results = page.run_js('''
    (function() {
        var results = [];
        
        // Patrones comunes de resultados Shodan
        var resultSelectors = [
            '.result',
            '.search-result',
            '[class*="result"]',
            '[class*="device"]',
            '[class*="host"]',
            'li',
            'tr'
        ];
        
        for (var i = 0; i < resultSelectors.length; i++) {
            var elements = document.querySelectorAll(resultSelectors[i]);
            
            for (var j = 0; j < Math.min(elements.length, 50); j++) {
                var elem = elements[j];
                var text = elem.innerText;
                
                // Si contiene IP
                if (text.match(/\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}/)) {
                    results.push({
                        selector: resultSelectors[i],
                        text: text.substring(0, 150),
                        html: elem.innerHTML.substring(0, 200)
                    });
                }
            }
        }
        
        return results;
    })()
''')

if search_results and len(search_results) > 0:
    log(f"\n  ✅ Resultados encontrados: {len(search_results)}")
    for i, result in enumerate(search_results[:10], 1):
        log(f"\n  Resultado #{i}:")
        log(f"    {result.get('text', '')[:100]}")
else:
    log(f"\n  No se encontraron resultados pre-cargados")

# Guardar TODO
with open(results_file, 'w') as f:
    json.dump({
        'comprehensive_data': comprehensive_data,
        'search_results': search_results,
        'findings': all_findings,
        'timestamp': datetime.now().isoformat()
    }, f, indent=2)

log(f"\n💾 RESULTADOS COMPLETOS: {results_file}")
log(f"📸 Screenshots: {screenshot_dir}/")
log(f"💾 Log: {log_file}")

log("\n" + "="*70)
log("🎯 REVISA EL ARCHIVO JSON PARA VER TODO LO EXTRAÍDO")
log("="*70)
