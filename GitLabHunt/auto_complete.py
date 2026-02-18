"""
🚀 SOLUCIÓN DEFINITIVA
Obtiene el Project ID usando la API de GitLab con el token
"""
import requests, json, re

print("="*70)
print("🚀 OBTENIENDO PROJECT ID VÍA API")
print("="*70)

TOKEN = "glpat-iltl1dsjjj-2ABaMJKWn7G86MQp1OmttczIwCw.01.1217gx9x9"
PROJECT_PATH = "mrnoboddy/ramedivenus-project"

print(f"\n🔑 Token: {TOKEN[:30]}...")
print(f"📂 Proyecto: {PROJECT_PATH}\n")

# Usar la API de GitLab para obtener el Project ID
print("📡 Consultando API de GitLab...\n")

headers = {'PRIVATE-TOKEN': TOKEN}
url = f'https://gitlab.com/api/v4/projects/{PROJECT_PATH.replace("/", "%2F")}'

try:
    r = requests.get(url, headers=headers, timeout=10)
    
    if r.status_code == 200:
        data = r.json()
        project_id = data.get('id')
        
        print(f"✅ PROJECT ID OBTENIDO: {project_id}\n")
        print(f"📊 Info adicional:")
        print(f"   Nombre: {data.get('name')}")
        print(f"   Visibility: {data.get('visibility')}")
        print(f"   Created: {data.get('created_at')}\n")
        
    elif r.status_code == 404:
        print("❌ Proyecto no encontrado")
        print("   Verifica el path: mrnoboddy/ramedivenus-project\n")
        project_id = None
    elif r.status_code == 401:
        print("❌ Token inválido o expirado\n")
        project_id = None
    else:
        print(f"❌ Error {r.status_code}: {r.text}\n")
        project_id = None
        
except Exception as e:
    print(f"❌ Error: {e}\n")
    project_id = None

if not project_id:
    print("⚠️ No se pudo obtener automáticamente")
    print("\n💡 OPCIÓN MANUAL:")
    print("   Ve a: https://gitlab.com/mrnoboddy/ramedivenus-project/-/edit")
    print("   Busca 'Project ID' y cópialo\n")
   
    project_id = input("Ingresa Project ID manualmente: ").strip()

# Configurar scripts
print("\n" + "="*70)
print("🔧 CONFIGURANDO SCRIPTS")
print("="*70 + "\n")

scripts = {
    'GitLabHunt/gitlab_ssrf_tester.py': 'SSRF Tester',
    'GitLabHunt/gitlab_upload_tester.py': 'Upload Tester'
}

for script_path, name in scripts.items():
    print(f"📝 {name}...")
    
    try:
        with open(script_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        content = re.sub(r'token = None.*', f'token = "{TOKEN}"', content)
        content = re.sub(r'project_id = None.*', f'project_id = "{project_id}"', content)
        
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"   ✅ Configurado\n")
    except Exception as e:
        print(f"   ❌ Error: {e}\n")

# Guardar
with open('GitLabHunt/credentials.txt', 'w') as f:
    f.write(f"PROJECT_ID={project_id}\n")
    f.write(f"TOKEN={TOKEN}\n")

print("💾 Credenciales guardadas\n")

# Final
print("="*70)
print("✅ CONFIGURACIÓN COMPLETA")
print("="*70)

print(f"""
📊 Configuración:
   Project ID: {project_id}
   Token: {TOKEN[:30]}...

🔥 Herramientas listas:
   ✅ gitlab_ssrf_tester.py
   ✅ gitlab_upload_tester.py

🚀 EJECUTA LOS TESTS:
   python GitLabHunt\\gitlab_ssrf_tester.py
   python GitLabHunt\\gitlab_upload_tester.py
""")

run = input("¿Ejecutar tests AHORA? (s/n): ").strip().lower()

if run == 's':
    import subprocess
    
    print("\n" + "="*70)
    print("🔥 SSRF TESTING")
    print("="*70 + "\n")
    
    subprocess.run(['python', 'GitLabHunt/gitlab_ssrf_tester.py'])
    
    print("\n" + "="*70)
    print("📁 UPLOAD TESTING")
    print("="*70 + "\n")
    
    subprocess.run(['python', 'GitLabHunt/gitlab_upload_tester.py'])
    
    print("\n✅ TESTS COMPLETADOS!\n")
else:
    print("\n👍 Ejecuta cuando quieras\n")
