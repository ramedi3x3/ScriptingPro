"""
⚡ CONFIGURADOR RÁPIDO
Configura las herramientas con el token y Project ID
"""

print("="*70)
print("⚡ CONFIGURACIÓN FINAL")
print("="*70)

# Token ya lo tenemos
TOKEN = "glpat-iltl1dsjjj-2ABaMJKWn7G86MQp1OmttczIwCw.01.1217gx9x9"

print(f"\n✅ Token: {TOKEN[:30]}...{TOKEN[-10:]}\n")

# Ahora necesitamos Project ID
print("="*70)
print("📋 OBTENER PROJECT ID")
print("="*70)

print("""
Ve a tu proyecto y obtén el Project ID:

1. Abre: https://gitlab.com/mrnoboddy/ramedivenus-project
2. Click en "Settings" (menú izquierdo)
3. Click en "General"  
4. Busca "Project ID" (es un número)
5. Cópialo

""")

project_id = input("📝 Project ID: ").strip()

if not project_id or not project_id.isdigit():
    print("\n⚠️ Debe ser un número")
    project_id = input("Intenta de nuevo: ").strip()

print(f"\n✅ Project ID: {project_id}\n")

# Configurar scripts
print("="*70)
print("🔧 CONFIGURANDO SCRIPTS")
print("="*70)

import re

scripts = {
    'GitLabHunt/gitlab_ssrf_tester.py': 'SSRF Tester',
    'GitLabHunt/gitlab_upload_tester.py': 'Upload Tester'
}

for script_path, name in scripts.items():
    print(f"\n📝 {name}...")
    
    try:
        with open(script_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Reemplazar credenciales
        content = re.sub(r'token = None.*', f'token = "{TOKEN}"', content)
        content = re.sub(r'project_id = None.*', f'project_id = "{project_id}"', content)
        
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"   ✅ Configurado")
    except Exception as e:
        print(f"   ❌ Error: {e}")

# Guardar credenciales
with open('GitLabHunt/credentials.txt', 'w') as f:
    f.write(f"PROJECT_ID={project_id}\n")
    f.write(f"TOKEN={TOKEN}\n")

print("\n💾 Credenciales guardadas en: GitLabHunt/credentials.txt\n")

# Resumen
print("="*70)
print("✅ ¡CONFIGURACIÓN COMPLETA!")
print("="*70)

print(f"""
📊 Credenciales configuradas:
   - Project ID: {project_id}
   - Token: {TOKEN[:30]}...{TOKEN[-10:]}

🚀 Herramientas listas:
   ✅ gitlab_ssrf_tester.py
   ✅ gitlab_upload_tester.py

""")

# Ejecutar tests
run = input("¿Ejecutar tests AHORA? (s/n): ").strip().lower()

if run == 's':
    import subprocess
    
    print("\n" + "="*70)
    print("🔥 SSRF TESTING - WEBHOOKS")
    print("="*70)
    print("Testing: AWS Metadata, Redis, PostgreSQL, Network Scan\n")
    
    subprocess.run(['python', 'GitLabHunt/gitlab_ssrf_tester.py'])
    
    print("\n" + "="*70)
    print("📁 FILE UPLOAD TESTING")
    print("="*70)
    print("Testing: SVG XSS, Path Traversal, Polyglots\n")
    
    subprocess.run(['python', 'GitLabHunt/gitlab_upload_tester.py'])
    
    print("\n" + "="*70)
    print("✅ TESTS COMPLETADOS")
    print("="*70)
    print("\n📊 Revisa los reportes en GitLabHunt/\n")
else:
    print("\n👍 Ejecuta cuando quieras:")
    print("   python GitLabHunt\\gitlab_ssrf_tester.py")
    print("   python GitLabHunt\\gitlab_upload_tester.py\n")
