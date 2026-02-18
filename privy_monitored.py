"""
🔥 PRIVY ATTACK CON MONITOREO COMPLETO
Sistema de logging que detecta bloqueos, IP bans, port closes
"""
# -*- coding: utf-8 -*-
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import subprocess
import os
import time
import shutil
from playwright.sync_api import sync_playwright
import json
import requests
import socket
from datetime import datetime

# Setup logging
class Monitor:
    """Sistema de monitoreo completo"""
    
    def __init__(self):
        self.log_file = 'privy_attack_monitor.log'
        self.status_file = 'privy_status.json'
        self.start_time = datetime.now()
        self.status = {
            'chrome_alive': False,
            'playwright_connected': False,
            'internet_ok': False,
            'ip_blocked': False,
            'port_9222_open': False,
            'cloudflare_detected': False,
            'google_block_detected': False,
            'errors': []
        }
    
    def log(self, level, message):
        """Log con timestamp"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        log_msg = f"[{timestamp}] [{level:8s}] {message}"
        
        # Print
        print(log_msg)
        
        # Write to file
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(log_msg + '\n')
    
    def info(self, msg):
        self.log('INFO', msg)
    
    def warning(self, msg):
        self.log('WARNING', msg)
    
    def error(self, msg):
        self.log('ERROR', msg)
        self.status['errors'].append({'time': datetime.now().isoformat(), 'msg': msg})
    
    def critical(self, msg):
        self.log('CRITICAL', msg)
        self.status['errors'].append({'time': datetime.now().isoformat(), 'msg': msg, 'critical': True})
    
    def success(self, msg):
        self.log('SUCCESS', msg)
    
    def check_internet(self):
        """Verificar conexión a internet"""
        try:
            # Test Google DNS
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            self.status['internet_ok'] = True
            return True
        except:
            self.status['internet_ok'] = False
            self.critical("Conexión a internet perdida!")
            return False
    
    def check_port(self, port=9222):
        """Verificar si puerto está abierto"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2)
            result = sock.connect_ex(('127.0.0.1', port))
            sock.close()
            
            is_open = (result == 0)
            self.status['port_9222_open'] = is_open
            
            if not is_open:
                self.warning(f"Puerto {port} cerrado")
            
            return is_open
        except Exception as e:
            self.error(f"Error verificando puerto: {e}")
            return False
    
    def check_ip_block(self, url):
        """Detectar si IP está bloqueada"""
        try:
            response = requests.get(url, timeout=10)
            content = response.text.lower()
            
            # Detectar Cloudflare block
            if 'cloudflare' in content and ('checking' in content or 'challenge' in content):
                self.critical(f"CLOUDFLARE BLOCK detectado en {url}")
                self.status['cloudflare_detected'] = True
                self.status['ip_blocked'] = True
                return True
            
            # Detectar Google block
            if 'google' in content and ('unusual traffic' in content or 'captcha' in content):
                self.critical(f"GOOGLE BLOCK detectado en {url}")
                self.status['google_block_detected'] = True
                self.status['ip_blocked'] = True
                return True
            
            # Detectar 403/429
            if response.status_code in [403, 429]:
                self.critical(f"IP BLOQUEADA: Status {response.status_code} en {url}")
                self.status['ip_blocked'] = True
                return True
            
            self.status['ip_blocked'] = False
            return False
        
        except Exception as e:
            self.error(f"Error verificando bloqueo: {e}")
            return False
    
    def check_chrome_alive(self):
        """Verificar si Chrome está corriendo"""
        try:
            result = subprocess.run(['tasklist'], capture_output=True, text=True)
            is_alive = 'chrome.exe' in result.stdout
            self.status['chrome_alive'] = is_alive
            
            if not is_alive:
                self.warning("Chrome NO está corriendo")
            
            return is_alive
        except:
            return False
    
    def save_status(self):
        """Guardar status a archivo"""
        self.status['uptime_seconds'] = (datetime.now() - self.start_time).total_seconds()
        
        with open(self.status_file, 'w') as f:
            json.dump(self.status, f, indent=2)
    
    def health_check(self):
        """Health check completo"""
        self.info("=== HEALTH CHECK ===")
        
        # Internet
        internet_ok = self.check_internet()
        self.info(f"Internet: {'✓ OK' if internet_ok else '✗ FAIL'}")
        
        # Chrome
        chrome_ok = self.check_chrome_alive()
        self.info(f"Chrome: {'✓ Running' if chrome_ok else '✗ Not running'}")
        
        # Puerto
        port_ok = self.check_port()
        self.info(f"Port 9222: {'✓ Open' if port_ok else '✗ Closed'}")
        
        # IP block
        if internet_ok:
            blocked = self.check_ip_block('https://www.google.com')
            self.info(f"IP Status: {'✗ BLOCKED' if blocked else '✓ Clean'}")
        
        self.save_status()
        
        return internet_ok and chrome_ok and port_ok


# Monitor global
monitor = Monitor()


def setup_profile():
    """Setup perfil stealth"""
    monitor.info("Preparando perfil stealth...")
    
    username = os.getenv('USERNAME')
    profile = rf"C:\Users\{username}\AppData\Local\Temp\chrome_stealth_privy"
    
    os.makedirs(os.path.join(profile, "Default"), exist_ok=True)
    
    monitor.success("Perfil creado")
    return profile


def launch_chrome(profile):
    """Lanzar Chrome con monitoreo"""
    monitor.info("Lanzando Chrome Stealth...")
    
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    
    try:
        process = subprocess.Popen([
            chrome_path,
            f'--user-data-dir={profile}',
            '--remote-debugging-port=9222',
            '--disable-blink-features=AutomationControlled',
            '--exclude-switches=enable-automation',
            '--disable-features=IsolateOrigins,site-per-process',
            '--no-first-run',
            '--no-default-browser-check',
            '--start-maximized',
            'https://privy.io'
        ])
        
        monitor.info("Esperando inicio de Chrome...")
        time.sleep(10)
        
        # Verificar que se lanzó
        if monitor.check_chrome_alive():
            monitor.success("Chrome lanzado correctamente")
            monitor.status['chrome_alive'] = True
        else:
            monitor.critical("Chrome NO se lanzó!")
            return None
        
        # Verificar puerto
        if monitor.check_port():
            monitor.success("Puerto 9222 abierto")
        else:
            monitor.critical("Puerto 9222 NO abierto!")
            return None
        
        return process
    
    except Exception as e:
        monitor.critical(f"Error lanzando Chrome: {e}")
        return None


def connect_with_monitoring():
    """Conectar Playwright con monitoreo"""
    monitor.info("Conectando Playwright...")
    
    playwright = sync_playwright().start()
    
    for attempt in range(5):
        try:
            # Health check antes de cada intento
            if not monitor.check_internet():
                monitor.critical("Sin internet - abortando")
                return None, None
            
            browser = playwright.chromium.connect_over_cdp('http://localhost:9222')
            context = browser.contexts[0] if browser.contexts else browser.new_context()
            page = context.pages[0] if context.pages else context.new_page()
            
            monitor.success("Playwright conectado!")
            monitor.status['playwright_connected'] = True
            
            return playwright, page
        
        except Exception as e:
            monitor.warning(f"Intento {attempt + 1}/5 falló: {str(e)[:60]}")
            
            if attempt < 4:
                time.sleep(3)
    
    monitor.critical("Falló conexión Playwright después de 5 intentos")
    return None, None


def monitored_request(page, url, action_name):
    """Request con monitoreo de bloqueos"""
    monitor.info(f"[{action_name}] Navegando a: {url}")
    
    try:
        # Check internet antes
        if not monitor.check_internet():
            monitor.critical("Internet perdido antes de request")
            return False
        
        # Hacer request
        response = page.goto(url, wait_until='domcontentloaded', timeout=15000)
        
        status = response.status if response else 0
        monitor.info(f"[{action_name}] Status: {status}")
        
        # Check por bloqueos
        if status in [403, 429]:
            monitor.critical(f"[{action_name}] BLOQUEADO! Status {status}")
            return False
        
        # Check contenido por Cloudflare
        content = page.content().lower()
        
        if 'cloudflare' in content and 'checking' in content:
            monitor.critical(f"[{action_name}] CLOUDFLARE CHALLENGE!")
            monitor.status['cloudflare_detected'] = True
            
            # Screenshot del bloqueo
            page.screenshot(path=f'BLOCKED_cloudflare_{int(time.time())}.png')
            monitor.error("Screenshot del bloqueo guardado")
            
            return False
        
        monitor.success(f"[{action_name}] OK")
        return True
    
    except Exception as e:
        monitor.error(f"[{action_name}] Error: {str(e)[:100]}")
        return False


def attack_with_monitoring(page):
    """Ataque con monitoreo completo"""
    monitor.info("="*50)
    monitor.info("INICIANDO ATAQUE MONITOREADO")
    monitor.info("="*50)
    
    findings = []
    
    # Health check inicial
    if not monitor.health_check():
        monitor.critical("Health check falló - abortando")
        return findings
    
    # Fase 1: Homepage
    if not monitored_request(page, 'https://privy.io', 'Homepage'):
        return findings
    
    time.sleep(2)
    page.screenshot(path='privy_monitored_1.png')
    
    # Verificar detección
    is_detected = page.evaluate('navigator.webdriver')
    
    if is_detected:
        monitor.critical("DETECTADO como bot (navigator.webdriver=true)")
        findings.append({'type': 'DETECTION', 'severity': 'CRITICAL'})
    else:
        monitor.success("Stealth OK (navigator.webdriver=undefined)")
    
    # Fase 2: Subdomain scan
    monitor.info("Escaneando subdominios...")
    
    subs = ['api', 'auth', 'docs', 'dashboard']
    active_subs = []
    
    for sub in subs:
        url = f"https://{sub}.privy.io"
        
        # Check IP antes de cada request
        if monitor.check_ip_block('https://www.google.com'):
            monitor.critical("IP bloqueada - deteniendo escaneo")
            break
        
        try:
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                monitor.success(f"✓ {sub}.privy.io (200)")
                active_subs.append(f"{sub}.privy.io")
            
            time.sleep(1)  # Rate limiting
        
        except:
            pass
    
    # Health check intermedio
    monitor.info("Health check intermedio...")
    monitor.health_check()
    
    # Fase 3: JavaScript analysis
    monitor.info("Analizando JavaScript...")
    
    try:
        scripts = page.evaluate('''() => {
            const s = [];
            document.querySelectorAll('script[src]').forEach(el => s.push(el.src));
            return s;
        }''')
        
        monitor.info(f"→ {len(scripts)} scripts encontrados")
        
    except Exception as e:
        monitor.error(f"Error extrayendo scripts: {e}")
    
    # Resumen
    monitor.info("="*50)
    monitor.info("ATAQUE COMPLETADO")
    monitor.info("="*50)
    monitor.info(f"Subdominios activos: {len(active_subs)}")
    monitor.info(f"Detectado: {'SÍ' if is_detected else 'NO'}")
    monitor.info(f"IP bloqueada: {'SÍ' if monitor.status['ip_blocked'] else 'NO'}")
    
    return findings


def main():
    """Main con monitoreo completo"""
    monitor.info("="*70)
    monitor.info("🔥 PRIVY ATTACK - MONITORED")
    monitor.info("="*70)
    
    try:
        # Setup
        profile = setup_profile()
        
        # Launch
        chrome_process = launch_chrome(profile)
        if not chrome_process:
            monitor.critical("Chrome no se lanzó - abortando")
            return
        
        # Connect
        playwright, page = connect_with_monitoring()
        if not page:
            monitor.critical("Playwright no conectó - abortando")
            return
        
        # Attack
        findings = attack_with_monitoring(page)
        
        # Health check final
        monitor.info("Health check final...")
        monitor.health_check()
        
        # Guardar findings
        with open('privy_monitored_findings.json', 'w') as f:
            json.dump(findings, f, indent=2)
        
        monitor.success(f"Findings guardados: {len(findings)}")
        
        # Mantener abierto
        monitor.info("Chrome permanece abierto para inspección manual")
        monitor.info("Presiona CTRL+C para cerrar")
        
        # Monitor loop
        while True:
            time.sleep(30)
            
            # Health check cada 30s
            monitor.info("Periodic health check...")
            if not monitor.health_check():
                monitor.critical("Health check falló - problema detectado!")
    
    except KeyboardInterrupt:
        monitor.info("Usuario cerró el script")
    
    except Exception as e:
        monitor.critical(f"Error crítico: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        monitor.save_status()
        monitor.info(f"Log guardado: {monitor.log_file}")
        monitor.info(f"Status guardado: {monitor.status_file}")
        
        try:
            playwright.stop()
        except:
            pass


if __name__ == "__main__":
    main()
