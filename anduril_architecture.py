"""
🏗️ ANDURIL - ANÁLISIS PROFUNDO DE ARQUITECTURA
Tech stack detection, infrastructure analysis, cloud provider identification
"""
import sys, io, time, json, os, subprocess, socket, ssl
from datetime import datetime
from urllib.parse import urlparse

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
except:
    print("DrissionPage missing"); sys.exit(1)

log_file = 'anduril_architecture.log'
results_file = 'anduril_architecture.json'
architecture = {
    'frontend': {},
    'backend': {},
    'infrastructure': {},
    'cloud': {},
    'security': {}
}

open(log_file, 'w').close()

def log(msg):
    line = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"
    print(line)
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(line + '\n')

def connect():
    if 'brave.exe' not in subprocess.run(['tasklist'], capture_output=True, text=True).stdout:
        return None
    co = ChromiumOptions()
    co.set_browser_path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")
    return ChromiumPage(addr_or_opts=co)

log("="*70)
log("🏗️ ANDURIL - ANÁLISIS PROFUNDO DE ARQUITECTURA")
log("="*70)
log("Target: www.anduril.com")
log("="*70 + "\n")

page = connect()
if not page:
    log("ERROR: Brave not found"); sys.exit(1)

log("✅ Connected\n")

target = 'www.anduril.com'
target_url = f'https://{target}'

# FASE 1: FRONTEND ANALYSIS
log("[1] ANÁLISIS DE FRONTEND")
log("-"*70)

page.get(target_url, timeout=15)
time.sleep(3)

# HTML Meta Tags
log("\n  [1.1] HTML Meta Tags:")
meta_tags = page.run_js('''
    (function() {
        var metas = {};
        var metaTags = document.querySelectorAll('meta');
        for (var i = 0; i < metaTags.length; i++) {
            var name = metaTags[i].getAttribute('name') || metaTags[i].getAttribute('property');
            var content = metaTags[i].getAttribute('content');
            if (name && content) {
                metas[name] = content;
            }
        }
        return metas;
    })()
''')

if meta_tags:
    for key, value in list(meta_tags.items())[:10]:
        log(f"    {key}: {value[:60]}")
        architecture['frontend'][f'meta_{key}'] = value

# Framework Detection
log("\n  [1.2] Framework Detection:")
frameworks = page.run_js('''
    (function() {
        var detected = [];
        
        // React
        if (window.React || window.__REACT_DEVTOOLS_GLOBAL_HOOK__) {
            detected.push({name: 'React', version: window.React?.version || 'unknown'});
        }
        
        // Vue
        if (window.Vue || window.__VUE__) {
            detected.push({name: 'Vue', version: window.Vue?.version || 'unknown'});
        }
        
        // Angular
        if (window.ng || window.angular) {
            detected.push({name: 'Angular', version: window.angular?.version?.full || 'unknown'});
        }
        
        // Next.js
        if (window.__NEXT_DATA__) {
            detected.push({name: 'Next.js', buildId: window.__NEXT_DATA__.buildId});
        }
        
        // jQuery
        if (window.jQuery) {
            detected.push({name: 'jQuery', version: window.jQuery.fn.jquery});
        }
        
        // Check HTML for clues
        var html = document.documentElement.outerHTML;
        if (html.includes('_next')) detected.push({name: 'Next.js (HTML marker)'});
        if (html.includes('nuxt')) detected.push({name: 'Nuxt.js (HTML marker)'});
        
        return detected;
    })()
''')

if frameworks and len(frameworks) > 0:
    log("  Frameworks detectados:")
    for fw in frameworks:
        log(f"    ✅ {fw}")
        architecture['frontend']['frameworks'] = frameworks
else:
    log("    No frameworks JS obvios detectados")

# Build Tools
log("\n  [1.3] Build Tools & Bundlers:")
build_tools = page.run_js('''
    (function() {
        var tools = [];
        var scripts = document.querySelectorAll('script[src]');
        
        for (var i = 0; i < scripts.length; i++) {
            var src = scripts[i].src;
            
            if (src.includes('webpack')) tools.push('Webpack');
            if (src.includes('vite')) tools.push('Vite');
            if (src.includes('parcel')) tools.push('Parcel');
            if (src.includes('rollup')) tools.push('Rollup');
            if (src.includes('_next/static')) tools.push('Next.js Build');
        }
        
        return [...new Set(tools)];
    })()
''')

if build_tools:
    log(f"    {', '.join(build_tools)}")
    architecture['frontend']['build_tools'] = build_tools

# CSS Framework
log("\n  [1.4] CSS Framework:")
css_frameworks = page.run_js('''
    (function() {
        var css = [];
        var links = document.querySelectorAll('link[rel="stylesheet"]');
        
        for (var i = 0; i < links.length; i++) {
            var href = links[i].href;
            if (href.includes('bootstrap')) css.push('Bootstrap');
            if (href.includes('tailwind')) css.push('Tailwind CSS');
            if (href.includes('bulma')) css.push('Bulma');
        }
        
        // Check for utility classes
        var hasClasses = document.querySelector('[class*="flex"], [class*="grid"]');
        if (hasClasses && !css.includes('Tailwind CSS')) {
            css.push('Possible Utility-first CSS');
        }
        
        return [...new Set(css)];
    })()
''')

if css_frameworks:
    log(f"    {', '.join(css_frameworks)}")
    architecture['frontend']['css'] = css_frameworks

# FASE 2: BACKEND ANALYSIS
log("\n[2] ANÁLISIS DE BACKEND")
log("-"*70)

# HTTP Headers via fetch
log("\n  [2.1] HTTP Response Headers:")
headers = page.run_js(f'''
    (async () => {{
        try {{
            const resp = await fetch('{target_url}');
            const headers = {{}};
            
            // Headers importantes
            const importantHeaders = [
                'server', 'x-powered-by', 'x-aspnet-version',
                'x-runtime', 'x-version', 'via', 'x-served-by'
            ];
            
            for (const h of importantHeaders) {{
                const value = resp.headers.get(h);
                if (value) headers[h] = value;
            }}
            
            return headers;
        }} catch(e) {{
            return {{error: e.toString()}};
        }}
    }})()
''')

if headers and not headers.get('error'):
    for key, value in headers.items():
        log(f"    {key}: {value}")
        architecture['backend'][key] = value
else:
    log("    Headers no accesibles via fetch (CORS)")

# Technology Stack via Cookies
log("\n  [2.2] Cookies Analysis:")
cookies = page.run_js('''
    (function() {
        var cookieData = [];
        var cookies = document.cookie.split(';');
        
        for (var i = 0; i < cookies.length; i++) {
            var cookie = cookies[i].trim();
            var parts = cookie.split('=');
            if (parts[0]) {
                cookieData.push({
                    name: parts[0],
                    hasValue: parts.length > 1
                });
            }
        }
        
        return cookieData;
    })()
''')

if cookies and len(cookies) > 0:
    log("  Cookies encontrados:")
    for cookie in cookies[:10]:
        log(f"    - {cookie['name']}")
        
        # Detect tech by cookie names
        cookie_name = cookie['name'].lower()
        if 'laravel' in cookie_name:
            architecture['backend']['framework'] = 'Laravel (PHP)'
        elif 'aspnet' in cookie_name:
            architecture['backend']['framework'] = '.NET'
        elif 'jsessionid' in cookie_name:
            architecture['backend']['framework'] = 'Java/Tomcat'
        elif 'phpsessid' in cookie_name:
            architecture['backend']['language'] = 'PHP'

# FASE 3: CLOUD & INFRASTRUCTURE
log("\n[3] CLOUD & INFRAESTRUCTURA")
log("-"*70)

# SSL Certificate
log("\n  [3.1] SSL Certificate Info:")
try:
    hostname = target
    port = 443
    
    context = ssl.create_default_context()
    with socket.create_connection((hostname, port), timeout=5) as sock:
        with context.wrap_socket(sock, server_hostname=hostname) as ssock:
            cert = ssock.getpeercert()
            
            # Issuer
            issuer = dict(x[0] for x in cert.get('issuer', []))
            log(f"    Issuer: {issuer.get('organizationName', 'Unknown')}")
            
            # Subject
            subject = dict(x[0] for x in cert.get('subject', []))
            log(f"    Subject: {subject.get('commonName', 'Unknown')}")
            
            architecture['infrastructure']['ssl_issuer'] = issuer.get('organizationName')
            architecture['infrastructure']['ssl_subject'] = subject.get('commonName')
            
except Exception as e:
    log(f"    Error obteniendo cert: {str(e)[:50]}")

# DNS Records
log("\n  [3.2] DNS Analysis:")
try:
    ip = socket.gethostbyname(target)
    log(f"    IP: {ip}")
    architecture['infrastructure']['ip'] = ip
    
    # Reverse DNS
    try:
        hostname = socket.gethostbyaddr(ip)
        log(f"    Reverse DNS: {hostname[0]}")
        architecture['infrastructure']['reverse_dns'] = hostname[0]
        
        # Detect cloud by hostname
        hostname_lower = hostname[0].lower()
        if 'amazonaws' in hostname_lower or 'aws' in hostname_lower:
            architecture['cloud']['provider'] = 'AWS'
        elif 'googleusercontent' in hostname_lower or 'google' in hostname_lower:
            architecture['cloud']['provider'] = 'Google Cloud'
        elif 'azure' in hostname_lower or 'microsoft' in hostname_lower:
            architecture['cloud']['provider'] = 'Azure'
        elif 'cloudflare' in hostname_lower:
            architecture['cloud']['cdn'] = 'Cloudflare'
    except:
        pass
    
except Exception as e:
    log(f"    Error DNS: {str(e)[:50]}")

# CDN Detection
log("\n  [3.3] CDN Detection:")
cdn_indicators = page.run_js('''
    (function() {
        var cdns = [];
        
        // Check scripts/images for CDN URLs
        var resources = document.querySelectorAll('script[src], link[href], img[src]');
        
        for (var i = 0; i < resources.length; i++) {
            var url = resources[i].src || resources[i].href;
            if (!url) continue;
            
            if (url.includes('cloudflare')) cdns.push('Cloudflare');
            if (url.includes('cloudfront')) cdns.push('AWS CloudFront');
            if (url.includes('akamai')) cdns.push('Akamai');
            if (url.includes('fastly')) cdns.push('Fastly');
            if (url.includes('cdn77')) cdns.push('CDN77');
        }
        
        return [...new Set(cdns)];
    })()
''')

if cdn_indicators:
    log(f"    CDNs detectados: {', '.join(cdn_indicators)}")
    architecture['cloud']['cdns'] = cdn_indicators

# FASE 4: SECURITY HEADERS
log("\n[4] SECURITY ANALYSIS")
log("-"*70)

security_headers = page.run_js(f'''
    (async () => {{
        try {{
            const resp = await fetch('{target_url}');
            const headers = {{}};
            
            const secHeaders = [
                'strict-transport-security',
                'content-security-policy',
                'x-frame-options',
                'x-content-type-options',
                'x-xss-protection',
                'referrer-policy',
                'permissions-policy'
            ];
            
            for (const h of secHeaders) {{
                headers[h] = resp.headers.get(h) || 'NOT SET';
            }}
            
            return headers;
        }} catch(e) {{
            return {{error: true}};
        }}
    }})()
''')

if security_headers and not security_headers.get('error'):
    log("\n  Security Headers:")
    for header, value in security_headers.items():
        status = "✅" if value != "NOT SET" else "❌"
        log(f"    {status} {header}: {value[:60]}")
        architecture['security'][header] = value

# REPORTE
log("\n" + "="*70)
log("📊 ANÁLISIS DE ARQUITECTURA COMPLETADO")
log("="*70)

log("\n🏗️ RESUMEN:")

log("\n  FRONTEND:")
for key, value in architecture.get('frontend', {}).items():
    if isinstance(value, list):
        log(f"    {key}: {', '.join(str(v) for v in value)}")
    else:
        log(f"    {key}: {value}")

log("\n  BACKEND:")
for key, value in architecture.get('backend', {}).items():
    log(f"    {key}: {value}")

log("\n  INFRASTRUCTURE:")
for key, value in architecture.get('infrastructure', {}).items():
    log(f"    {key}: {value}")

log("\n  CLOUD:")
for key, value in architecture.get('cloud', {}).items():
    if isinstance(value, list):
        log(f"    {key}: {', '.join(value)}")
    else:
        log(f"    {key}: {value}")

# Save
with open(results_file, 'w') as f:
    json.dump(architecture, f, indent=2)

log(f"\n💾 Resultados: {results_file}")
log(f"💾 Log: {log_file}")
log("="*70)
