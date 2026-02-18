"""
Testing automatizado IDOR y vulnerabilidades en DoorDash
Con sesión autenticada del usuario
"""

from playwright.sync_api import sync_playwright
import time
import json

def test_doordash_vulnerabilities():
    """Conectar al Chrome ya autenticado y buscar vulnerabilidades"""
    
    print("\n🎯 INICIANDO TESTING AUTOMATIZADO")
    print("="*70)
    
    playwright = sync_playwright().start()
    
    try:
        # Conectar al Chrome que ya está corriendo
        browser = playwright.chromium.connect_over_cdp('http://localhost:9222')
        context = browser.contexts[0]
        page = context.pages[0]
        
        print(f"✅ Conectado - URL actual: {page.url}")
        
        findings = []
        
        # TEST 1: Inspeccionar Network Requests
        print("\n[*] TEST 1: Analizando requests de red...")
        
        # Interceptar requests
        def log_request(request):
            if '/api/' in request.url or '/graphql' in request.url:
                print(f"  → API Call: {request.method} {request.url[:100]}")
        
        page.on('request', log_request)
        
        # Hacer scroll para generar requests
        page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
        time.sleep(2)
        
        # TEST 2: Buscar en localStorage/sessionStorage
        print("\n[*] TEST 2: Inspeccionando localStorage...")
        
        local_storage = page.evaluate('''() => {
            let storage = {};
            for (let i = 0; i < localStorage.length; i++) {
                let key = localStorage.key(i);
                storage[key] = localStorage.getItem(key);
            }
            return storage;
        }''')
        
        # Buscar tokens/secrets
        for key, value in local_storage.items():
            if any(keyword in key.lower() for keyword in ['token', 'secret', 'api', 'key']):
                print(f"  ⚠️  Encontrado en localStorage: {key}")
                findings.append({
                    'type': 'Sensitive Data in localStorage',
                    'key': key,
                    'severity': 'MEDIUM'
                })
        
        # TEST 3: Inspeccionar código JavaScript
        print("\n[*] TEST 3: Buscando endpoints en JavaScript...")
        
        scripts = page.evaluate('''() => {
            return Array.from(document.querySelectorAll('script'))
                .map(s => s.src || 'inline')
                .filter(src => src !== 'inline');
        }''')
        
        print(f"  → {len(scripts)} scripts externos encontrados")
        
        # TEST 4: Probar acceso a endpoints comunes
        print("\n[*] TEST 4: Testing endpoints API...")
        
        api_endpoints = [
            '/api/v1/consumer/me',
            '/api/v1/consumer/orders',
            '/api/v1/consumer/addresses',
            '/api/v1/consumer/payment_methods',
            '/api/v2/consumer/profile',
            '/api/v1/store/nearby',
        ]
        
        for endpoint in api_endpoints:
            url = f"https://www.doordash.com{endpoint}"
            try:
                response = page.request.get(url)
                status = response.status
                
                if status == 200:
                    print(f"  ✓ {endpoint} - {status} OK")
                    try:
                        data = response.json()
                        print(f"    → Response size: {len(str(data))} chars")
                    except:
                        pass
                elif status == 403:
                    print(f"  ✗ {endpoint} - 403 Forbidden")
                else:
                    print(f"  ? {endpoint} - {status}")
                
                time.sleep(0.5)
            except Exception as e:
                print(f"  ✗ {endpoint} - Error: {str(e)[:50]}")
        
        # TEST 5: IDOR en orders (si hay alguna orden visible)
        print("\n[*] TEST 5: Buscando órdenes para IDOR testing...")
        
        # Intentar navegar a orders
        try:
            page.goto('https://www.doordash.com/orders/', wait_until='load', timeout=10000)
            time.sleep(2)
            
            # Buscar IDs de órdenes en la página
            order_ids = page.evaluate('''() => {
                const orderElements = document.querySelectorAll('[data-anchor-id*="order"], [href*="/orders/"]');
                return Array.from(orderElements)
                    .map(el => el.getAttribute('href') || el.getAttribute('data-anchor-id'))
                    .filter(id => id && id.includes('/orders/'))
                    .map(href => href.split('/orders/')[1]?.split('?')[0])
                    .filter(id => id);
            }''')
            
            if order_ids and len(order_ids) > 0:
                print(f"  → Encontradas {len(order_ids)} órdenes")
                print(f"  → Ejemplo de ID: {order_ids[0]}")
                
                # Probar modificar el ID (IDOR test básico)
                test_id = str(int(order_ids[0]) + 1) if order_ids[0].isdigit() else order_ids[0]
                print(f"  → Testing acceso a orden modificada: {test_id}")
                
            else:
                print("  → No se encontraron órdenes en el historial")
        
        except Exception as e:
            print(f"  ✗ No se pudo acceder a /orders/: {str(e)[:50]}")
        
        # TEST 6: GraphQL Introspection
        print("\n[*] TEST 6: Testing GraphQL...")
        
        try:
            introspection_query = {
                "query": "{ __schema { types { name } } }"
            }
            
            response = page.request.post(
                'https://www.doordash.com/graphql',
                data=introspection_query
            )
            
            if response.status == 200:
                print("  ⚠️  GraphQL introspection podría estar habilitado")
                findings.append({
                    'type': 'GraphQL Introspection',
                    'severity': 'LOW',
                    'note': 'Requiere verificación manual'
                })
            else:
                print(f"  ✓ GraphQL introspection bloqueado ({response.status})")
        
        except Exception as e:
            print(f"  ✗ GraphQL no accessible: {str(e)[:50]}")
        
        # RESUMEN
        print("\n" + "="*70)
        print("📊 RESUMEN DE TESTING")
        print("="*70)
        
        if findings:
            print(f"\n🎯 {len(findings)} Hallazgos potenciales:")
            for i, finding in enumerate(findings, 1):
                print(f"\n[{i}] {finding['type']}")
                print(f"    Severity: {finding.get('severity', 'N/A')}")
                if 'note' in finding:
                    print(f"    Note: {finding['note']}")
            
            # Guardar
            with open('doordash_findings.json', 'w') as f:
                json.dump(findings, f, indent=2)
            print(f"\n💾 Guardado en: doordash_findings.json")
        
        else:
            print("\n✓ No se encontraron vulnerabilidades obvias")
            print("  Recomendación: Testing manual más profundo")
        
        print("\n" + "="*70)
        print("✅ Testing automático completado")
        print("   El navegador sigue abierto para testing manual")
        

        
    except Exception as e:
        print(f"\n❌ Error: {e}")
    
    finally:
        print("\nPresiona CTRL+C en la otra terminal para cerrar Chrome")


if __name__ == "__main__":
    test_doordash_vulnerabilities()
