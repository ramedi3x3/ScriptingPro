"""
🔥 DRISSIONPAGE - CLOUDFLARE BYPASS PROFESIONAL
Sistema completo con logging y 0% detección
"""
# -*- coding: utf-8 -*-
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import time
import json
from datetime import datetime
import random

try:
    from DrissionPage import ChromiumPage
    from DrissionPage.common import Settings
except ImportError:
    print("ERROR: DrissionPage no instalado")
    print("Ejecuta: pip install DrissionPage")
    sys.exit(1)

class Logger:
    """Sistema de logging profesional"""
    
    def __init__(self):
        self.log_file = 'drission_attack.log'
        self.findings_file = 'privy_findings_drission.json'
        self.findings = []
        
    def log(self, level, msg):
        timestamp = datetime.now().strftime('%H:%M:%S')
        line = f"[{timestamp}] [{level:8s}] {msg}"
        print(line)
        
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    
    def info(self, msg):
        self.log('INFO', msg)
    
    def success(self, msg):
        self.log('SUCCESS', msg)
    
    def warning(self, msg):
        self.log('WARNING', msg)
    
    def error(self, msg):
        self.log('ERROR', msg)
    
    def critical(self, msg):
        self.log('CRITICAL', msg)
    
    def finding(self, finding_type, severity, detail):
        """Registrar hallazgo"""
        finding = {
            'type': finding_type,
            'severity': severity,
            'detail': detail,
            'timestamp': datetime.now().isoformat()
        }
        self.findings.append(finding)
        
        self.critical(f"FINDING: {finding_type} ({severity})")
        
        # Guardar inmediatamente
        with open(self.findings_file, 'w') as f:
            json.dump(self.findings, f, indent=2)


logger = Logger()


def check_cloudflare_block(page):
    """Detectar si Cloudflare nos bloqueó"""
    
    try:
        title = page.title.lower()
        html = page.html[:1000].lower()
        
        # Detectar Cloudflare challenge
        if 'cloudflare' in title or 'cloudflare' in html:
            if 'checking' in html or 'challenge' in html or 'captcha' in html:
                logger.critical("CLOUDFLARE CHALLENGE DETECTADO!")
                logger.finding('CLOUDFLARE_BLOCK', 'CRITICAL', 
                             'Cloudflare challenge page detected')
                return True
        
        # Detectar error 403/1020
        if '403' in title or '1020' in html or 'access denied' in html:
            logger.critical("BLOQUEADO - 403 / Access Denied")
            logger.finding('IP_BLOCK', 'CRITICAL', 'IP banned or rate limited')
            return True
        
        return False
    
    except Exception as e:
        logger.error(f"Error checking Cloudflare: {e}")
        return False


def simulate_human(page):
    """Simular comportamiento humano"""
    
    # Scroll aleatorio
    scroll_amount = random.randint(100, 500)
    page.run_js(f'window.scrollBy(0, {scroll_amount})')
    
    # Pausa aleatoria
    time.sleep(random.uniform(0.5, 2.0))


def attack_privy():
    """Ataque completo a Privy con DrissionPage"""
    
    logger.info("="*70)
    logger.info("🔥 PRIVY ATTACK - DRISSIONPAGE")
    logger.info("="*70)
    logger.info("Target: privy.io")
    logger.info("Bounty: $100+")
    logger.info("Método: CDP directo (0% detección)")
    logger.info("="*70)
    
    try:
        # Configurar DrissionPage
        logger.info("\n[SETUP] Configurando DrissionPage...")
        
        # Crear página (conecta a Chrome automáticamente)
        # DrissionPage usa Chrome visible por defecto
        logger.info("[SETUP] Conectando a Chrome...")
        page = ChromiumPage()
        
        logger.success("✅ DrissionPage conectado a Chrome\n")
        
        # FASE 1: Verificación Anti-Detección
        logger.info("="*70)
        logger.info("FASE 1: VERIFICACIÓN ANTI-DETECCIÓN")
        logger.info("="*70)
        
        logger.info("\n[1.1] Navegando a Privy...")
        page.get('https://privy.io')
        
        time.sleep(2)
        
        logger.info(f"  URL: {page.url}")
        logger.info(f"  Título: {page.title}")
        
        # Check Cloudflare
        if check_cloudflare_block(page):
            logger.critical("Ataque detenido - Cloudflare bloqueó")
            return
        
        logger.success("  ✅ No hay Cloudflare challenge")
        
        # Verificar webdriver
        is_detected = page.run_js('navigator.webdriver')
        
        if is_detected:
            logger.warning("  ⚠️ navigator.webdriver = true (posible detección)")
        else:
            logger.success("  ✅ navigator.webdriver = undefined (stealth OK)")
        
        # Screenshot
        page.get_screenshot(path='drission_privy_1.png')
        logger.info("  📸 Screenshot guardado")
        
        # FASE 2: Reconocimiento
        logger.info("\n" + "="*70)
        logger.info("FASE 2: RECONOCIMIENTO")
        logger.info("="*70)
        
        # Simular humano
        simulate_human(page)
        
        logger.info("\n[2.1] Extrayendo links...")
        
        links = page.eles('tag:a')
        logger.info(f"  → {len(links)} links encontrados")
        
        auth_links = []
        for link in links[:50]:  # Primeros 50
            try:
                text = link.text.lower()
                href = link.attr('href') or ''
                
                if any(kw in text for kw in ['login', 'sign', 'dashboard', 'console']):
                    auth_links.append({'text': text, 'href': href})
            except:
                pass
        
        if auth_links:
            logger.info(f"\n  🎯 {len(auth_links)} links de autenticación:")
            for link in auth_links[:5]:
                logger.info(f"    • {link['text']}: {link['href'][:50]}")
        
        # FASE 3: Subdomain Enumeration
        logger.info("\n" + "="*70)
        logger.info("FASE 3: SUBDOMAIN ENUMERATION")
        logger.info("="*70)
        
        subdomains = ['auth', 'api', 'docs', 'dashboard', 'console', 'app']
        active_subs = []
        
        for sub in subdomains:
            url = f"https://{sub}.privy.io"
            logger.info(f"\n  Testing: {sub}.privy.io")
            
            try:
                page.get(url, timeout=10)
                time.sleep(1)
                
                # Check status
                if check_cloudflare_block(page):
                    logger.warning(f"    Cloudflare en {sub}.privy.io")
                    continue
                
                # Check si existe
                if '404' not in page.title.lower() and 'not found' not in page.html[:500].lower():
                    logger.success(f"    ✅ {sub}.privy.io activo")
                    active_subs.append(f"{sub}.privy.io")
                    
                    page.get_screenshot(path=f'drission_{sub}_privy.png')
                
                simulate_human(page)
            
            except Exception as e:
                logger.error(f"    ✗ Error: {str(e)[:50]}")
        
        # FASE 4: JavaScript Analysis
        logger.info("\n" + "="*70)
        logger.info("FASE 4: JAVASCRIPT ANALYSIS")
        logger.info("="*70)
        
        logger.info("\n[4.1] Volviendo a homepage...")
        page.get('https://privy.io')
        time.sleep(2)
        
        # Extraer scripts
        scripts = page.eles('tag:script')
        script_urls = [s.attr('src') for s in scripts if s.attr('src')]
        
        logger.info(f"  → {len(script_urls)} scripts externos")
        
        # Ejecutar JavaScript para buscar endpoints
        logger.info("\n[4.2] Buscando API endpoints en JavaScript...")
        
        endpoints = page.run_js('''
            (() => {
                const endpoints = new Set();
                
                // Buscar en objetos globales
                for (let key in window) {
                    try {
                        const val = window[key];
                        if (typeof val === 'string') {
                            if (val.includes('/api/') || val.includes('/v1/')) {
                                endpoints.add(val);
                            }
                        }
                    } catch(e) {}
                }
                
                return Array.from(endpoints);
            })()
        ''')
        
        if endpoints and len(endpoints) > 0:
            logger.info(f"  🎯 {len(endpoints)} endpoints encontrados:")
            for ep in endpoints[:10]:
                logger.info(f"    → {ep}")
        
        # RESUMEN FINAL
        logger.info("\n" + "="*70)
        logger.info("📊 RESUMEN DEL ATAQUE")
        logger.info("="*70)
        
        logger.info(f"\n✅ Resultados:")
        logger.info(f"  - Detección Cloudflare: {'❌ Bloqueado' if check_cloudflare_block(page) else '✅ Bypassed'}")
        logger.info(f"  - navigator.webdriver: {'⚠️ Detectado' if is_detected else '✅ Oculto'}")
        logger.info(f"  - Links auth: {len(auth_links)}")
        logger.info(f"  - Subdominios activos: {len(active_subs)}")
        logger.info(f"  - API endpoints: {len(endpoints) if endpoints else 0}")
        logger.info(f"  - Findings: {len(logger.findings)}")
        
        if logger.findings:
            logger.info(f"\n🚨 FINDINGS CRÍTICOS:")
            for finding in logger.findings:
                logger.info(f"  → {finding['type']} ({finding['severity']})")
        
        logger.success(f"\n💾 Logs guardados:")
        logger.success(f"  - {logger.log_file}")
        logger.success(f"  - {logger.findings_file}")
        
        logger.info(f"\n⏳ Chrome permanece abierto para inspección manual...")
        logger.info(f"   Presiona CTRL+C para cerrar\n")
        
        # Mantener abierto
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("\n\n⚠️  Cerrando...")
    
    except Exception as e:
        logger.critical(f"Error crítico: {e}")
        import traceback
        traceback.print_exc()
    finally:
        try:
            page.quit()
        except:
            pass


if __name__ == "__main__":
    attack_privy()
