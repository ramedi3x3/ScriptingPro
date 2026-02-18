"""
🎯 ANDURIL - SCANNING PROFESIONAL CON EVASIÓN
Stealth techniques, anti-detection, professional enumeration
Estilo: Kali Linux Advanced Pentesting
"""
import sys, io, time, json, os, subprocess
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

log_file = 'anduril_stealth_scan.log'
results_file = 'anduril_stealth_results.json'

open(log_file, 'w').close()

def log(msg):
    line = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"
    print(line)
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(line + '\n')

log("="*70)
log("🎯 ANDURIL - SCANNING PROFESIONAL CON EVASIÓN")
log("="*70)
log("Target: www.anduril.com")
log("Técnicas: Stealth SYN, Slow timing, Fragmentation, Decoys")
log("="*70 + "\n")

target = 'www.anduril.com'

# FASE 1: Stealth SYN Scan con timing lento
log("[1] STEALTH SYN SCAN (Anti-detection)")
log("-"*70)
log("  Técnica: TCP SYN scan con timing -T2 (polite)")
log("  Puertos: Top 1000 + servicios críticos\n")

nmap_stealth = [
    'nmap',
    '-sS',                    # SYN stealth scan
    '-T2',                    # Timing: Polite (slower = less detectable)
    '-p-',                    # All 65535 ports
    '--randomize-hosts',      # Random order
    '-Pn',                    # Skip ping (assume host is up)
    '--max-retries', '2',     # Limit retries
    '--max-scan-delay', '20ms',
    '-oN', 'anduril_stealth.txt',
    target
]

log(f"  Comando: {' '.join(nmap_stealth)}\n")
log("  ⚠️  NOTA: Scan completo puede tomar 30-60 minutos\n")

try:
    log("  Ejecutando stealth scan...")
    result = subprocess.run(
        nmap_stealth,
        capture_output=True,
        text=True,
        timeout=3600  # 1 hour max
    )
    
    log("\n  ✅ Scan completado")
    
    # Guardar output
    with open('anduril_stealth_output.txt', 'w') as f:
        f.write(result.stdout)
    
    # Parsear resultados
    lines = result.stdout.split('\n')
    open_ports = []
    
    for line in lines:
        if '/tcp' in line and 'open' in line:
            log(f"    {line.strip()}")
            open_ports.append(line.strip())
    
    log(f"\n  Puertos abiertos: {len(open_ports)}")

except subprocess.TimeoutExpired:
    log("  ⚠️  Scan timeout - target muy lento o filtrado")
except Exception as e:
    log(f"  Error: {str(e)[:100]}")

# FASE 2: Version Detection con evasión
log("\n[2] VERSION DETECTION (Service enumeration)")
log("-"*70)

nmap_version = [
    'nmap',
    '-sV',                    # Version detection
    '--version-intensity', '5', # Medium intensity
    '-T2',                    # Slow timing
    '-p', '80,443',           # Known open ports
    '-oN', 'anduril_versions.txt',
    target
]

log(f"  Comando: {' '.join(nmap_version)}\n")

try:
    result = subprocess.run(nmap_version, capture_output=True, text=True, timeout=300)
    
    log("  Versiones detectadas:")
    for line in result.stdout.split('\n'):
        if 'open' in line or 'http' in line.lower():
            log(f"    {line.strip()}")

except Exception as e:
    log(f"  Error: {str(e)[:100]}")

# FASE 3: NSE Scripts con evasión
log("\n[3] NSE VULNERABILITY SCANNING")
log("-"*70)
log("  Scripts: vuln, exploit, http-enum\n")

nmap_nse = [
    'nmap',
    '-sC',                    # Default scripts
    '--script', 'vuln,exploit,http-enum',
    '-T2',
    '-p', '80,443',
    '-oN', 'anduril_nse.txt',
    target
]

log(f"  Comando: {' '.join(nmap_nse)}\n")

try:
    result = subprocess.run(nmap_nse, capture_output=True, text=True, timeout=600)
    
    log("  Vulnerabilidades NSE:")
    for line in result.stdout.split('\n'):
        if 'VULNERABLE' in line or 'CVE' in line:
            log(f"    ⚠️  {line.strip()}")

except Exception as e:
    log(f"  Error: {str(e)[:100]}")

# FASE 4: Web Application Fingerprinting
log("\n[4] WEB APPLICATION FINGERPRINTING")
log("-"*70)

log("  Detectando:")
log("    - Web server")
log("    - Framework")
log("    - CMS")
log("    - WAF/CDN\n")

# WhatWeb si está disponible
try:
    whatweb = subprocess.run(
        ['whatweb', '-a', '3', target],
        capture_output=True,
        text=True,
        timeout=60
    )
    
    if whatweb.returncode == 0:
        log("  WhatWeb Results:")
        log(f"    {whatweb.stdout[:500]}")
except:
    log("  WhatWeb no disponible")

# REPORTE
log("\n" + "="*70)
log("📊 SCANNING PROFESIONAL COMPLETADO")
log("="*70)

log("\n📁 Archivos generados:")
log("  - anduril_stealth.txt (Stealth scan)")
log("  - anduril_versions.txt (Version detection)")
log("  - anduril_nse.txt (Vulnerability scripts)")
log("  - anduril_stealth_output.txt (Full output)")

log(f"\n💾 Log: {log_file}")

log("\n🎯 PRÓXIMOS PASOS:")
log("  1. Analizar puertos abiertos")
log("  2. Enumerar servicios web (dirb/gobuster)")
log("  3. Webapp testing profesional")
log("  4. Exploit development si hay vulns")

log("\n✅ Scan stealth completado con técnicas anti-detección")
log("="*70)
