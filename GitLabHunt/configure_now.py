"""
⚡ CONFIGURADOR SIMPLE
Pega las credenciales y configura los scripts automáticamente
"""
import re

print("="*70)
print("⚡ CONFIGURADOR DE HERRAMIENTAS GITLAB")
print("="*70)

print("""
📋 NECESITO 2 COSAS:

1. PROJECT ID
   → Ve a tu proyecto: https://gitlab.com/mrnoboddy/ramedivenus-project/-/edit
   → Busca "Project ID" en la página
   → Cópialo (es un número como 12345678)

2. PERSONAL ACCESS TOKEN
   → Ve a: https://gitlab.com/-/profile/personal_access_tokens
   → Si ya creaste el token, cópialo
   → Si NO: 
     - Name: bug-bounty-testing
     - Scope: api (marcar checkbox)
     - Create personal access token
     - COPIA el token (glpat-...)

""")

# Pedir credenciales
project_id = input("📝 Project ID: ").strip()
token = input("🔑 Token (glpat-...): ").strip()

if not project_id or not token:
    print("\n❌ Credenciales vacías. Cancelando...\n")
    exit(1)

if not token.startswith('glpat-'):
    print("\n⚠️ El token no parece válido (debe empezar con 'glpat-')")
    proceed = input("¿Continuar de todos modos? (s/n): ").strip().lower()
    if proceed != 's':
        exit(1)

print("\n" + "="*70)
print("🔧 CONFIGURANDO SCRIPTS...")
print("="*70)

# Scripts a configurar
scripts = [
    'GitLabHunt/gitlab_ssrf_tester.py',
    'GitLabHunt/gitlab_upload_tester.py'
]

configured_count = 0

for script_path in scripts:
    print(f"\n📝 {script_path}...")
    
    try:
        # Leer
        with open(script_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Reemplazar token
        content = re.sub(
            r'token = None.*',
            f'token = "{token}"  # ✅ Configured',
            content
        )
        
        # Reemplazar project_id
        content = re.sub(
            r'project_id = None.*',
            f'project_id = "{project_id}"  # ✅ Configured',
            content
        )
        
        # Guardar
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"   ✅ Configurado")
        configured_count += 1
        
    except Exception as e:
        print(f"   ❌ Error: {e}")

# Guardar credenciales por separado
try:
    with open('GitLabHunt/credentials.txt', 'w') as f:
        f.write(f"PROJECT_ID={project_id}\n")
        f.write(f"TOKEN={token}\n")
    print(f"\n💾 Credenciales guardadas en: GitLabHunt/credentials.txt")
except:
    pass

print("\n" + "="*70)
print("✅ CONFIGURACIÓN COMPLETA")
print("="*70)

print(f"\n📊 Scripts configurados: {configured_count}/2")
print(f"   Project ID: {project_id}")
print(f"   Token: {token[:20]}...{token[-8:]}\n")

print("🚀 AHORA PUEDES EJECUTAR:")
print("   python GitLabHunt\\gitlab_ssrf_tester.py")
print("   python GitLabHunt\\gitlab_upload_tester.py\n")

# Preguntar si ejecutar ahora
run_now = input("¿Ejecutar los tests ahora? (s/n): ").strip().lower()

if run_now == 's':
    print("\n" + "="*70)
    print("🔥 EJECUTANDO SSRF TESTER")
    print("="*70 + "\n")
    
    import subprocess
    
    try:
        result = subprocess.run(
            ['python', 'GitLabHunt/gitlab_ssrf_tester.py'],
            text=True,
            timeout=60
        )
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n" + "="*70)
    print("📁 EJECUTANDO UPLOAD TESTER")
    print("="*70 + "\n")
    
    try:
        result = subprocess.run(
            ['python', 'GitLabHunt/gitlab_upload_tester.py'],
            text=True,
            timeout=60
        )
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n✅ Tests completados!\n")
else:
    print("\n👍 Ejecuta manualmente cuando estés listo.\n")
