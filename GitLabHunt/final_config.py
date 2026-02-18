import re

print("="*70)
print("🔧 CONFIGURACIÓN FINAL")
print("="*70)

TOKEN = "glpat-iltl1dsjjj-2ABaMJKWn7G86MQp1OmttczIwCw.01.1217gx9x9"
PROJECT_ID = "79481552"

print(f"\n✅ Token: {TOKEN[:30]}...")
print(f"✅ Project ID: {PROJECT_ID}\n")

# Configure scripts
scripts = {
    'GitLabHunt/gitlab_ssrf_tester.py': 'SSRF Tester',
    'GitLabHunt/gitlab_upload_tester.py': 'Upload Tester'
}

print("🔧 Configurando herramientas...\n")

for script_path, name in scripts.items():
    try:
        with open(script_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        content = re.sub(r'token = None.*', f'token = "{TOKEN}"', content)
        content = re.sub(r'project_id = None.*', f'project_id = "{PROJECT_ID}"', content)
        
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ {name}")
    except Exception as e:
        print(f"❌ {name}: {e}")

# Save credentials
with open('GitLabHunt/credentials.txt', 'w') as f:
    f.write(f"PROJECT_ID={PROJECT_ID}\n")
    f.write(f"TOKEN={TOKEN}\n")

print(f"\n💾 Credenciales guardadas")
print("\n" + "="*70)
print("✅ CONFIGURACIÓN COMPLETA")
print("="*70)
print("\n🚀 Listo para ejecutar tests\n")
