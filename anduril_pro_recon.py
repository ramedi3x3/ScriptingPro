"""
🔍 ANDURIL - RECONOCIMIENTO PROFESIONAL ESTILO KALI
Subdomain enumeration, Tech fingerprinting, Real attack surface
"""
import sys, io, time, json, os, subprocess, re
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
except:
    print("DrissionPage missing"); sys.exit(1)

log_file = 'anduril_pro_recon.log'
findings_file = 'anduril_recon_results.json'
findings = []

open(log_file, 'w').close()

def log(msg):
    line = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"
    print(line)
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(line + '\n')

def finding(ftype, detail, data=''):
    findings.append({
        'type': ftype, 'detail': detail, 'data': data,
        'timestamp': datetime.now().isoformat()
    })
    log(f"  ✅ {ftype}: {detail}")

def connect():
    if 'brave.exe' not in subprocess.run(['tasklist'], capture_output=True, text=True).stdout:
        return None
    co = ChromiumOptions()
    co.set_browser_path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")
    return ChromiumPage(addr_or_opts=co)

log("="*70)
log("🔍 ANDURIL - RECONOCIMIENTO PROFESIONAL")
log("="*70)
log("Enfoque: Subdominios, Tech Stack, Real Attack Surface")
log("="*70 + "\n")

page = connect()
if not page:
    log("ERROR: Brave not found"); sys.exit(1)

log("✅ Conectado\n")

# FASE 1: Subdomain Enumeration via crt.sh
log("[1] SUBDOMAIN ENUMERATION via crt.sh")
log("-"*70)

crt_url = 'https://crt.sh/?q=%.anduril.com&output=json'
log(f"  Querying: {crt_url}\n")

try:
    page.get(crt_url, timeout=15)
    time.sleep(2)
    
    # Obtener JSON
    json_text = page.html
    
    try:
        crt_data = json.loads(json_text)
        
        if crt_data:
            log(f"  ✅ Certificados encontrados: {len(crt_data)}")
            
            # Extraer subdominios únicos
            subdomains = set()
            for cert in crt_data:
                name = cert.get('name_value', '')
                if name:
                    # Split por newlines
                    for domain in name.split('\n'):
                        domain = domain.strip()
                        if domain and 'anduril.com' in domain:
                            subdomains.add(domain)
            
            log(f"\n  📋 SUBDOMINIOS ÚNICOS: {len(subdomains)}")
            log("")
            
            for sub in sorted(subdomains):
                log(f"    - {sub}")
                finding('SUBDOMAIN', sub, 'crt.sh')
            
            log(f"\n  Total: {len(subdomains)} subdominios")
        
    except json.JSONDecodeError:
        log("  ⚠️  No JSON válido")

except Exception as e:
    log(f"  Error: {str(e)[:100]}")

# FASE 2: Verificar subdominios encontrados
log("\n[2] VERIFICANDO SUBDOMINIOS REALES")
log("-"*70 + "\n")

# Extraer subdominios encontrados
real_subdomains = [f['detail'] for f in findings if f['type'] == 'SUBDOMAIN']

for subdomain in real_subdomains[:10]:  # Primeros 10
    if '*' in subdomain:  # Skip wildcards
        continue
    
    url = f"https://{subdomain}"
    log(f"  Testing: {url}")
    
    try:
        page.get(url, timeout=10)
        time.sleep(1)
        
        status = page.run_js('document.readyState')
        title = page.run_js('document.title') or 'No title'
        
        log(f"    Status: {status}")
        log(f"    Title: {title[:50]}")
        
        # Si carga, es un subdomain real
        if status == 'complete':
            finding('LIVE_SUBDOMAIN', subdomain, f'Title: {title}')
            
            # Tech detection
            tech = page.run_js('''
                (function() {
                    var t = [];
                    if (window.React) t.push('React');
                    if (window.Angular) t.push('Angular');
                    if (window.Vue) t.push('Vue');
                    if (window.jQuery) t.push('jQuery');
                    return t;
                })()
            ''')
            
            if tech and len(tech) > 0:
                log(f"    Tech: {', '.join(tech)}")
                finding('TECH_STACK', f'{subdomain}: {", ".join(tech)}')
    
    except Exception as e:
        log(f"    Not accessible: {str(e)[:40]}")
    
    time.sleep(0.5)

# FASE 3: Tech Stack en dominio principal
log("\n[3] TECH STACK DETECTION - www.anduril.com")
log("-"*70 + "\n")

try:
    page.get('https://www.anduril.com', timeout=15)
    time.sleep(3)
    
    # Headers analysis
    log("  Analyzing headers & tech...")
    
    tech_info = page.run_js('''
        (function() {
            var info = {
                frameworks: [],
                libraries: [],
                meta: {},
                scripts: []
            };
            
            // Frameworks
            if (window.React) info.frameworks.push('React');
            if (window.Angular) info.frameworks.push('Angular');
            if (window.Vue) info.frameworks.push('Vue');
            if (window.Next) info.frameworks.push('Next.js');
            
            // Libraries
            if (window.jQuery) info.libraries.push('jQuery');
            if (window.axios) info.libraries.push('Axios');
            
            // Meta tags
            var metas = document.querySelectorAll('meta');
            for (var i = 0; i < Math.min(metas.length, 5); i++) {
                var name = metas[i].getAttribute('name') || metas[i].getAttribute('property');
                var content = metas[i].getAttribute('content');
                if (name && content) {
                    info.meta[name] = content.substring(0, 50);
                }
            }
            
            // Script sources
            var scripts = document.querySelectorAll('script[src]');
            for (var i = 0; i < Math.min(scripts.length, 10); i++) {
                var src = scripts[i].src;
                if (src) info.scripts.push(src.substring(0, 80));
            }
            
            return info;
        })()
    ''')
    
    if tech_info:
        log("\n  TECH STACK:")
        
        if tech_info.get('frameworks'):
            log(f"    Frameworks: {', '.join(tech_info['frameworks'])}")
            finding('TECH', f"Frameworks: {', '.join(tech_info['frameworks'])}")
        
        if tech_info.get('libraries'):
            log(f"    Libraries: {', '.join(tech_info['libraries'])}")
        
        if tech_info.get('scripts'):
            log(f"\n    External Scripts: {len(tech_info['scripts'])}")
            for script in tech_info['scripts'][:5]:
                log(f"      - {script}")
                
                # Buscar CDNs comunes
                cdns = ['cloudflare', 'google', 'cdn', 'aws', 'jsdelivr']
                for cdn in cdns:
                    if cdn in script.lower():
                        finding('CDN', f'Uses {cdn.upper()}', script)

except Exception as e:
    log(f"  Error: {str(e)[:100]}")

# FASE 4: Security Headers
log("\n[4] SECURITY HEADERS ANALYSIS")
log("-"*70 + "\n")

try:
    # Verificar headers con fetch
    headers_check = page.run_js('''
        (async () => {
            try {
                const resp = await fetch('https://www.anduril.com');
                const headers = {};
                
                // Security headers importantes
                const secHeaders = [
                    'content-security-policy',
                    'x-frame-options',
                    'x-content-type-options',
                    'strict-transport-security',
                    'x-xss-protection'
                ];
                
                for (const h of secHeaders) {
                    headers[h] = resp.headers.get(h) || 'NOT SET';
                }
                
                return headers;
            } catch(e) {
                return {error: e.toString()};
            }
        })()
    ''')
    
    if headers_check and not headers_check.get('error'):
        log("  Security Headers:")
        for header, value in headers_check.items():
            log(f"    {header}: {value[:60]}")
            
            if value == 'NOT SET':
                finding('MISSING_HEADER', f'{header} no configurado')

except Exception as e:
    log(f"  Error: {str(e)[:100]}")

# REPORTE
log("\n" + "="*70)
log("📊 RECONOCIMIENTO COMPLETADO")
log("="*70)
log(f"\nTotal findings: {len(findings)}")

# Agrupar por tipo
by_type = {}
for f in findings:
    ftype = f['type']
    if ftype not in by_type:
        by_type[ftype] = []
    by_type[ftype].append(f)

log("\n📋 RESUMEN:")
for ftype, items in by_type.items():
    log(f"\n  {ftype}: {len(items)}")
    for item in items[:5]:  # Primeros 5
        log(f"    - {item['detail'][:60]}")
    if len(items) > 5:
        log(f"    ... y {len(items) - 5} más")

# Guardar resultados
with open(findings_file, 'w') as f:
    json.dump(findings, f, indent=2)

log(f"\n💾 Resultados guardados: {findings_file}")
log(f"💾 Log completo: {log_file}")
log("\n✅ RECONOCIMIENTO PROFESIONAL COMPLETADO")
log("="*70)
