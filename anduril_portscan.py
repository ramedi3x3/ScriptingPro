"""
🔍 ANDURIL - PORT SCANNING PROFESIONAL
Simulando nmap de Kali Linux en Windows
"""
import sys, io, time, json, os, subprocess, socket
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

log_file = 'anduril_portscan.log'
results_file = 'anduril_ports.json'
results = []

open(log_file, 'w').close()

def log(msg):
    line = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"
    print(line)
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(line + '\n')

log("="*70)
log("🔍 ANDURIL - PORT SCANNING PROFESIONAL")
log("="*70)
log("Simulando: nmap -sV -sC -p- www.anduril.com")
log("="*70 + "\n")

# Target
target = 'www.anduril.com'

# Resolver IP
log(f"[*] Resolviendo {target}...")
try:
    ip = socket.gethostbyname(target)
    log(f"  ✅ IP: {ip}\n")
except socket.gaierror:
    log(f"  ❌ No se pudo resolver")
    sys.exit(1)

# Ports comunes a escanear
common_ports = [
    21,   # FTP
    22,   # SSH
    23,   # Telnet
    25,   # SMTP
    53,   # DNS
    80,   # HTTP
    110,  # POP3
    143,  # IMAP
    443,  # HTTPS
    445,  # SMB
    3306, # MySQL
    3389, # RDP
    5432, # PostgreSQL
    8080, # HTTP-alt
    8443, # HTTPS-alt
    27017 # MongoDB
]

log(f"[*] Escaneando puertos comunes en {target} ({ip})...")
log(f"  Puertos: {len(common_ports)}\n")

open_ports = []

for port in common_ports:
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1.5)
        
        result = sock.connect_ex((ip, port))
        
        if result == 0:
            log(f"  ✅ Puerto {port} ABIERTO")
            open_ports.append(port)
            
            result_entry = {
                'port': port,
                'state': 'open',
                'protocol': 'tcp',
                'timestamp': datetime.now().isoformat()
            }
            results.append(result_entry)
            
            # Intentar identificar servicio
            try:
                service_name = socket.getservbyport(port)
                log(f"      Servicio: {service_name}")
                result_entry['service'] = service_name
            except:
                pass
        
        sock.close()
        
    except Exception as e:
        pass
    
    time.sleep(0.1)  # Rate limiting

# Escaneo de puertos web adicionales
web_ports = [8000, 8008, 8888, 9000, 9090]

log(f"\n[*] Escaneando puertos web adicionales...")

for port in web_ports:
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1.5)
        
        result = sock.connect_ex((ip, port))
        
        if result == 0:
            log(f"  ✅ Puerto {port} ABIERTO (web)")
            open_ports.append(port)
            
            results.append({
                'port': port,
                'state': 'open',
                'protocol': 'tcp',
                'service': 'http-alt',
                'timestamp': datetime.now().isoformat()
            })
        
        sock.close()
    except:
        pass
    
    time.sleep(0.1)

# REPORTE
log("\n" + "="*70)
log("📊 RESULTADOS DEL ESCANEO")
log("="*70)
log(f"\nTarget: {target} ({ip})")
log(f"Puertos escaneados: {len(common_ports) + len(web_ports)}")
log(f"Puertos abiertos: {len(open_ports)}")

if open_ports:
    log("\n🎯 PUERTOS ABIERTOS:")
    for port in sorted(open_ports):
        service = 'unknown'
        for r in results:
            if r['port'] == port and 'service' in r:
                service = r['service']
                break
        log(f"\n  Puerto {port}/tcp")
        log(f"    Servicio: {service}")
        
        # Recomendaciones
        recommendations = {
            21: "⚠️  FTP - Verificar versión, credenciales anónimas",
            22: "🔍 SSH - Banner grabbing, fuerza bruta",
            80: "🌐 HTTP - Enumerar directorios, analizar webapp",
            443: "🔒 HTTPS - Verificar certificado, webapp sec",
            3306: "⚠️  MySQL - Muy sensible, verificar acceso remoto",
            8080: "🌐 HTTP-alt - Puerto alternativo, analizar",
            27017: "⚠️  MongoDB - NoSQL, verificar auth"
        }
        
        if port in recommendations:
            log(f"    Reco: {recommendations[port]}")
else:
    log("\n✅ Ningún puerto abierto detectado")
    log("   Posibles razones:")
    log("   - Firewall/WAF bloqueando")
    log("   - Rate limiting activo")
    log("   - Solo puertos estándar 80/443 abiertos")

# Verificación rápida de servicios web conocidos
log("\n[*] Verificación rápida de servicios...")

web_check = []
for port in [80, 443, 8080, 8443]:
    if port in open_ports:
        web_check.append(f"http{'s' if port in [443, 8443] else ''}://{target}:{port if port not in [80, 443] else ''}")

if web_check:
    log(f"\n  🌐 URLs potenciales:")
    for url in web_check:
        log(f"    - {url}")

# Guardar resultados
with open(results_file, 'w') as f:
    json.dump({
        'target': target,
        'ip': ip,
        'scan_time': datetime.now().isoformat(),
        'ports_scanned': len(common_ports) + len(web_ports),
        'open_ports': results
    }, f, indent=2)

log(f"\n💾 Resultados guardados: {results_file}")
log(f"💾 Log completo: {log_file}")

log("\n" + "="*70)
log("✅ PORT SCAN COMPLETADO")
log("="*70)

if open_ports:
    log(f"\n🎯 SIGUIENTE PASO: Analizar servicios en puertos {open_ports}")
    log("  - Banner grabbing")
    log("  - Version detection")
    log("  - Vulnerability scanning")
else:
    log("\n📝 RECOMENDACIÓN: Focus en webapp (puerto 443)")
    log("  - www.anduril.com ya analizado")
    log("  - Continuar con subdomain enumeration")
    log("  - Aplicación web testing")
