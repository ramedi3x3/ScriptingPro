"""
📋 GUÍA MANUAL - CREA TU TOKEN
Sigue estos pasos mientras miras el navegador
"""

print("="*70)
print("📋 GUÍA MANUAL: CREAR TOKEN GITLAB")
print("="*70)

print("""
Estás en la página correcta. Ahora sigue estos pasos:

┌─────────────────────────────────────────┐
│ 1️⃣  SCROLL DOWN                         │
└─────────────────────────────────────────┘
   Baja en la página hasta ver el formulario
   "Add a personal access token"

┌─────────────────────────────────────────┐
│ 2️⃣  TOKEN NAME                          │
└─────────────────────────────────────────┘
   Token name: bug-bounty-testing

┌─────────────────────────────────────────┐
│ 3️⃣  EXPIRATION (opcional)               │
└─────────────────────────────────────────┘
   Déjalo en blanco o ponle 1 día

┌─────────────────────────────────────────┐
│ 4️⃣  SCOPES                              │
└─────────────────────────────────────────┘
   ✅ Marca SOLO el checkbox "api"

┌─────────────────────────────────────────┐
│ 5️⃣  CREAR                               │
└─────────────────────────────────────────┘
   Click en "Create personal access token"

┌─────────────────────────────────────────┐
│ 6️⃣  COPIAR TOKEN                        │
└─────────────────────────────────────────┘
   Aparecerá el token (glpat-...)
   ⚠️  CÓPIALO - solo se muestra UNA VEZ

""")

print("="*70)

token = input("Pega el token aquí (glpat-...): ").strip()

if not token or not token.startswith('glpat-'):
    print("\n❌ Token inválido\n")
    exit(1)

print(f"\n✅ Token recibido: {token[:30]}...{token[-10:]}\n")

# Ahora obtener Project ID
print("="*70)
print("📋 PASO 2: PROJECT ID")
print("="*70)

print("""
Ahora necesito el Project ID:

1. Ve a: https://gitlab.com/mrnoboddy/ramedivenus-project
2. Click en Settings (izquierda)
3. Click en General
4. Busca "Project ID" (es un número)
5. Cópialo

""")

project_id = input("Project ID: ").strip()

if not project_id or not project_id.isdigit():
    print("\n⚠️ Project ID debe ser un número\n")
    project_id = input("Intenta de nuevo: ").strip()

print(f"\n✅ Project ID: {project_id}\n")

# Configurar scripts
print("="*70)
print("🔧 CONFIGURANDO SCRIPTS")
print("="*70)

import re

scripts = [
    'GitLabHunt/gitlab_ssrf_tester.py',
    'GitLabHunt/gitlab_upload_tester.py'
]

for script in scripts:
    print(f"\n📝 {script}...")
    
    try:
        with open(script, 'r', encoding='utf-8') as f:
            content = f.read()
        
        content = re.sub(r'token = None.*', f'token = "{token}"', content)
        content = re.sub(r'project_id = None.*', f'project_id = "{project_id}"', content)
        
        with open(script, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"   ✅ Configurado")
    except Exception as e:
        print(f"   ❌ Error: {e}")

# Guardar
with open('GitLabHunt/credentials.txt', 'w') as f:
    f.write(f"PROJECT_ID={project_id}\n")
    f.write(f"TOKEN={token}\n")

print("\n💾 Credenciales guardadas\n")

# Final
print("="*70)
print("✅ ¡LISTO PARA TESTEAR!")
print("="*70)

print("""
🚀 AHORA EJECUTA LOS TESTS:

   python GitLabHunt\\gitlab_ssrf_tester.py
   python GitLabHunt\\gitlab_upload_tester.py

""")

run_now = input("¿Ejecutar tests AHORA? (s/n): ").strip().lower()

if run_now == 's':
    import subprocess
    
    print("\n" + "="*70)
    print("🔥 EJECUTANDO SSRF TESTER")
    print("="*70 + "\n")
    
    subprocess.run(['python', 'GitLabHunt/gitlab_ssrf_tester.py'])
    
    print("\n" + "="*70)
    print("📁 EJECUTANDO UPLOAD TESTER")
    print("="*70 + "\n")
    
    subprocess.run(['python', 'GitLabHunt/gitlab_upload_tester.py'])
    
    print("\n✅ ¡TESTS COMPLETADOS!\n")
else:
    print("\n👍 Ejecuta manualmente cuando quieras.\n")
