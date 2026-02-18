"""
🔍 VALIDACIÓN DE SEVERIDAD
¿Es realmente una vulnerabilidad o solo datos públicos?
"""
import sys, io, requests, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def banner():
    print("="*70)
    print("🔍 VALIDACIÓN: ¿Público o Privado?")
    print("="*70)
    print("Objetivo: Determinar si GraphQL expone datos privados\n")

def test_and_show_data():
    """Ejecuta queries y muestra los datos reales"""
    
    print("[1/3] QUERY: Public Projects")
    print("="*70)
    
    query1 = """
    {
      projects(first: 5) {
        nodes {
          id
          name
          fullPath
          visibility
          description
          webUrl
        }
      }
    }
    """
    
    r = requests.post(
        'https://gitlab.com/api/graphql',
        json={'query': query1},
        headers={'Content-Type': 'application/json'}
    )
    
    if r.status_code == 200:
        data = r.json()
        
        if 'data' in data and data['data'].get('projects'):
            projects = data['data']['projects']['nodes']
            
            print(f"\n✅ Obtenidos: {len(projects)} proyectos\n")
            
            for i, proj in enumerate(projects, 1):
                print(f"{i}. Nombre: {proj.get('name')}")
                print(f"   Path: {proj.get('fullPath')}")
                print(f"   Visibility: {proj.get('visibility')}")
                print(f"   URL: {proj.get('webUrl')}")
                desc = proj.get('description') or 'N/A'
                print(f"   Descripción: {desc[:50]}...")
                print()
            
            # VERIFICACIÓN CRÍTICA
            print("🔬 VALIDACIÓN:")
            public_count = sum(1 for p in projects if p.get('visibility') == 'public')
            private_count = sum(1 for p in projects if p.get('visibility') == 'private')
            
            print(f"   Públicos: {public_count}")
            print(f"   Privados: {private_count}")
            
            if private_count > 0:
                print(f"\n   🚨 VULNERABILIDAD: {private_count} proyecto(s) PRIVADO(S) expuesto(s)!")
                return True, projects
            else:
                print(f"\n   ✅ Solo proyectos públicos (esto es esperado)")
                return False, projects
    
    return False, []

def verify_web_access(projects):
    """Verifica si esos proyectos son accesibles en la web sin login"""
    
    print("\n[2/3] VERIFICACIÓN WEB")
    print("="*70)
    print("Comprobando si los proyectos son accesibles públicamente en web...\n")
    
    web_accessible = []
    web_forbidden = []
    
    for proj in projects[:3]:  # Solo primeros 3
        url = proj.get('webUrl')
        if not url:
            continue
            
        try:
            # Request sin autenticación
            r = requests.get(url, timeout=5, allow_redirects=False)
            
            if r.status_code == 200:
                print(f"✅ {proj.get('fullPath')}")
                print(f"   Web: Accesible sin login (200 OK)")
                web_accessible.append(proj)
            elif r.status_code == 404:
                print(f"🚨 {proj.get('fullPath')}")
                print(f"   Web: 404 (¡proyecto privado expuesto en GraphQL!)")
                web_forbidden.append(proj)
            elif r.status_code in [401, 403]:
                print(f"🚨 {proj.get('fullPath')}")
                print(f"   Web: {r.status_code} (requiere auth - ¡expuesto en GraphQL!)")
                web_forbidden.append(proj)
            else:
                print(f"ℹ️  {proj.get('fullPath')}")
                print(f"   Web: {r.status_code}")
            
            print()
        except:
            print(f"⚠️  {proj.get('fullPath')} - Error al verificar\n")
    
    return web_accessible, web_forbidden

def test_namespace_data():
    """Test namespace query (gitlab-org)"""
    
    print("[3/3] QUERY: Namespace Privado")
    print("="*70)
    
    query = """
    {
      namespace(fullPath: "gitlab-org") {
        id
        name
        path
        fullPath
        description
        visibility
      }
    }
    """
    
    r = requests.post(
        'https://gitlab.com/api/graphql',
        json={'query': query},
        headers={'Content-Type': 'application/json'}
    )
    
    if r.status_code == 200:
        data = r.json()
        
        if 'data' in data and data['data'].get('namespace'):
            ns = data['data']['namespace']
            
            print("\n✅ Namespace data obtenido:\n")
            print(f"   ID: {ns.get('id')}")
            print(f"   Name: {ns.get('name')}")
            print(f"   Path: {ns.get('fullPath')}")
            print(f"   Visibility: {ns.get('visibility')}")
            print(f"   Description: {ns.get('description', 'N/A')[:100]}...")
            
            # gitlab-org es público, así que esto es esperado
            print("\n🔬 VALIDACIÓN:")
            if ns.get('visibility') == 'public':
                print("   ✅ Namespace público (esperado)")
                return False
            else:
                print("   🚨 ¡Namespace privado expuesto!")
                return True
    
    return False

def final_verdict(has_private_projects, web_forbidden_projects):
    """Veredicto final con evidencia"""
    
    print("\n" + "="*70)
    print("⚖️  VEREDICTO FINAL")
    print("="*70)
    
    print("\n📊 RESUMEN DE HALLAZGOS:\n")
    
    if has_private_projects:
        print("🚨 VULNERABILIDAD CONFIRMADA: Proyectos PRIVADOS expuestos")
        print(f"   Cantidad: {len(web_forbidden_projects)} proyecto(s)")
        print("\n   Severidad: HIGH → CRITICAL")
        print("   Bounty estimado: $3,000 - $10,000")
        print("\n   ✅ DEFINITIVAMENTE reportable a HackerOne!")
    elif web_forbidden_projects:
        print("🚨 POSIBLE VULNERABILIDAD: Proyectos web-restringidos en GraphQL")
        print(f"   Cantidad: {len(web_forbidden_projects)} proyecto(s)")
        print("\n   Necesita investigación adicional")
        print("   Severidad: MEDIUM")
        print("   Bounty estimado: $1,000 - $3,000")
    else:
        print("⚠️  FALSO POSITIVO (probablemente)")
        print("   Todos los proyectos son PÚBLICOS")
        print("   GraphQL solo expone lo mismo que la web")
        print("\n   Severidad: INFO → LOW")
        print("   Bounty estimado: $0 - $100 (si acaso)")
        print("\n   ❌ Probablemente NO reportable")
        print("   Razón: Introspection habilitado NO es vulnerabilidad")
        print("          si solo expone datos públicos")
    
    print("\n💡 CONTEXTO IMPORTANTE:")
    print("   - GitLab es open-source y muchos proyectos SON públicos")
    print("   - GraphQL introspection es común en APIs públicas")
    print("   - Solo es vulnerabilidad si expone datos PRIVADOS sin auth")

def save_evidence(projects, web_accessible, web_forbidden):
    """Guardar evidencia completa"""
    
    evidence = {
        'graphql_projects': projects,
        'web_accessible': web_accessible,
        'web_forbidden': web_forbidden,
        'summary': {
            'total_graphql': len(projects),
            'web_accessible': len(web_accessible),
            'web_forbidden': len(web_forbidden),
            'vulnerability': len(web_forbidden) > 0
        }
    }
    
    with open('GitLabHunt/evidence_validation.json', 'w', encoding='utf-8') as f:
        json.dump(evidence, f, indent=2, ensure_ascii=False)
    
    print("\n💾 Evidencia guardada: GitLabHunt/evidence_validation.json")

def run():
    banner()
    
    # Test 1: Get projects via GraphQL
    has_private, projects = test_and_show_data()
    
    # Test 2: Verify web access
    web_accessible, web_forbidden = verify_web_access(projects)
    
    # Test 3: Namespace query
    namespace_private = test_namespace_data()
    
    # Final verdict
    final_verdict(has_private, web_forbidden)
    
    # Save evidence
    save_evidence(projects, web_accessible, web_forbidden)
    
    print("\n" + "="*70)
    print("✅ VALIDACIÓN COMPLETA")
    print("="*70)

if __name__ == "__main__":
    run()
