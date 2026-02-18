"""
🔥 PRIVY PENTEST - BRAVE REAL DEL USUARIO + LOGGING VISUAL
Usa tu Brave normal con todas tus cookies/sesiones
"""
# -*- coding: utf-8 -*-
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import time
import json
from datetime import datetime
import random
import os

try:
    from DrissionPage import ChromiumPage
except ImportError:
    print("ERROR: DrissionPage no instalado")
    sys.exit(1)

class VisualLogger:
    """Logger con screenshots automáticos"""
    
    def __init__(self):
        self.log_file = 'privy_visual_test.log'
        self.vulns_file = 'privy_vulns_visual.json'
        self.screenshot_dir = 'privy_screenshots'
        self.vulnerabilities = []
        self.screenshot_count = 0
        self.tests_run = 0
        
        # Crear directorio de screenshots
        os.makedirs(self.screenshot_dir, exist_ok=True)
        
        # Limpiar log anterior
        open(self.log_file, 'w').close()
    
    def log(self, level, msg):
        timestamp = datetime.now().strftime('%H:%M:%S.%f')[:-3]
        line = f"[{timestamp}] [{level:8s}] {msg}"
        
        # COLOR en consola
        colors = {
            'TEST': '\033[96m',      # Cyan
            'VULN': '\033[91m',      # Red
            'SUCCESS': '\033[92m',   # Green
            'WARNING': '\033[93m',   # Yellow
            'INFO': '\033[0m',       # Default
            'ERROR': '\033[91m'      # Red
        }
        
        color = colors.get(level, '\033[0m')
        print(f"{color}{line}\033[0m")
        
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    
    def screenshot(self, page, description):
        """Tomar screenshot y guardar"""
        self.screenshot_count += 1
        filename = f"{self.screenshot_count:03d}_{description}.png"
        filepath = os.path.join(self.screenshot_dir, filename)
        
        try:
            page.get_screenshot(path=filepath)
            self.log('INFO', f"📸 Screenshot: {filename}")
            return filepath
        except Exception as e:
            self.log('ERROR', f"Screenshot falló: {e}")
            return None
    
    def test_start(self, test_name):
        """Iniciar test con separador visual"""
        self.tests_run += 1
        
        separator = "=" * 70
        self.log('INFO', "")
        self.log('INFO', separator)
        self.log('TEST', f"[TEST #{self.tests_run}] {test_name}")
        self.log('INFO', separator)
    
    def vuln(self, vuln_type, severity, detail, url='', payload=''):
        """Registrar vulnerabilidad"""
        vuln = {
            'id': len(self.vulnerabilities) + 1,
            'type': vuln_type,
            'severity': severity,
            'detail': detail,
            'url': url,
            'payload': payload,
            'timestamp': datetime.now().isoformat()
        }
        self.vulnerabilities.append(vuln)
        
        emoji = {'CRITICAL': '🚨', 'HIGH': '⚠️', 'MEDIUM': '🔶', 'LOW': 'ℹ️'}
        self.log('VULN', f"{emoji.get(severity, '📌')} [{severity}] {vuln_type}")
        self.log('VULN', f"  → {detail}")
        
        # Guardar inmediatamente
        with open(self.vulns_file, 'w') as f:
            json.dump(self.vulnerabilities, f, indent=2)
        
        return vuln
    
    def success(self, msg): self.log('SUCCESS', f"✅ {msg}")
    def info(self, msg): self.log('INFO', msg)
    def warning(self, msg): self.log('WARNING', f"⚠️  {msg}")
    def error(self, msg): self.log('ERROR', f"❌ {msg}")


logger = VisualLogger()


def connect_to_user_brave():
    """Conectar a Brave EXISTENTE del usuario"""
    
    logger.info("="*70)
    logger.info("🔥 PRIVY PENTEST - BRAVE REAL DEL USUARIO")
    logger.info("="*70)
    logger.info("Conectando a TU Brave con TUS cookies/sesiones...")
    logger.info("="*70)
    logger.info("")
    
    try:
        # Conectar a Brave ya abierto
        logger.info("[SETUP] Buscando tu Brave...")
        
        page = ChromiumPage()
        
        logger.success("Conectado a TU Brave!")
        logger.info("")
        
        # Verificar que es el Brave del usuario
        logger.info("[VERIFICACIÓN] Confirmando que es tu Brave...")
        
        tabs = page.get_tabs()
        logger.info(f"  → {len(tabs)} tabs abiertas en tu Brave")
        
        # Mostrar primeras tabs
        for i, tab in enumerate(tabs[:3]):
            try:
                title = tab.title[:50] if hasattr(tab, 'title') else 'N/A'
                logger.info(f"    Tab {i+1}: {title}")
            except:
                pass
        
        logger.success("¡Confirmado! Es tu Brave normal")
        logger.info("")
        
        return page
    
    except Exception as e:
        logger.error(f"Error conectando: {e}")
        return None


def test_privy_authenticated(page):
    """Testing de Privy usando tus cookies/sesiones"""
    
    logger.test_start("PRIVY HOMEPAGE - Con tus cookies")
    
    try:
        logger.info("Navegando a Privy...")
        page.get('https://privy.io', timeout=15)
        time.sleep(2)
        
        logger.screenshot(page, "privy_homepage")
        
        logger.info(f"URL: {page.url}")
        logger.info(f"Título: {page.title}")
        
        # Verificar si ya estás logueado
        html = page.html.lower()
        
        if any(kw in html for kw in ['dashboard', 'logout', 'sign out', 'account']):
            logger.success("¡Parece que ESTÁS LOGUEADO en Privy!")
            logger.info("Esto es PERFECTO para testing autenticado")
        else:
            logger.info("No estás logueado (normal si no usas Privy)")
        
        time.sleep(1)
        
    except Exception as e:
        logger.error(f"Error: {e}")


def test_auth_privy_visual(page):
    """Testing de auth.privy.io con screenshots"""
    
    logger.test_start("AUTH.PRIVY.IO - Sistema de autenticación")
    
    try:
        logger.info("Navegando a auth.privy.io...")
        page.get('https://auth.privy.io', timeout=15)
        time.sleep(2)
        
        logger.screenshot(page, "auth_privy_initial")
        
        logger.info(f"URL: {page.url}")
        logger.info(f"Título: {page.title}")
        
        # Buscar endpoints expuestos
        logger.info("")
        logger.info("[*] Buscando endpoints en JavaScript...")
        
        endpoints = page.run_js('''
            (() => {
                const endpoints = new Set();
                
                document.querySelectorAll('script').forEach(s => {
                    const text = s.textContent + (s.src || '');
                    const matches = text.match(/["\\'](\\/(api|auth|oauth|login|register)[\\w\\/\\-]*)["\\']/g) || [];
                    matches.forEach(m => {
                        const clean = m.replace(/["\\']/g, '');
                        if (clean.length > 3) endpoints.add(clean);
                    });
                });
                
                return Array.from(endpoints).slice(0, 20);
            })()
        ''')
        
        if endpoints and len(endpoints) > 0:
            logger.info(f"  🎯 {len(endpoints)} endpoints encontrados:")
            for ep in endpoints[:10]:
                logger.info(f"    → {ep}")
        
        time.sleep(1)
        
    except Exception as e:
        logger.error(f"Error: {e}")


def test_dashboard_visual(page):
    """Testing de dashboard con screenshots"""
    
    logger.test_start("DASHBOARD.PRIVY.IO - Panel de desarrolladores")
    
    try:
        logger.info("Navegando a dashboard.privy.io...")
        page.get('https://dashboard.privy.io', timeout=15)
        time.sleep(2)
        
        logger.screenshot(page, "dashboard_privy")
        
        logger.info(f"URL: {page.url}")
        logger.info(f"Título: {page.title}")
        
        # Check si estás logueado
        html = page.html.lower()
        
        if 'login' in html or 'sign in' in html:
            logger.info("  ℹ️  Dashboard requiere login")
            logger.info("  (Si tuvieras cuenta, podríamos testear IDOR autenticado)")
        else:
            logger.success("  ¡Tienes acceso al dashboard!")
            logger.info("  Esto permite testing IDOR profundo")
            
            logger.screenshot(page, "dashboard_logged_in")
        
        time.sleep(1)
        
    except Exception as e:
        logger.error(f"Error: {e}")


def final_report():
    """Reporte final con estadísticas"""
    
    logger.info("")
    logger.info("="*70)
    logger.info("📊 REPORTE FINAL")
    logger.info("="*70)
    logger.info("")
    
    logger.info(f"🧪 Tests ejecutados: {logger.tests_run}")
    logger.info(f"📸 Screenshots tomados: {logger.screenshot_count}")
    logger.info(f"🎯 Vulnerabilidades: {len(logger.vulnerabilities)}")
    logger.info("")
    
    if logger.vulnerabilities:
        logger.info("🚨 VULNERABILIDADES ENCONTRADAS:")
        for v in logger.vulnerabilities:
            logger.info(f"  #{v['id']}: {v['type']} ({v['severity']})")
        logger.info("")
    
    logger.success("💾 Archivos generados:")
    logger.success(f"  - {logger.log_file}")
    logger.success(f"  - {logger.vulns_file}")
    logger.success(f"  - {logger.screenshot_dir}/ ({logger.screenshot_count} screenshots)")
    logger.info("")
    
    logger.info("📂 Revisa los screenshots en:")
    logger.info(f"   {os.path.abspath(logger.screenshot_dir)}")
    logger.info("")


def main():
    """Main con logging visual"""
    
    try:
        # Conectar a Brave del usuario
        page = connect_to_user_brave()
        
        if not page:
            logger.error("No se pudo conectar a tu Brave")
            return
        
        # Tests con screenshots
        test_privy_authenticated(page)
        test_auth_privy_visual(page)
        test_dashboard_visual(page)
        
        # Reporte final
        final_report()
        
        logger.info("✅ Testing completado!")
        logger.info("")
        logger.info("🎯 REVISA:")
        logger.info(f"  1. Log: {logger.log_file}")
        logger.info(f"  2. Screenshots: {logger.screenshot_dir}/")
        logger.info("")
        logger.info("⏳ Tu Brave permanece abierto (no lo cerramos)")
        logger.info("")
    
    except KeyboardInterrupt:
        logger.info("\n\n⚠️  Interrumpido por usuario")
        final_report()
    except Exception as e:
        logger.error(f"Error crítico: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
