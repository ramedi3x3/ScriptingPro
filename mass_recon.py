"""
Reconocimiento Masivo de Todos los Targets
Ejecutar en paralelo para ahorrar tiempo
"""

import subprocess
import time
from concurrent.futures import ThreadPoolExecutor

TARGETS = [
    'syfe.com',
    'neon.com.br',
    'whoop.com',
    'konghq.com',
    'braze.com',
]

def recon_domain(domain):
    """Reconocimiento de un dominio"""
    print(f"\n[*] Iniciando recon de {domain}...")
    
    try:
        result = subprocess.run(
            ['python', 'scriptingpro.py', 'reconocer', '-d', domain, '--profundo'],
            capture_output=True,
            text=True,
            timeout=300  # 5 minutos max por dominio
        )
        
        if result.returncode == 0:
            print(f"  ✓ {domain} completado")
            return {'domain': domain, 'success': True}
        else:
            print(f"  ✗ {domain} falló: {result.stderr[:100]}")
            return {'domain': domain, 'success': False}
    
    except subprocess.TimeoutExpired:
        print(f"  ⏰ {domain} timeout")
        return {'domain': domain, 'success': False, 'error': 'timeout'}
    except Exception as e:
        print(f"  ✗ {domain} error: {str(e)[:100]}")
        return {'domain': domain, 'success': False, 'error': str(e)}

def main():
    print("="*70)
    print("🔍 RECONOCIMIENTO MASIVO")
    print("="*70)
    print(f"\nTargets: {len(TARGETS)}")
    for domain in TARGETS:
        print(f"  - {domain}")
    
    print(f"\n⏰ Ejecución en paralelo (max 3 simultáneos)")
    print("="*70)
    
    start_time = time.time()
    
    # Ejecutar en paralelo (máximo 3 a la vez)
    with ThreadPoolExecutor(max_workers=3) as executor:
        results = list(executor.map(recon_domain, TARGETS))
    
    elapsed = time.time() - start_time
    
    # Resumen
    print("\n" + "="*70)
    print("📊 RESUMEN")
    print("="*70)
    
    successful = [r for r in results if r.get('success')]
    failed = [r for r in results if not r.get('success')]
    
    print(f"\n✓ Exitosos: {len(successful)}/{len(TARGETS)}")
    for r in successful:
        print(f"  - {r['domain']}")
    
    if failed:
        print(f"\n✗ Fallidos: {len(failed)}")
        for r in failed:
            print(f"  - {r['domain']}")
    
    print(f"\n⏱️  Tiempo total: {elapsed:.1f}s")
    print(f"📂 Resultados en: salida/reconocimiento/")
    
    print("\n✅ Reconocimiento masivo completado")
    print("   Próximo paso: Analizar resultados y elegir mejor target")

if __name__ == "__main__":
    main()
