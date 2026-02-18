"""
👁️ VISUALIZADOR DE DATOS GRAPHQL
Herramienta interactiva para ver los datos obtenidos
"""
import sys, io, requests, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def show_available_data():
    """Muestra qué queries podemos hacer"""
    
    print("="*70)
    print("👁️ VISUALIZADOR DE DATOS GRAPHQL")
    print("="*70)
    print("\nQuerries disponibles para ejecutar:\n")
    
    queries = {
        '1': {
            'name': 'Proyectos Públicos',
            'query': '{ projects(first: 10) { nodes { name fullPath visibility webUrl } } }',
            'description': 'Lista los primeros 10 proyectos'
        },
        '2': {
            'name': 'Grupos',
            'query': '{ groups(first: 10) { nodes { name fullPath webUrl } } }',
            'description': 'Lista los primeros 10 grupos'
        },
        '3': {
            'name': 'Namespace GitLab',
            'query': '{ namespace(fullPath: "gitlab-org") { name description visibility } }',
            'description': 'Info del namespace gitlab-org'
        },
        '4': {
            'name': 'Usuario Actual',
            'query': '{ currentUser { username name email } }',
            'description': 'Datos del usuario actual (requiere auth)'
        },
        '5': {
            'name': 'Custom Query',
            'query': 'INPUT',
            'description': 'Ingresa tu propio query'
        }
    }
    
    for key, q in queries.items():
        print(f"{key}. {q['name']}")
        print(f"   {q['description']}")
        print()
    
    choice = input("Elige una opción (1-5): ").strip()
    
    if choice in queries:
        if choice == '5':
            print("\nIngresa tu GraphQL query:")
            query = input("> ")
        else:
            query = queries[choice]['query']
        
        return query
    
    return None

def execute_and_display(query):
    """Ejecuta query y muestra resultados bonitos"""
    
    print("\n" + "="*70)
    print("📡 EJECUTANDO QUERY...")
    print("="*70)
    print(f"\nQuery: {query}\n")
    
    r = requests.post(
        'https://gitlab.com/api/graphql',
        json={'query': query},
        headers={'Content-Type': 'application/json'},
        timeout=10
    )
    
    print(f"Status: {r.status_code}\n")
    
    if r.status_code == 200:
        data = r.json()
        
        # Pretty print
        print("="*70)
        print("📊 RESPUESTA")
        print("="*70)
        print(json.dumps(data, indent=2, ensure_ascii=False))
        
        # Guardar
        with open('GitLabHunt/last_query_result.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Guardado: GitLabHunt/last_query_result.json")
        
        return data
    else:
        print(f"❌ Error: {r.status_code}")
        print(r.text)
        return None

def run_interactive():
    """Modo interactivo"""
    
    while True:
        query = show_available_data()
        
        if not query:
            print("Opción inválida")
            continue
        
        execute_and_display(query)
        
        again = input("\n¿Otra query? (s/n): ").strip().lower()
        if again != 's':
            break
    
    print("\n👋 ¡Hasta luego!")

if __name__ == "__main__":
    run_interactive()
