"""
🎯 LAZADA RECONNAISSANCE TOOL
Reconnaissance automatizado para Lazada.com

TARGET: https://www.lazada.com
PROGRAM: YesWeHack - Bounty hasta $10K USD

FUNCIONES:
1. Mapear endpoints públicos
2. Identificar parámetros de entrada
3. Detectar APIs expuestas
4. Analizar JavaScript
5. Encontrar funcionalidades sensibles
"""

import sys, io, subprocess, time, json, re
from datetime import datetime
from urllib.parse import urlparse, parse_qs

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
except ImportError:
    print("❌ DrissionPage no instalado: pip install DrissionPage")
    sys.exit(1)


def connect_brave():
    """Conecta a Brave"""
    tasklist = subprocess.run(['tasklist'], capture_output=True, text=True).stdout
    
    if 'brave.exe' not in tasklist:
        print("\n❌ Brave no está abierto")
        print("Abre Brave y ejecuta de nuevo")
        return None
    
    co = ChromiumOptions()
    co.set_browser_path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")
    
    try:
        return ChromiumPage(addr_or_opts=co)
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def recon_lazada(page):
    """Reconnaissance completo de Lazada"""
    
    print("\n" + "="*70)
    print("🔍 LAZADA RECONNAISSANCE")
    print("="*70)
    
    findings = {
        'endpoints': [],
        'parameters': {},
        'apis': [],
        'forms': [],
        'cookies': [],
        'headers': {},
        'js_files': [],
        'sensitive_data': []
    }
    
    # 1. Cargar página principal
    print("\n[1/7] Cargando Lazada.com...")
    try:
        page.get('https://www.lazada.com', timeout=15)
        time.sleep(4)
        
        print(f"   ✅ Cargado: {page.title}")
        
        # Screenshot
        page.get_screenshot(path=f'lazada_main_{int(time.time())}.png')
        
    except Exception as e:
        print(f"   ⚠️ Error: {e}")
        return findings
    
    # 2. Extraer endpoints
    print("\n[2/7] Mapeando endpoints...")
    endpoints = page.run_js('''
        (() => {
            const endpoints = new Set();
            
            // Links
            document.querySelectorAll('a[href]').forEach(a => {
                try {
                    const url = new URL(a.href);
                    if (url.hostname.includes('lazada')) {
                        endpoints.add(url.pathname);
                    }
                } catch(e) {}
            });
            
            // Forms
            document.querySelectorAll('form[action]').forEach(form => {
                endpoints.add(form.action);
            });
            
            return Array.from(endpoints).slice(0, 50);
        })()
    ''')
    
    if endpoints:
        findings['endpoints'] = endpoints
        print(f"   ✅ Encontrados {len(endpoints)} endpoints")
        
        # Categorizar
        categories = {
            'product': [],
            'cart': [],
            'checkout': [],
            'user': [],
            'search': [],
            'other': []
        }
        
        for ep in endpoints:
            ep_lower = ep.lower()
            if 'product' in ep_lower or 'item' in ep_lower:
                categories['product'].append(ep)
            elif 'cart' in ep_lower or 'basket' in ep_lower:
                categories['cart'].append(ep)
            elif 'checkout' in ep_lower or 'payment' in ep_lower:
                categories['checkout'].append(ep)
            elif 'user' in ep_lower or 'account' in ep_lower or 'profile' in ep_lower:
                categories['user'].append(ep)
            elif 'search' in ep_lower:
                categories['search'].append(ep)
            else:
                categories['other'].append(ep)
        
        print("\n   📊 Por categoría:")
        for cat, eps in categories.items():
            if eps:
                print(f"      {cat}: {len(eps)} endpoints")
                for ep in eps[:3]:
                    print(f"         → {ep}")
    
    # 3. Extraer parámetros GET/POST
    print("\n[3/7] Identificando parámetros...")
    params = page.run_js('''
        (() => {
            const params = {};
            
            // Params de URLs
            document.querySelectorAll('a[href]').forEach(a => {
                try {
                    const url = new URL(a.href);
                    url.searchParams.forEach((value, key) => {
                        if (!params[key]) params[key] = [];
                        params[key].push(value);
                    });
                } catch(e) {}
            });
            
            // Params de forms
            document.querySelectorAll('input, select, textarea').forEach(input => {
                const name = input.name || input.id;
                if (name && !params[name]) {
                    params[name] = [input.type || 'text'];
                }
            });
            
            return params;
        })()
    ''')
    
    if params:
        findings['parameters'] = params
        print(f"   ✅ {len(params)} parámetros únicos:")
        
        # Parámetros interesantes
        interesting = []
        for param in params.keys():
            param_lower = param.lower()
            if any(kw in param_lower for kw in ['user', 'id', 'price', 'auth', 'token', 'key', 'admin', 'role']):
                interesting.append(param)
        
        if interesting:
            print(f"   🎯 Parámetros sensibles encontrados:")
            for p in interesting[:10]:
                print(f"      → {p}")
    
    # 4. Buscar APIs
    print("\n[4/7] Detectando APIs...")
    apis = page.run_js('''
        (() => {
            const apis = [];
            const scripts = Array.from(document.querySelectorAll('script'));
            
            scripts.forEach(script => {
                const content = script.textContent || script.innerHTML || '';
                
                // Buscar URLs de API
                const apiPatterns = [
                    /https?:\\/\\/[\\w\\-.]+(api|graphql|rest)[\\w\\-.\\/]*/gi,
                    /"(\/api[\\w\\-.\\/]*)"/gi,
                    /"(\/graphql[\\w\\-.\\/]*)"/gi
                ];
                
                apiPatterns.forEach(pattern => {
                    const matches = content.match(pattern);
                    if (matches) {
                        apis.push(...matches);
                    }
                });
            });
            
            return [...new Set(apis)].slice(0, 20);
        })()
    ''')
    
    if apis:
        findings['apis'] = apis
        print(f"   ✅ APIs encontradas: {len(apis)}")
        for api in apis[:10]:
            print(f"      → {api}")
    
    # 5. Analizar formularios
    print("\n[5/7] Analizando formularios...")
    forms = page.run_js('''
        (() => {
            const forms = [];
            
            document.querySelectorAll('form').forEach(form => {
                const inputs = [];
                form.querySelectorAll('input, select, textarea').forEach(input => {
                    inputs.push({
                        name: input.name || input.id || 'unnamed',
                        type: input.type || input.tagName.toLowerCase()
                    });
                });
                
                forms.push({
                    action: form.action || window.location.href,
                    method: form.method || 'GET',
                    inputs: inputs
                });
            });
            
            return forms;
        })()
    ''')
    
    if forms:
        findings['forms'] = forms
        print(f"   ✅ {len(forms)} formularios encontrados")
        for idx, form in enumerate(forms[:5], 1):
            print(f"      Form {idx}: {form['method']} → {form['action'][:60]}")
            print(f"         Inputs: {len(form['inputs'])}")
    
    # 6. Extraer archivos JavaScript
    print("\n[6/7] Listando archivos JavaScript...")
    js_files = page.run_js('''
        (() => {
            const files = [];
            document.querySelectorAll('script[src]').forEach(script => {
                files.push(script.src);
            });
            return files.slice(0, 30);
        })()
    ''')
    
    if js_files:
        findings['js_files'] = js_files
        print(f"   ✅ {len(js_files)} archivos JS")
        
        # Buscar archivos interesantes
        interesting_js = [f for f in js_files if any(kw in f.lower() for kw in ['checkout', 'payment', 'auth', 'admin', 'api'])]
        if interesting_js:
            print(f"   🎯 Archivos JS interesantes:")
            for js in interesting_js[:5]:
                print(f"      → {js}")
    
    # 7. Navegar a páginas clave
    print("\n[7/7] Explorando páginas clave...")
    
    key_pages = [
        ('https://www.lazada.com/products', 'Productos'),
        ('https://cart.lazada.com', 'Carrito'),
        ('https://my.lazada.com', 'Mi Cuenta')
    ]
    
    for url, name in key_pages:
        try:
            print(f"\n   🔍 Explorando: {name}")
            page.get(url, timeout=10)
            time.sleep(2)
            
            # Screenshot
            page.get_screenshot(path=f'lazada_{name.lower().replace(" ", "_")}_{int(time.time())}.png')
            
            # Extraer info específica
            info = page.run_js('''
                (() => {
                    return {
                        title: document.title,
                        forms: document.querySelectorAll('form').length,
                        inputs: document.querySelectorAll('input').length,
                        buttons: document.querySelectorAll('button').length
                    };
                })()
            ''')
            
            print(f"      Título: {info.get('title', 'N/A')}")
            print(f"      Forms: {info.get('forms', 0)}, Inputs: {info.get('inputs', 0)}")
            
        except Exception as e:
            print(f"      ⚠️ Error: {e}")
    
    return findings


def save_findings(findings):
    """Guardar hallazgos en JSON"""
    
    output_file = f'lazada_recon_{int(time.time())}.json'
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(findings, f, indent=2, ensure_ascii=False)
    
    return output_file


def main():
    """Función principal"""
    
    print("="*70)
    print("🎯 LAZADA RECONNAISSANCE TOOL")
    print("   Target: www.lazada.com")
    print("   Program: YesWeHack - Bounty hasta $10K USD")
    print("="*70)
    print(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Conectar
    print("[PASO 1] Conectando a Brave...")
    page = connect_brave()
    
    if not page:
        return
    
    print("✅ Conectado\n")
    
    # Reconnaissance
    print("[PASO 2] Ejecutando reconnaissance...")
    findings = recon_lazada(page)
    
    # Guardar
    print("\n[PASO 3] Guardando resultados...")
    output_file = save_findings(findings)
    print(f"✅ Guardado en: {output_file}")
    
    # Resumen
    print("\n" + "="*70)
    print("📊 RESUMEN DE RECONNAISSANCE")
    print("="*70)
    print(f"\n✅ Endpoints encontrados: {len(findings['endpoints'])}")
    print(f"✅ Parámetros únicos: {len(findings['parameters'])}")
    print(f"✅ APIs detectadas: {len(findings['apis'])}")
    print(f"✅ Formularios: {len(findings['forms'])}")
    print(f"✅ Archivos JS: {len(findings['js_files'])}")
    
    print(f"\n📁 Resultados en: {output_file}")
    print("\n🎯 Próximos pasos:")
    print("1. Revisar el JSON con todos los hallazgos")
    print("2. Ejecutar XSS scanner en endpoints encontrados")
    print("3. Testear IDOR en parámetros sensibles (user_id, order_id, etc)")
    print("4. Analizar lógica de negocio en checkout/payment")
    
    print("\n⏰ Navegador permanece abierto")
    print("   Presiona CTRL+C para salir\n")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n👋 ¡Reconnaissance completado!")


if __name__ == "__main__":
    main()
