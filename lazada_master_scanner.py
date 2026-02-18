"""
🎯 LAZADA MASTER SCANNER
Script MAESTRO que ejecuta TODOS los scanners automáticamente

SCANNERS INCLUIDOS:
1. Reconnaissance (endpoints, APIs, params)
2. XSS Hunter (reflected, stored, DOM-based)
3. IDOR Tester (order, product, user IDs)
4. Business Logic (price, quantity, discounts)
5. SQL Injection (error, blind, union, time-based)
6. Deep Recon (subdomain, directory, files)
7. Auth Bypass (SQLi login, parameter tampering)
8. API Fuzzer (endpoint discovery, parameter fuzzing)

EJECUCIÓN AUTOMÁTICA COMPLETA
"""

import sys, io, subprocess, time, json
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def run_scanner(script_name, description):
    """Ejecuta un scanner individual"""
    
    print("\n" + "="*70)
    print(f"🚀 EJECUTANDO: {description}")
    print(f"   Script: {script_name}")
    print("="*70)
    
    try:
        # Ejecutar script
        result = subprocess.run(
            ['python', script_name],
            capture_output=True,
            text=True,
            timeout=900  # 15 minutos max
        )
        
        print(f"\n✅ {description} completado")
        
        if result.returncode != 0:
            print(f"⚠️  Salió con código: {result.returncode}")
            if result.stderr:
                print(f"   Error: {result.stderr[:200]}")
        
        return {
            'scanner': description,
            'script': script_name,
            'success': result.returncode == 0,
            'output_preview': result.stdout[-500:] if result.stdout else ''
        }
        
    except subprocess.TimeoutExpired:
        print(f"⚠️  {description} - TIMEOUT (15 min)")
        return {
            'scanner': description,
            'script': script_name,
            'success': False,
            'error': 'Timeout'
        }
    except Exception as e:
        print(f"❌ Error ejecutando {description}: {e}")
        return {
            'scanner': description,
            'script': script_name,
            'success': False,
            'error': str(e)
        }


def main():
    """Función principal"""
    
    print("="*70)
    print("🎯 LAZADA MASTER SCANNER")
    print("   Ejecución AUTOMÁTICA de TODOS los scanners")
    print("="*70)
    print(f"⏰ Inicio: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    print("📋 SCANNERS A EJECUTAR:")
    print("   1. Reconnaissance (3-5 min)")
    print("   2. XSS Hunter (5-8 min)")
    print("   3. IDOR Tester (3-5 min)")
    print("   4. Business Logic (3-5 min)")
    print("   5. SQL Injection (10-15 min)")
    print("   6. Deep Recon (15-20 min)")
    print("   7. Auth Bypass (5-8 min)")
    print("   8. API Fuzzer (10-15 min)")
    print("\n⏱️  TIEMPO TOTAL ESTIMADO: 60-90 minutos")
    print("\n⚠️  ASEGÚRATE de que Brave esté abierto!")
    
    input("\n📍 Presiona ENTER para comenzar el scan completo...")
    
    # Lista de scanners
    scanners = [
        ('lazada_recon.py', 'Reconnaissance'),
        ('lazada_xss_hunter.py', 'XSS Hunter'),
        ('lazada_idor_tester.py', 'IDOR Tester'),
        ('lazada_logic_finder.py', 'Business Logic Finder'),
        ('lazada_sqli_scanner.py', 'SQL Injection Scanner'),
        ('lazada_deep_recon.py', 'Deep Reconnaissance'),
        ('lazada_auth_bypass.py', 'Authentication Bypass'),
        ('lazada_api_fuzzer.py', 'API Fuzzer'),
    ]
    
    results = []
    start_time = time.time()
    
    # Ejecutar cada scanner
    for idx, (script, description) in enumerate(scanners, 1):
        print(f"\n{'#'*70}")
        print(f"# SCANNER {idx}/{len(scanners)}: {description}")
        print(f"{'#'*70}")
        
        result = run_scanner(script, description)
        results.append(result)
        
        # Pausa entre scanners
        if idx < len(scanners):
            print("\n⏸️  Pausa de 10 segundos antes del siguiente scanner...")
            time.sleep(10)
    
    # Resumen final
    elapsed_time = time.time() - start_time
    
    print("\n" + "="*70)
    print("📊 RESUMEN FINAL - MASTER SCANNER")
    print("="*70)
    
    print(f"\n⏱️  Tiempo total: {elapsed_time/60:.1f} minutos")
    
    successful = [r for r in results if r['success']]
    failed = [r for r in results if not r['success']]
    
    print(f"\n✅ Scanners exitosos: {len(successful)}/{len(scanners)}")
    for r in successful:
        print(f"   ✓ {r['scanner']}")
    
    if failed:
        print(f"\n❌ Scanners fallidos: {len(failed)}")
        for r in failed:
            print(f"   ✗ {r['scanner']}")
            if 'error' in r:
                print(f"      Error: {r['error']}")
    
    # Guardar resumen
    summary_file = f'lazada_master_scan_summary_{int(time.time())}.json'
    
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump({
            'total_scanners': len(scanners),
            'successful': len(successful),
            'failed': len(failed),
            'elapsed_minutes': elapsed_time/60,
            'results': results
        }, f, indent=2)
    
    print(f"\n📁 Resumen guardado en: {summary_file}")
    
    print("\n" + "="*70)
    print("🎉 MASTER SCAN COMPLETADO!")
    print("="*70)
    
    print("\n📂 PRÓXIMOS PASOS:")
    print("   1. Revisar todos los archivos JSON generados:")
    print("      - lazada_recon_*.json")
    print("      - lazada_xss_findings_*.json")
    print("      - lazada_idor_findings_*.json")
    print("      - lazada_logic_findings_*.json")
    print("      - lazada_sqli_findings_*.json")
    print("      - lazada_deep_recon_*.json")
    print("      - lazada_auth_bypass_*.json")
    print("      - lazada_api_fuzz_*.json")
    print("\n   2. Verificar manualmente cualquier finding crítico")
    print("\n   3. Preparar reportes para YesWeHack")
    
    print("\n🏆 ¡Buena caza de bugs!")


if __name__ == "__main__":
    main()
