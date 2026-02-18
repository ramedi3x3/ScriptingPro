"""
🎯 LAZADA DEEP RECON - Subdomain & Directory Discovery
Reconnaissance EXHAUSTIVO: subdominios ocultos, directorios, archivos sensibles

TARGET: lazada.com
TÉCNICAS AGRESIVAS:
- Subdomain enumeration (brute force + APIs)
- Directory bruteforcing
- Sensitive file discovery (.git, .env, backups, configs)
- API endpoint fuzzing
- Technology fingerprinting
"""

import sys, io, subprocess, time, json, re
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
except ImportError:
    print("❌ DrissionPage no instalado")
    sys.exit(1)


# Wordlists
SUBDOMAIN_WORDLIST = [
    'www', 'api', 'admin', 'dev', 'test', 'staging', 'prod', 'beta',
    'mobile', 'app', 'secure', 'vpn', 'portal', 'dashboard', 'mail',
    'ftp', 'blog', 'shop', 'store', 'payment', 'checkout', 'cart',
    'cdn', 'static', 'assets', 'media', 'images', 'upload', 'download',
    'backup', 'old', 'new', 'v1', 'v2', 'api-staging', 'api-dev',
    'internal', 'private', 'secret', 'hidden', 'temp', 'demo'
]

DIRECTORY_WORDLIST = [
    'admin', 'administrator', 'login', 'panel', 'dashboard', 'console',
    'api', 'v1', 'v2', 'graphql', 'rest', 'soap',
    'backup', 'backups', 'old', 'tmp', 'temp', 'test',
    '.git', '.svn', '.env', '.htaccess', 'config', 'configuration',
    'upload', 'uploads', 'files', 'documents', 'downloads',
    'phpmyadmin', 'mysql', 'database', 'db',
    'wp-admin', 'wp-content', 'wp-includes',
    'assets', 'static', 'public', 'private',
    'logs', 'log', 'debug', 'trace'
]

SENSITIVE_FILES = [
    '.env', '.git/config', '.git/HEAD', 'config.php', 'configuration.php',
    'settings.php', 'database.yml', 'secrets.yml', 'credentials.json',
    'web.config', 'phpinfo.php', 'info.php', 'test.php',
    'backup.sql', 'dump.sql', 'database.sql',
    'id_rsa', 'id_dsa', '.ssh/id_rsa',
    'composer.json', 'package.json', '.htpasswd',
    'error_log', 'access_log', 'debug.log'
]


def connect_brave():
    """Conecta a Brave"""
    tasklist = subprocess.run(['tasklist'], capture_output=True, text=True).stdout
    
    if 'brave.exe' not in tasklist:
        print("\n❌ Brave no está abierto")
        return None
    
    co = ChromiumOptions()
    co.set_browser_path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")
    
    try:
        return ChromiumPage(addr_or_opts=co)
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def enumerate_subdomains(page, domain='lazada.com'):
    """Enumera subdominios (brute force simple)"""
    
    print("\n" + "="*70)
    print(f"🔍 SUBDOMAIN ENUMERATION: {domain}")
    print("="*70)
    
    found_subdomains = []
    
    print(f"\n[1/2] Testing {len(SUBDOMAIN_WORDLIST)} potential subdomains...")
    
    for idx, subdomain in enumerate(SUBDOMAIN_WORDLIST, 1):
        full_domain = f"{subdomain}.{domain}"
        
        try:
            print(f"   [{idx}/{len(SUBDOMAIN_WORDLIST)}] {full_domain}...", end='')
            
            # Intentar acceder
            page.get(f'https://{full_domain}', timeout=5)
            time.sleep(0.5)
            
            # Si llegamos aquí, el subdomain existe
            title = page.title or "No title"
            
            print(f" ✅ EXISTE!")
            print(f"       Título: {title[:60]}")
            
            found_subdomains.append({
                'subdomain': full_domain,
                'title': title,
                'accessible': True
            })
            
        except Exception:
            print(" ❌")
    
    # Subdominios conocidos adicionales
    print("\n[2/2] Verificando subdominios conocidos...")
    
    known_subdomains = [
        'www.lazada.com',
        'my.lazada.com',
        'cart.lazada.com',
        'checkout.lazada.com',
        'api.lazada.com',
        'mobile.lazada.com',
        'seller.lazada.com',
        'pages.lazada.com'
    ]
    
    for sub in known_subdomains:
        if sub not in [f['subdomain'] for f in found_subdomains]:
            try:
                page.get(f'https://{sub}', timeout=5)
                time.sleep(0.5)
                
                found_subdomains.append({
                    'subdomain': sub,
                    'title': page.title,
                    'accessible': True
                })
                
                print(f"   ✅ {sub}")
            except:
                pass
    
    print(f"\n✅ Total subdomains encontrados: {len(found_subdomains)}")
    
    return found_subdomains


def brute_directories(page, base_url='https://www.lazada.com'):
    """Brute force de directorios"""
    
    print("\n" + "="*70)
    print(f"🔍 DIRECTORY BRUTEFORCING: {base_url}")
    print("="*70)
    
    found_dirs = []
    
    print(f"\nTesting {len(DIRECTORY_WORDLIST)} directories...")
    
    for idx, directory in enumerate(DIRECTORY_WORDLIST, 1):
        test_url = f"{base_url}/{directory}"
        
        try:
            print(f"   [{idx}/{len(DIRECTORY_WORDLIST)}] /{directory}...", end='')
            
            page.get(test_url, timeout=5)
            time.sleep(0.3)
            
            # Verificar código de estado
            status = page.run_js('window.performance?.getEntriesByType?.("navigation")?.[0]?.responseStatus || 200')
            
            if status and status < 400:  # 200, 301, 302, etc
                print(f" ✅ {status}")
                
                found_dirs.append({
                    'path': f"/{directory}",
                    'url': test_url,
                    'status': status
                })
            else:
                print(f" ❌ {status}")
                
        except Exception as e:
            print(" ❌")
    
    print(f"\n✅ Directorios accesibles: {len(found_dirs)}")
    
    return found_dirs


def scan_sensitive_files(page, base_url='https://www.lazada.com'):
    """Busca archivos sensibles expuestos"""
    
    print("\n" + "="*70)
    print(f"🔍 SENSITIVE FILE DISCOVERY: {base_url}")
    print("="*70)
    
    found_files = []
    
    print(f"\nTesting {len(SENSITIVE_FILES)} sensitive files...")
    
    for idx, filename in enumerate(SENSITIVE_FILES, 1):
        test_url = f"{base_url}/{filename}"
        
        try:
            print(f"   [{idx}/{len(SENSITIVE_FILES)}] /{filename}...", end='')
            
            page.get(test_url, timeout=5)
            time.sleep(0.3)
            
            # Verificar si el archivo existe
            status = page.run_js('window.performance?.getEntriesByType?.("navigation")?.[0]?.responseStatus || 200')
            
            if status == 200:
                # Verificar contenido
                content_preview = page.run_js('document.body.innerText.substring(0, 100)')
                
                print(f" 🚨 EXPUESTO!")
                print(f"       Preview: {content_preview[:50]}...")
                
                screenshot = f'sensitive_file_{filename.replace("/", "_").replace(".", "_")}_{int(time.time())}.png'
                page.get_screenshot(path=screenshot)
                
                found_files.append({
                    'file': filename,
                    'url': test_url,
                    'status': status,
                    'screenshot': screenshot,
                    'severity': 'CRITICAL'
                })
            else:
                print(" ❌")
                
        except Exception:
            print(" ❌")
    
    if found_files:
        print(f"\n🚨 ARCHIVOS SENSIBLES EXPUESTOS: {len(found_files)}")
    else:
        print("\n✅ No se encontraron archivos sensibles expuestos")
    
    return found_files


def deep_recon(page):
    """Reconnaissance exhaustivo"""
    
    all_findings = {
        'subdomains': [],
        'directories': [],
        'sensitive_files': []
    }
    
    # 1. Subdomain enumeration
    print("\n[FASE 1/3] Subdomain Enumeration")
    all_findings['subdomains'] = enumerate_subdomains(page)
    
    time.sleep(2)
    
    # 2. Directory bruteforcing
    print("\n[FASE 2/3] Directory Bruteforcing")
    all_findings['directories'] = brute_directories(page)
    
    time.sleep(2)
    
    # 3. Sensitive files
    print("\n[FASE 3/3] Sensitive File Discovery")
    all_findings['sensitive_files'] = scan_sensitive_files(page)
    
    return all_findings


def main():
    """Función principal"""
    
    print("="*70)
    print("🎯 LAZADA DEEP RECONNAISSANCE")
    print("   MODO: EXHAUSTIVO - Subdomain + Directory + Files")
    print("   Target: lazada.com")
    print("="*70)
    print(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    print("⚠️  NOTA:")
    print("   Este scan es EXHAUSTIVO:")
    print(f"   - ~{len(SUBDOMAIN_WORDLIST)} subdomain requests")
    print(f"   - ~{len(DIRECTORY_WORDLIST)} directory requests")
    print(f"   - ~{len(SENSITIVE_FILES)} sensitive file checks")
    print(f"   - Total: ~{len(SUBDOMAIN_WORDLIST) + len(DIRECTORY_WORDLIST) + len(SENSITIVE_FILES)} requests")
    print("   Tiempo estimado: 15-20 minutos\n")
    
    # Conectar
    print("[PASO 1] Conectando a Brave...")
    page = connect_brave()
    
    if not page:
        print("\n❌ Abre Brave e intenta de nuevo")
        return
    
    print("✅ Conectado\n")
    
    # Scan
    print("[PASO 2] Ejecutando deep reconnaissance...")
    findings = deep_recon(page)
    
    # Guardar
    print("\n[PASO 3] Guardando resultados...")
    output_file = f'lazada_deep_recon_{int(time.time())}.json'
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(findings, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Guardado en: {output_file}")
    
    # Resumen
    print("\n" + "="*70)
    print("📊 RESUMEN DEEP RECON")
    print("="*70)
    
    print(f"\n✅ Subdomains: {len(findings['subdomains'])}")
    for sub in findings['subdomains'][:10]:
        print(f"   → {sub['subdomain']}")
    
    print(f"\n✅ Directories: {len(findings['directories'])}")
    for dir in findings['directories'][:10]:
        print(f"   → {dir['path']} ({dir['status']})")
    
    if findings['sensitive_files']:
        print(f"\n🚨 ARCHIVOS SENSIBLES: {len(findings['sensitive_files'])}")
        for file in findings['sensitive_files']:
            print(f"   → {file['file']} - SEVERIDAD: {file['severity']}")
    
    print(f"\n📁 Detalles en: {output_file}")
    print("\n👋 Deep recon completado!\n")


if __name__ == "__main__":
    main()
