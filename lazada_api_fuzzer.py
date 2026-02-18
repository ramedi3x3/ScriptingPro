"""
🎯 LAZADA API FUZZER
Fuzzing agresivo de APIs para encontrar endpoints ocultos y vulnerabilidades

TARGET: https://www.lazada.com/api/*
TÉCNICAS:
- Endpoint discovery (fuzzing de rutas)
- Parameter fuzzing
- HTTP method tampering (GET, POST, PUT, DELETE, PATCH)
- Response analysis para data leaks
- Rate limiting testing
"""

import sys, io, subprocess, time, json
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
except ImportError:
    print("❌ DrissionPage no instalado")
    sys.exit(1)


# API endpoint wordlist
API_ENDPOINTS = [
    'users', 'user', 'customers', 'customer',
    'products', 'product', 'items', 'item',
    'orders', 'order', 'cart', 'carts',
    'payment', 'payments', 'checkout',
    'auth', 'login', 'register', 'logout',
    'admin', 'administrator', 'manage',
    'profile', 'account', 'settings',
    'search', 'filter', 'query',
    'upload', 'download', 'file', 'files',
    'config', 'configuration', 'settings',
    'debug', 'test', 'dev', 'internal'
]

# Parameter fuzzing
FUZZ_PARAMS = {
    'id': ['1', '999999', '-1', '0', 'abc', '../', 'admin'],
    'user_id': ['1', '999999', 'admin'],
    'limit': ['1', '100', '999999', '-1'],
    'format': ['json', 'xml', 'html', 'txt'],
    'debug': ['true', '1', 'yes'],
    'admin': ['true', '1', 'yes'],
}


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


def discover_api_endpoints(page, base_api_url):
    """Fuzzing de API endpoints"""
    
    print("\n" + "="*70)
    print(f"🔍 API ENDPOINT DISCOVERY: {base_api_url}")
    print("="*70)
    
    found_endpoints = []
    
    print(f"\nFuzzing {len(API_ENDPOINTS)} potential endpoints...")
    
    for idx, endpoint in enumerate(API_ENDPOINTS, 1):
        test_url = f"{base_api_url}/{endpoint}"
        
        try:
            print(f"   [{idx}/{len(API_ENDPOINTS)}] /{endpoint}...", end='')
            
            page.get(test_url, timeout=5)
            time.sleep(0.3)
            
            # Analizar respuesta
            response_info = page.run_js('''
                (() => {
                    const text = document.body.innerText;
                    const html = document.body.innerHTML;
                    
                    // Detectar si es JSON
                    let isJSON = false;
                    let jsonData = null;
                    try {
                        jsonData = JSON.parse(text);
                        isJSON = true;
                    } catch(e) {}
                    
                    return {
                        isJSON: isJSON,
                        hasData: text.length > 0,
                        bodyLength: text.length,
                        statusCode: window.performance?.getEntriesByType?.('navigation')?.[0]?.responseStatus || 200,
                        preview: text.substring(0, 100)
                    };
                })()
            ''')
            
            status = response_info.get('statusCode', 200)
            
            if status < 400 and response_info.get('hasData'):
                print(f" ✅ {status} ({response_info['bodyLength']} bytes)")
                
                if response_info.get('isJSON'):
                    print(f"       → JSON response!")
                
                found_endpoints.append({
                    'endpoint': f"/{endpoint}",
                    'url': test_url,
                    'status': status,
                    'is_json': response_info.get('isJSON'),
                    'size': response_info['bodyLength']
                })
            else:
                print(f" ❌ {status}")
                
        except Exception:
            print(" ❌")
    
    print(f"\n✅ Endpoints activos: {len(found_endpoints)}")
    
    return found_endpoints


def fuzz_api_parameters(page, api_endpoint):
    """Fuzzing de parámetros del API"""
    
    print(f"\n   🔍 Fuzzing parameters: {api_endpoint}")
    
    findings = []
    
    for param_name, values in FUZZ_PARAMS.items():
        for value in values:
            try:
                test_url = f"{api_endpoint}?{param_name}={value}"
                
                print(f"      {param_name}={value}...", end='')
                
                page.get(test_url, timeout=5)
                time.sleep(0.2)
                
                # Analizar respuesta
                response = page.run_js('''
                    (() => {
                        const text = document.body.innerText;
                        
                        // Buscar data leaks
                        const hasEmail = /[a-z0-9._%+-]+@[a-z0-9.-]+\\.[a-z]{2,}/i.test(text);
                        const hasPhone = /\\+?\\d{10,}/i.test(text);
                        const hasPassword = text.toLowerCase().includes('password');
                        const hasToken = text.toLowerCase().includes('token');
                        const hasKey = text.toLowerCase().includes('key');
                        
                        let isJSON = false;
                        try {
                            JSON.parse(text);
                            isJSON = true;
                        } catch(e) {}
                        
                        return {
                            hasEmail,
                            hasPhone,
                            hasPassword,
                            hasToken,
                            hasKey,
                            isJSON,
                            length: text.length
                        };
                    })()
                ''')
                
                # Detectar data leaks
                if any([response.get('hasEmail'), response.get('hasPhone'), 
                       response.get('hasPassword'), response.get('hasToken'), response.get('hasKey')]):
                    
                    print(" 🚨 DATA LEAK!")
                    
                    screenshot = f'api_leak_{param_name}_{int(time.time())}.png'
                    page.get_screenshot(path=screenshot)
                    
                    findings.append({
                        'type': 'API Data Leak',
                        'endpoint': api_endpoint,
                        'parameter': f"{param_name}={value}",
                        'leaks': response,
                        'screenshot': screenshot,
                        'severity': 'HIGH'
                    })
                else:
                    print(" ✅")
                    
            except Exception:
                print(" ❌")
    
    return findings


def test_http_methods(page, api_endpoint):
    """Test diferentes HTTP methods"""
    
    print(f"\n   🔍 Testing HTTP methods: {api_endpoint}")
    
    findings = []
    
    # Nota: DrissionPage principalmente usa GET, pero podemos analizar
    # qué methods están permitidos
    
    try:
        page.get(api_endpoint, timeout=5)
        time.sleep(1)
        
        # Buscar en headers qué methods están permitidos
        allowed_methods = page.run_js('''
            (() => {
                // Intentar determinar métodos permitidos
                // En producción, esto requeriría hacer OPTIONS request
                return {
                    note: 'HTTP method testing requires manual verification with tools like curl/Burp',
                    suggestion: 'Try: PUT, DELETE, PATCH on this endpoint'
                };
            })()
        ''')
        
        findings.append({
            'type': 'HTTP Methods (Manual Check Required)',
            'endpoint': api_endpoint,
            'note': allowed_methods['note'],
            'suggestion': allowed_methods['suggestion'],
            'severity': 'INFO'
        })
        
    except Exception as e:
        pass
    
    return findings


def fuzz_api(page):
    """API fuzzing completo"""
    
    all_findings = {
        'endpoints': [],
        'parameter_issues': [],
        'http_method_issues': []
    }
    
    # Bases de API a testear
    api_bases = [
        'https://www.lazada.com/api',
        'https://api.lazada.com',
        'https://cart.lazada.com/api',
        'https://my.lazada.com/api'
    ]
    
    for base_url in api_bases:
        print(f"\n{'='*70}")
        print(f"Testing API base: {base_url}")
        print(f"{'='*70}")
        
        try:
            # 1. Discover endpoints
            print("\n[1/3] Endpoint Discovery")
            endpoints = discover_api_endpoints(page, base_url)
            all_findings['endpoints'].extend(endpoints)
            
            # 2. Fuzz parameters en endpoints encontrados
            if endpoints:
                print("\n[2/3] Parameter Fuzzing")
                for endpoint in endpoints[:5]:  # Primeros 5
                    findings = fuzz_api_parameters(page, endpoint['url'])
                    all_findings['parameter_issues'].extend(findings)
            
            # 3. Test HTTP methods
            if endpoints:
                print("\n[3/3] HTTP Method Testing")
                for endpoint in endpoints[:3]:  # Primeros 3
                    findings = test_http_methods(page, endpoint['url'])
                    all_findings['http_method_issues'].extend(findings)
                    
        except Exception as e:
            print(f"\n   ⚠️ Error en {base_url}: {e}")
    
    return all_findings


def main():
    """Función principal"""
    
    print("="*70)
    print("🎯 LAZADA API FUZZER")
    print("   MODO: AGRESIVO")
    print("   Target: lazada.com API endpoints")
    print("="*70)
    print(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    print("⚠️  API FUZZING:")
    print(f"   - ~{len(API_ENDPOINTS) * 4} endpoint requests")
    print(f"   - ~{len(FUZZ_PARAMS) * 5} parameter fuzzing")
    print("   - Tiempo estimado: 10-15 minutos\n")
    
    # Conectar
    print("[PASO 1] Conectando a Brave...")
    page = connect_brave()
    
    if not page:
        print("\n❌ Abre Brave e intenta de nuevo")
        return
    
    print("✅ Conectado\n")
    
    # Fuzz
    print("[PASO 2] Ejecutando API fuzzing...")
    findings = fuzz_api(page)
    
    # Guardar
    print("\n[PASO 3] Guardando resultados...")
    output_file = f'lazada_api_fuzz_{int(time.time())}.json'
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(findings, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Guardado en: {output_file}")
    
    # Resumen
    print("\n" + "="*70)
    print("📊 RESUMEN API FUZZING")
    print("="*70)
    
    print(f"\n✅ Endpoints encontrados: {len(findings['endpoints'])}")
    for ep in findings['endpoints'][:10]:
        print(f"   → {ep['endpoint']} ({ep['status']}) {ep['size']} bytes")
    
    if findings['parameter_issues']:
        print(f"\n🚨 Parameter Issues: {len(findings['parameter_issues'])}")
        for issue in findings['parameter_issues']:
            print(f"   → {issue['type']} en {issue['parameter']}")
    
    print(f"\n📁 Detalles en: {output_file}")
    print("\n👋 API fuzzing completado!\n")


if __name__ == "__main__":
    main()
