"""
🔬 GITLAB GRAPHQL - VERIFICACIÓN REAL
Prueba si realmente podemos extraer datos sensibles
"""
import sys, io, requests, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def banner():
    print("="*70)
    print("🔬 GRAPHQL VERIFICATION - ¿Falso positivo?")
    print("="*70)
    print("Objetivo: Verificar si introspection = explotación real\n")

def test_introspection():
    """Test 1: Introspection (lo que ya sabemos que funciona)"""
    print("[TEST 1] Introspection Query")
    print("="*70)
    
    query = {"query": "{ __schema { types { name } } }"}
    
    r = requests.post(
        'https://gitlab.com/api/graphql',
        json=query,
        headers={'Content-Type': 'application/json'}
    )
    
    if r.status_code == 200:
        data = r.json()
        if '__schema' in data.get('data', {}):
            types_count = len(data['data']['__schema']['types'])
            print(f"✅ Introspection ENABLED: {types_count} types")
            print("   → Esto confirma que podemos VER el schema")
            return True
    
    print("❌ Introspection blocked")
    return False

def test_data_extraction():
    """Test 2: ¿Podemos extraer datos SIN autenticación?"""
    print("\n[TEST 2] Data Extraction Without Auth")
    print("="*70)
    
    queries = [
        {
            'name': 'Current User',
            'query': '{ currentUser { id username email name } }'
        },
        {
            'name': 'All Users',
            'query': '{ users { nodes { id username email } } }'
        },
        {
            'name': 'Projects',
            'query': '{ projects(first: 5) { nodes { id name fullPath } } }'
        },
        {
            'name': 'Groups',
            'query': '{ groups(first: 5) { nodes { id name fullPath } } }'
        }
    ]
    
    exploitable = []
    
    for test in queries:
        print(f"\n📝 Testing: {test['name']}")
        
        r = requests.post(
            'https://gitlab.com/api/graphql',
            json={'query': test['query']},
            headers={'Content-Type': 'application/json'}
        )
        
        if r.status_code == 200:
            data = r.json()
            
            # Check for errors (auth required)
            if 'errors' in data:
                print(f"   🔒 Auth Required: {data['errors'][0].get('message', 'Unknown')}")
            else:
                # Check if we got actual data
                has_data = bool(data.get('data'))
                if has_data and data['data'] != {}:
                    print(f"   🚨 DATA LEAKED! No auth required!")
                    print(f"   Data: {json.dumps(data['data'], indent=2)[:200]}...")
                    exploitable.append(test['name'])
                else:
                    print(f"   ✅ Returns empty (secure)")
    
    return exploitable

def test_sensitive_queries():
    """Test 3: Queries sensibles específicas"""
    print("\n[TEST 3] Sensitive Field Queries")
    print("="*70)
    
    # Basado en los campos que encontramos
    sensitive_queries = [
        '{ currentUser { publicEmail privateProfile } }',
        '{ currentUser { authoredMergeRequests { nodes { title } } } }',
        '{ namespace(fullPath: "gitlab-org") { name description } }'
    ]
    
    exploits_found = []
    
    for query in sensitive_queries:
        print(f"\n📝 Query: {query[:50]}...")
        
        r = requests.post(
            'https://gitlab.com/api/graphql',
            json={'query': query},
            headers={'Content-Type': 'application/json'}
        )
        
        if r.status_code == 200:
            data = r.json()
            
            if 'errors' not in data and data.get('data'):
                print(f"   🚨 SUCCESS! Got data without auth")
                exploits_found.append(query)
            else:
                print(f"   🔒 Blocked: {data.get('errors', [{}])[0].get('message', 'N/A')}")
    
    return exploits_found

def verdict(introspection_works, data_leaks, sensitive_leaks):
    """Veredicto final"""
    print("\n" + "="*70)
    print("⚖️  VEREDICTO FINAL")
    print("="*70)
    
    if not introspection_works:
        print("\n❌ FALSE POSITIVE")
        print("   Introspection no está realmente habilitado")
        print("   Severidad: NONE\n")
        return "FALSE_POSITIVE"
    
    if data_leaks or sensitive_leaks:
        print("\n🚨 VULNERABILIDAD REAL!")
        print(f"   Introspection: ✅ Enabled")
        print(f"   Data leaks: {len(data_leaks)} found")
        print(f"   Sensitive leaks: {len(sensitive_leaks)} found")
        print("\n   Severidad: HIGH")
        print("   Bounty estimado: $1,000 - $5,000")
        print("\n   ✅ REPORTABLE a HackerOne!\n")
        return "EXPLOITABLE"
    
    if introspection_works and not data_leaks:
        print("\n⚠️  INFORMACIÓN SIN EXPLOTACIÓN")
        print("   Introspection: ✅ Enabled")
        print("   Data leaks: ❌ None")
        print("\n   Severidad: INFO → LOW")
        print("   Bounty estimado: $0 - $500 (si acaso)")
        print("\n   Esto es una configuración común, NO una vulnerabilidad")
        print("   Muchas APIs GraphQL públicas tienen introspection habilitado")
        print("\n   ⚠️  Probablemente NO es reportable\n")
        return "INFO_ONLY"

def run():
    banner()
    
    # Test 1
    introspection = test_introspection()
    
    # Test 2
    data_leaks = test_data_extraction()
    
    # Test 3
    sensitive_leaks = test_sensitive_queries()
    
    # Veredicto
    result = verdict(introspection, data_leaks, sensitive_leaks)
    
    # Guardar resultado
    report = {
        'introspection_enabled': introspection,
        'data_leaks': data_leaks,
        'sensitive_leaks': sensitive_leaks,
        'verdict': result
    }
    
    with open('GitLabHunt/graphql_verification.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    print("💾 Report saved: GitLabHunt/graphql_verification.json\n")
    
    return result

if __name__ == "__main__":
    result = run()
    
    if result == "FALSE_POSITIVE":
        print("🎯 CONCLUSIÓN: Era un falso positivo")
        print("   → Pivotar a otros vectores de ataque\n")
    elif result == "INFO_ONLY":
        print("🎯 CONCLUSIÓN: Info disclosure pero no explotable")
        print("   → Documentar pero buscar vulnerabilidades más serias\n")
    elif result == "EXPLOITABLE":
        print("🎯 CONCLUSIÓN: ¡Vulnerabilidad real!")
        print("   → Preparar reporte completo para HackerOne\n")
