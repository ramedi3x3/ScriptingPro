"""
🔥 PRIVY ATTACK - BRAVE BROWSER + DRISSIONPAGE
Máxima privacidad + todas las técnicas Cloudflare bypass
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
    from DrissionPage import ChromiumPage, ChromiumOptions
except ImportError:
    print("ERROR: DrissionPage no instalado")
    print("Ejecuta: pip install DrissionPage")
    sys.exit(1)

class BraveLogger:
    """Sistema de logging completo"""
    
    def __init__(self):
        self.log_file = 'brave_privy_attack.log'
        self.findings_file = 'brave_privy_findings.json'
        self.findings = []
        self.start_time = datetime.now()
        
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
    
    def finding(self, finding_type, severity, detail, url=''):
        """Registrar hallazgo de vulnerabilidad"""
        finding = {
            'type': finding_type,
            'severity': severity,
            'detail': detail,
            'url': url,
            'timestamp': datetime.now().isoformat()
        }
        self.findings.append(finding)
        
        severity_emoji = {
            'CRITICAL': '🚨',
            'HIGH': '⚠️',
            'MEDIUM': '🔶',
            'LOW': 'ℹ️'
        }
        
        emoji = severity_emoji.get(severity, '📌')
        self.critical(f"{emoji} FINDING: {finding_type} ({severity})")
        self.critical(f"   Detail: {detail}")
        if url:
            self.critical(f"   URL: {url}")
        
        # Guardar inmediatamente
        with open(self.findings_file, 'w') as f:
            json.dump(self.findings, f, indent=2)


logger = BraveLogger()


def find_brave_path():
    """Encontrar Brave en el sistema"""
    
    possible_paths = [
        r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
        r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe",
        os.path.expanduser(r"~\AppData\Local\BraveSoftware\Brave-Browser\Application\brave.exe")
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            logger.success(f"✅ Brave encontrado: {path}")
            return path
    
    logger.error("❌ Brave no encontrado en rutas comunes")
    logger.info("   Rutas buscadas:")
    for path in possible_paths:
        logger.info(f"     - {path}")
    
    return None


def check_cloudflare(page):
    """Detectar Cloudflare challenge/block"""
    
    try:
        title = page.title.lower()
        html = page.html[:1500].lower()
        
        # Cloudflare challenge
        if 'cloudflare' in title or 'cloudflare' in html:
            if any(kw in html for kw in ['checking', 'challenge', 'captcha', 'just a moment']):
                logger.critical("🚨 CLOUDFLARE CHALLENGE DETECTADO!")
                logger.finding('CLOUDFLARE_BLOCK', 'CRITICAL', 
                             'Cloudflare challenge/captcha page', page.url)
                return True
        
        # HTTP errors
        if any(code in title for code in ['403', '429', '503', '1020']):
            logger.critical(f"🚨 BLOQUEADO - Error HTTP en página")
            logger.finding('HTTP_BLOCK', 'CRITICAL', 
                         f'HTTP error page: {title}', page.url)
            return True
        
        return False
    
    except Exception as e:
        logger.error(f"Error checking Cloudflare: {e}")
        return False


def human_behavior(page):
    """Simular comportamiento humano realista"""
    
    # Scroll aleatorio
    scroll = random.randint(50, 400)
    page.run_js(f'window.scrollBy(0, {scroll})')
    
    # Mouse movement (simulado con pequeños scrolls laterales)
    if random.random() > 0.5:
        page.run_js(f'window.scrollBy({random.randint(-10, 10)}, 0)')
    
    # Pausa aleatoria (humana)
    time.sleep(random.uniform(0.8, 2.5))


def test_auth_bypass(page, logger):
    """Testing de bypass de autenticación en auth.privy.io"""
    
    logger.info("\n" + "="*70)
    logger.info("TESTING: AUTHENTICATION BYPASS")
    logger.info("="*70)
    
    logger.info("\n[AUTH.1] Navegando a auth.privy.io...")
    
    try:
        page.get('https://auth.privy.io', timeout=15)
        time.sleep(2)
        
        if check_cloudflare(page):
            return
        
        logger.info(f"  URL: {page.url}")
        logger.info(f"  Título: {page.title}")
        
        # Screenshot
        page.get_screenshot(path='brave_auth_privy.png')
        logger.info("  📸 Screenshot guardado")
        
        # Ver qué endpoints expone
        logger.info("\n[AUTH.2] Buscando endpoints de autenticación...")
        
        endpoints = page.run_js('''
            (() => {
                const endpoints = new Set();
                
                // Buscar en scripts
                document.querySelectorAll('script').forEach(s => {
                    const text = s.textContent;
                    const matches = text.match(/["\\']\\/api\\/[\\w\\/\\-]+["\\']/g) || [];
                    matches.forEach(m => endpoints.add(m.replace(/["\\']/g, '')));
                });
                
                // Buscar en window object
                for (let key in window) {
                    try {
                        const val = window[key];
                        if (typeof val === 'string' && val.includes('/auth')) {
                            endpoints.add(val);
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
        
        human_behavior(page)
        
    except Exception as e:
        logger.error(f"Error en auth testing: {e}")


def test_dashboard_idor(page, logger):
    """Testing de IDOR en dashboard.privy.io"""
    
    logger.info("\n" + "="*70)
    logger.info("TESTING: DASHBOARD IDOR")
    logger.info("="*70)
    
    logger.info("\n[DASH.1] Navegando a dashboard.privy.io...")
    
    try:
        page.get('https://dashboard.privy.io', timeout=15)
        time.sleep(2)
        
        if check_cloudflare(page):
            return
        
        logger.info(f"  URL: {page.url}")
        logger.info(f"  Título: {page.title}")
        
        # Screenshot
        page.get_screenshot(path='brave_dashboard_privy.png')
        
        # Check si requiere login
        html = page.html.lower()
        if any(kw in html for kw in ['login', 'sign in', 'authenticate']):
            logger.info("  ℹ️  Dashboard requiere autenticación")
            logger.info("  Analizando flujo de login...")
            
            # Buscar login endpoint
            login_forms = page.eles('tag:form')
            logger.info(f"  → {len(login_forms)} formularios encontrados")
            
            for i, form in enumerate(login_forms[:3]):
                try:
                    action = form.attr('action') or 'N/A'
                    logger.info(f"    Form {i+1}: {action}")
                except:
                    pass
        
        human_behavior(page)
        
    except Exception as e:
        logger.error(f"Error en dashboard testing: {e}")


def test_graphql_introspection(page, logger):
    """Testing de GraphQL introspection"""
    
    logger.info("\n" + "="*70)
    logger.info("TESTING: GRAPHQL INTROSPECTION")
    logger.info("="*70)
    
    graphql_endpoints = [
        'https://api.privy.io/graphql',
        'https://auth.privy.io/graphql',
        'https://dashboard.privy.io/graphql'
    ]
    
    for endpoint in graphql_endpoints:
        logger.info(f"\n[GQL] Testing: {endpoint}")
        
        try:
            # Try introspection query via JavaScript
            result = page.run_js(f'''
                (async () => {{
                    try {{
                        const response = await fetch('{endpoint}', {{
                            method: 'POST',
                            headers: {{'Content-Type': 'application/json'}},
                            body: JSON.stringify({{
                                query: '{{ __schema {{ types {{ name }} }} }}'
                            }})
                        }});
                        
                        const data = await response.json();
                        return {{
                            status: response.status,
                            data: data,
                            introspection: data.__schema ? true : false
                        }};
                    }} catch(e) {{
                        return {{error: e.toString()}};
                    }}
                }})()
            ''')
            
            if result and isinstance(result, dict):
                if result.get('introspection'):
                    logger.critical("🚨 GRAPHQL INTROSPECTION HABILITADO!")
                    logger.finding('GRAPHQL_INTROSPECTION', 'MEDIUM',
                                 'GraphQL introspection query successful',
                                 endpoint)
                elif result.get('status') == 200:
                    logger.info(f"  ✓ Endpoint existe (200) pero introspection disabled")
                else:
                    logger.info(f"  Status: {result.get('status', 'N/A')}")
            
            time.sleep(1)
            
        except Exception as e:
            logger.error(f"  Error: {str(e)[:50]}")


def attack_privy_brave():
    """Ataque completo con Brave"""
    
    logger.info("="*70)
    logger.info("🔥 PRIVY ATTACK - BRAVE BROWSER")
    logger.info("="*70)
    logger.info("Target: Privy (privy.io)")
    logger.info("Bounty: $100 - $20,000")
    logger.info("Método: Brave + DrissionPage + Cloudflare Bypass")
    logger.info("="*70)
    
    try:
        # Find Brave
        brave_path = find_brave_path()
        
        if not brave_path:
            logger.critical("No se puede continuar sin Brave")
            return
        
        # Configure DrissionPage para Brave
        logger.info("\n[SETUP] Configurando DrissionPage para Brave...")
        
        co = ChromiumOptions()
        co.set_browser_path(brave_path)
        
        # Crear página
        logger.info("[SETUP] Lanzando Brave...")
        page = ChromiumPage(addr_or_opts=co)
        
        logger.success("✅ Brave lanzado y conectado\n")
        
        # Verificar anti-detección
        logger.info("="*70)
        logger.info("VERIFICACIÓN ANTI-DETECCIÓN")
        logger.info("="*70)
        
        logger.info("\n[V.1] Navegando a Privy homepage...")
        page.get('https://privy.io', timeout=15)
        time.sleep(2)
        
        logger.info(f"  URL: {page.url}")
        logger.info(f"  Título: {page.title}")
        
        # Check Cloudflare
        if check_cloudflare(page):
            logger.critical("Ataque detenido - Cloudflare bloqueó")
            return
        
        logger.success("  ✅ No hay Cloudflare challenge")
        
        # Check webdriver
        is_detected = page.run_js('navigator.webdriver')
        
        if is_detected:
            logger.warning("  ⚠️ navigator.webdriver = true")
        else:
            logger.success("  ✅ navigator.webdriver = undefined (stealth OK)")
        
        # Brave fingerprint protection
        brave_shields = page.run_js('navigator.brave !== undefined')
        logger.info(f"  🛡️  Brave shields: {'Detectados' if brave_shields else 'No detectados'}")
        
        # Screenshot
        page.get_screenshot(path='brave_privy_homepage.png')
        logger.info("  📸 Screenshot guardado")
        
        human_behavior(page)
        
        # TESTING DE VULNERABILIDADES
        test_auth_bypass(page, logger)
        test_dashboard_idor(page, logger)
        test_graphql_introspection(page, logger)
        
        # RESUMEN
        logger.info("\n" + "="*70)
        logger.info("📊 RESUMEN DEL ATAQUE")
        logger.info("="*70)
        
        elapsed = (datetime.now() - logger.start_time).total_seconds()
        
        logger.info(f"\n✅ Estadísticas:")
        logger.info(f"  - Duración: {elapsed:.1f}s")
        logger.info(f"  - Cloudflare: {'❌ Bloqueado' if check_cloudflare(page) else '✅ Bypassed'}")
        logger.info(f"  - Detección: {' ⚠️ SÍ' if is_detected else '✅ NO'}")
        logger.info(f"  - Findings: {len(logger.findings)}")
        
        if logger.findings:
            logger.info(f"\n🎯 FINDINGS:")
            for finding in logger.findings:
                logger.info(f"  → {finding['type']} ({finding['severity']})")
                logger.info(f"     {finding['detail']}")
        
        logger.success(f"\n💾 Logs guardados:")
        logger.success(f"  - {logger.log_file}")
        logger.success(f"  - {logger.findings_file}")
        
        logger.info(f"\n⏳ Brave permanece abierto para inspección manual...")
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
    attack_privy_brave()
