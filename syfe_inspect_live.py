"""
Inspección en Vivo de Archivos Expuestos en Syfe
Conectar al Chrome abierto y analizar contenido
"""

from playwright.sync_api import sync_playwright
import json
import time

def inspect_exposed_files():
    """Conectar al Chrome y analizar archivos expuestos"""
    
    print("\n🔍 INSPECCIÓN EN VIVO - SYFE")
    print("="*70)
    print("Conectando al Chrome abierto...")
    print("="*70)
    
    # Archivos a inspeccionar
    files_to_check = [
        '/config.json',
        '/package.json',
        '/composer.json',
        '/api',
        '/api/v1',
        '/api/v2',
        '/graphql',
    ]
    
    critical_findings = []
    
    # Start playwright
    playwright = sync_playwright().start()
    
    try:
        # Conectar al Chrome abierto
        print("\n[*] Conectando a Chrome...")
        
        # Abrir nuevo Chrome con debugging si no está abierto
        import subprocess
        import os
        
        chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        
        # Lanzar Chrome con debugging
        print("[*] Lanzando Chrome con debugging...")
        subprocess.Popen([
            chrome_path,
            '--remote-debugging-port=9222',
            '--user-data-dir=' + os.path.join(os.path.expanduser("~"), "chrome_syfe_inspect"),
        ])
        
        time.sleep(4)
        
        browser = playwright.chromium.connect_over_cdp('http://localhost:9222')
        context = browser.contexts[0] if browser.contexts else browser.new_context()
        page = context.pages[0] if context.pages else context.new_page()
        
        print("✅ Conectado\n")
        
        # Inspeccionar cada archivo
        for file_path in files_to_check:
            url = f"https://www.syfe.com{file_path}"
            
            print(f"\n{'='*70}")
            print(f"🔍 Inspeccionando: {file_path}")
            print(f"{'='*70}")
            
            try:
                response = page.goto(url, wait_until='load', timeout=15000)
                
                if response.status == 200:
                    print(f"✓ Status: {response.status}")
                    
                    # Obtener contenido
                    content = page.content()
                    
                    # Intentar parsear como JSON
                    try:
                        # Extraer JSON del body
                        json_content = page.evaluate('() => document.body.innerText')
                        data = json.loads(json_content)
                        
                        print(f"\n📄 CONTENIDO JSON:")
                        print(json.dumps(data, indent=2)[:1000])
                        
                        # Buscar información sensible
                        sensitive_keys = ['key', 'secret', 'password', 'token', 'api', 'private']
                        
                        def find_sensitive(obj, path=''):
                            findings = []
                            if isinstance(obj, dict):
                                for key, value in obj.items():
                                    current_path = f"{path}.{key}" if path else key
                                    
                                    # Check si la key es sensible
                                    if any(s in key.lower() for s in sensitive_keys):
                                        findings.append({
                                            'path': current_path,
                                            'key': key,
                                            'value': str(value)[:100] if value else None
                                        })
                                    
                                    # Recursión
                                    findings.extend(find_sensitive(value, current_path))
                            
                            elif isinstance(obj, list):
                                for i, item in enumerate(obj):
                                    findings.extend(find_sensitive(item, f"{path}[{i}]"))
                            
                            return findings
                        
                        sensitives = find_sensitive(data)
                        
                        if sensitives:
                            print(f"\n🚨 INFORMACIÓN SENSIBLE ENCONTRADA:")
                            for s in sensitives:
                                print(f"  → {s['path']}: {s['value']}")
                                
                                critical_findings.append({
                                    'file': file_path,
                                    'type': 'Sensitive Data Exposure',
                                    'severity': 'CRITICAL' if 'secret' in s['key'].lower() or 'password' in s['key'].lower() else 'HIGH',
                                    'path': s['path'],
                                    'key': s['key']
                                })
                        else:
                            print(f"\n✓ No se encontraron secrets obvios")
                        
                        # Guardar archivo completo
                        filename = file_path.replace('/', '_') + '.json'
                        with open(f'syfe{filename}', 'w') as f:
                            json.dump(data, f, indent=2)
                        
                        print(f"💾 Guardado en: syfe{filename}")
                    
                    except json.JSONDecodeError:
                        # No es JSON, es HTML
                        print(f"\n📄 Contenido (primeros 500 chars):")
                        text = page.evaluate('() => document.body.innerText')
                        print(text[:500])
                        
                        # Guardar
                        filename = file_path.replace('/', '_') + '.txt'
                        with open(f'syfe{filename}', 'w', encoding='utf-8') as f:
                            f.write(text)
                        
                        print(f"💾 Guardado en: syfe{filename}")
                
                else:
                    print(f"✗ Status: {response.status}")
                
                time.sleep(1)
            
            except Exception as e:
                print(f"✗ Error: {str(e)[:100]}")
        
        # RESUMEN FINAL
        print(f"\n\n{'='*70}")
        print(f"📊 RESUMEN DE INSPECCIÓN")
        print(f"{'='*70}")
        
        if critical_findings:
            print(f"\n🚨 {len(critical_findings)} HALLAZGOS CRÍTICOS:\n")
            
            for i, finding in enumerate(critical_findings, 1):
                print(f"[{i}] {finding['type']}")
                print(f"    File: {finding['file']}")
                print(f"    Severity: {finding['severity']}")
                print(f"    Path: {finding['path']}")
                print(f"    Key: {finding['key']}")
                print()
            
            # Guardar
            with open('syfe_critical_findings.json', 'w') as f:
                json.dump(critical_findings, f, indent=2)
            
            print(f"💾 Críticos guardados en: syfe_critical_findings.json")
            print(f"\n🎯 NEXT: Reportar en HackerOne si son válidos")
        
        else:
            print(f"\n✓ Archivos analizados")
            print(f"  Los archivos están expuestos pero no contienen secrets obvios")
            print(f"  Información guardada para análisis manual")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        try:
            browser.close()
        except:
            pass
        
        try:
            playwright.stop()
        except:
            pass
    
    print(f"\n{'='*70}")
    print(f"✅ Inspección completada")
    print(f"{'='*70}")


if __name__ == "__main__":
    inspect_exposed_files()
