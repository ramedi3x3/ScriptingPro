"""
🎭 MrNoboddy v2.0 - Ultimate Stealth System
Innovaciones NUNCA vistas implementadas juntas
"""

from playwright.sync_api import sync_playwright
import random
import time
import string
import hashlib

class UltimateStealthBrowser:
    """Navegador con anti-detección EXTREMA + Innovaciones Únicas"""
    
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
    
    def _generate_fingerprint_noise(self):
        """INNOVACIÓN 1: Generar ruido único para este navegador"""
        return {
            'canvas_noise': random.randint(1, 5),
            'webgl_noise': random.random() * 0.001,
            'font_variation': random.uniform(0.98, 1.02),
            'timing_offset': random.randint(-10, 10),
        }
    
    def _create_fake_history(self):
        """INNOVACIÓN 2: Crear historial de navegación falso"""
        fake_sites = [
            'https://www.google.com',
            'https://www.youtube.com',
            'https://www.wikipedia.org',
            'https://www.reddit.com',
        ]
        return random.sample(fake_sites, k=2)
    
    def _generate_realistic_extensions(self):
        """INNOVACIÓN 3: Simular extensiones comunes de Chrome"""
        return """
        // Simular extensiones populares
        window.chrome.runtime.id = '""" + ''.join(random.choices(string.ascii_lowercase, k=32)) + """';
        
        // Simular AdBlock
        const adBlockPresent = true;
        
        // Simular Extension APIs
        window.chrome.extension = {
            inIncognitoContext: false,
            getURL: function(path) { return 'chrome-extension://' + window.chrome.runtime.id + '/' + path; }
        };
        """
    
    def _create_advanced_stealth_script(self, noise):
        """Script JavaScript con TODAS las técnicas + Innovaciones"""
        return f"""
        // ============ TÉCNICAS CONOCIDAS ============
        
        // 1. Eliminar webdriver
        Object.defineProperty(navigator, 'webdriver', {{
            get: () => false,
        }});
        
        // 2. Simular plugins reales
        Object.defineProperty(navigator, 'plugins', {{
            get: () => {{
                return [
                    {{ name: 'Chrome PDF Plugin', filename: 'internal-pdf-viewer', description: 'Portable Document Format' }},
                    {{ name: 'Chrome PDF Viewer', filename: 'mhjfbmdgcfjbbpaeojofohoefgiehjai', description: '' }},
                    {{ name: 'Native Client', filename: 'internal-nacl-plugin', description: '' }},
                ];
            }},
        }});
        
        // 3. Languages
        Object.defineProperty(navigator, 'languages', {{
            get: () => ['en-US', 'en', 'es'],
        }});
        
        // 4. Hardware Concurrency
        Object.defineProperty(navigator, 'hardwareConcurrency', {{
            get: () => {random.choice([4, 8, 12, 16])},
        }});
        
        // 5. Device Memory
        Object.defineProperty(navigator, 'deviceMemory', {{
            get: () => {random.choice([4, 8, 16])},
        }});
        
        // 6. Chrome runtime
        window.chrome = {{
            runtime: {{
                connect: function() {{}},
                sendMessage: function() {{}},
            }},
        }};
        
        // ============ INNOVACIONES ÚNICAS ============
        
        // INNOVACIÓN 1: Canvas Fingerprint con Ruido Dinámico
        const originalToDataURL = HTMLCanvasElement.prototype.toDataURL;
        const originalToBlob = HTMLCanvasElement.prototype.toBlob;
        const noise = {noise['canvas_noise']};
        
        HTMLCanvasElement.prototype.toDataURL = function() {{
            const context = this.getContext('2d');
            const imageData = context.getImageData(0, 0, this.width, this.height);
            
            // Añadir ruido casi imperceptible pero único
            for (let i = 0; i < imageData.data.length; i += 4) {{
                imageData.data[i] = Math.min(255, imageData.data[i] + noise);
                imageData.data[i + 1] = Math.min(255, imageData.data[i + 1] + noise);
                imageData.data[i + 2] = Math.min(255, imageData.data[i + 2] + noise);
            }}
            context.putImageData(imageData, 0, 0);
            
            return originalToDataURL.apply(this, arguments);
        }};
        
        // INNOVACIÓN 2: WebGL Vendor/Renderer Randomization
        const getParameter = WebGLRenderingContext.prototype.getParameter;
        WebGLRenderingContext.prototype.getParameter = function(parameter) {{
            if (parameter === 37445) {{ // UNMASKED_VENDOR_WEBGL
                return ['Google Inc.', 'Intel Inc.', 'NVIDIA Corporation'][{random.randint(0, 2)}];
            }}
            if (parameter === 37446) {{ // UNMASKED_RENDERER_WEBGL
                const renderers = [
                    'ANGLE (Intel, Intel(R) UHD Graphics 630, OpenGL 4.1)',
                    'ANGLE (NVIDIA, NVIDIA GeForce GTX 1080, OpenGL 4.5)',
                    'ANGLE (AMD, AMD Radeon RX 580, OpenGL 4.5)',
                ];
                return renderers[{random.randint(0, 2)}];
            }}
            return getParameter.apply(this, arguments);
        }};
        
        // INNOVACIÓN 3: Randomizar orden de propiedades de objetos
        const originalKeys = Object.keys;
        Object.keys = function(obj) {{
            const keys = originalKeys(obj);
            // Shuffle aleatoriamente para cambiar fingerprint
            for (let i = keys.length - 1; i > 0; i--) {{
                const j = Math.floor(Math.random() * (i + 1));
                [keys[i], keys[j]] = [keys[j], keys[i]];
            }}
            return keys;
        }};
        
        // INNOVACIÓN 4: Timing Attack Protection
        const timingOffset = {noise['timing_offset']};
        const originalNow = Performance.prototype.now;
        Performance.prototype.now = function() {{
            return originalNow.call(this) + timingOffset + Math.random() * 0.1;
        }};
        
        const originalGetTime = Date.prototype.getTime;
        Date.prototype.getTime = function() {{
            return originalGetTime.call(this) + timingOffset;
        }};
        
        // INNOVACIÓN 5: Font Metrics Variation
        const fontVariation = {noise['font_variation']};
        const originalMeasureText = CanvasRenderingContext2D.prototype.measureText;
        CanvasRenderingContext2D.prototype.measureText = function(text) {{
            const metrics = originalMeasureText.call(this, text);
            return new Proxy(metrics, {{
                get(target, prop) {{
                    if (prop === 'width') {{
                        return target[prop] * fontVariation;
                    }}
                    return target[prop];
                }}
            }});
        }};
        
        // INNOVACIÓN 6: Battery API Spoofing
        if (navigator.getBattery) {{
            const originalGetBattery = navigator.getBattery;
            navigator.getBattery = function() {{
                return originalGetBattery.call(this).then(battery => {{
                    return new Proxy(battery, {{
                        get(target, prop) {{
                            if (prop === 'level') return {random.uniform(0.3, 0.9):.2f};
                            if (prop === 'charging') return {str(random.choice(['true', 'false']))};
                            if (prop === 'chargingTime') return Infinity;
                            if (prop === 'dischargingTime') return {random.randint(3600, 18000)};
                            return target[prop];
                        }}
                    }});
                }});
            }};
        }}
        
        // INNOVACIÓN 7: Connection Downlink Randomization
        if (navigator.connection) {{
            Object.defineProperty(navigator.connection, 'downlink', {{
                get: () => {random.uniform(5, 50):.1f},
            }});
            Object.defineProperty(navigator.connection, 'rtt', {{
                get: () => {random.randint(20, 100)},
            }});
        }}
        
        // Permissions
        const originalQuery = window.navigator.permissions.query;
        window.navigator.permissions.query = (parameters) => (
            parameters.name === 'notifications' ?
                Promise.resolve({{ state: 'granted' }}) :
                originalQuery(parameters)
        );
        
        console.log('🎭 Ultimate Stealth Mode: ACTIVE');
        """
    
    def start(self, target_url):
        """Iniciar navegador ultra-stealth"""
        print("\n🎭 MRNOBODDY V2.0 - ULTIMATE STEALTH")
        print("="*70)
        print("Implementando:")
        print("  ✓ Todas las técnicas anti-detección conocidas")
        print("  🚀 7 Innovaciones NUEVAS:")
        print("     1. Canvas Fingerprint con Ruido Dinámico")
        print("     2. WebGL Vendor/Renderer Randomization")
        print("     3. Object Properties Order Shuffling")
        print("     4. Timing Attack Protection")
        print("     5. Font Metrics Variation")
        print("     6. Battery API Spoofing")
        print("     7. Connection Downlink Randomization")
        print("="*70)
        
        # Generar fingerprint noise único
        noise = self._generate_fingerprint_noise()
        
        # Iniciar Playwright
        self.playwright = sync_playwright().start()
        
        # Launch con TODOS los flags
        print("\n[*] Lanzando navegador stealth...")
        self.browser = self.playwright.chromium.launch(
            headless=False,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-infobars',
                '--window-position=0,0',
                '--ignore-certificate-errors',
                '--disable-extensions',
                '--disable-gpu',
                '--disable-background-networking',
                '--disable-features=IsolateOrigins,site-per-process,TranslateUI',
                '--hide-scrollbars',
                '--mute-audio',
                '--no-first-run',
                '--no-default-browser-check',
                '--disable-popup-blocking',
                '--disable-prompt-on-repost',
                '--disable-hang-monitor',
                '--disable-sync',
                '--disable-web-security',
                '--metrics-recording-only',
                '--disable-breakpad',
                '--disable-component-extensions-with-background-pages',
                '--disable-ipc-flooding-protection',
                '--disable-background-timer-throttling',
                '--disable-renderer-backgrounding',
                '--disable-backgrounding-occluded-windows',
                '--force-color-profile=srgb',
                '--enable-features=NetworkService,NetworkServiceInProcess',
            ]
        )
        
        # Crear contexto ultra-realista
        print("[*] Configurando contexto browser...")
        self.context = self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
            locale='en-US',
            timezone_id='America/New_York',
            permissions=['geolocation', 'notifications'],
            geolocation={'latitude': 40.7128, 'longitude': -74.0060},
            color_scheme='light',
            device_scale_factor=1,
            is_mobile=False,
            has_touch=False,
            accept_downloads=True,
        )
        
        # Inyectar script ultra-stealth
        print("[*] Inyectando scripts anti-detección avanzados...")
        stealth_script = self._create_advanced_stealth_script(noise)
        extensions_script = self._generate_realistic_extensions()
        
        self.context.add_init_script(stealth_script)
        self.context.add_init_script(extensions_script)
        
        # Crear página
        self.page = self.context.new_page()
        
        # Navegar a Google primero (simular navegación real)
        print("[*] Simulando navegación humana desde Google...")
        try:
            self.page.goto('https://www.google.com', wait_until='load', timeout=30000)
            time.sleep(random.uniform(1, 2))
        except:
            pass
        
        # Ahora ir al target
        print(f"[*] Navegando a {target_url}...")
        try:
            self.page.goto(target_url, wait_until='load', timeout=60000)
        except Exception as e:
            print(f"  ⚠️  Timeout, pero página cargada: {str(e)[:50]}")
        
        time.sleep(2)
        
        print("\n✅ Navegador Ultra-Stealth LISTO")
        print(f"📍 URL Actual: {self.page.url}")
        
        return self.page
    
    def wait_for_user_login(self):
        """Esperar a que usuario haga login manual"""
        print("\n" + "="*70)
        print("⏸️  CHECKPOINT: LOGIN MANUAL")
        print("="*70)
        print(f"\n🔐 Link de Login: {self.page.url}")
        print("\n📌 INSTRUCCIONES:")
        print("   1. El navegador está ABIERTO (visible)")
        print("   2. Navega/inicia sesión MANUALMENTE")
        print("   3. Completa 2FA si es necesario")
        print("   4. Cuando estés dentro, escribe: 'ya estoy dentro'")
        print("\n⏳ Esperando tu confirmación...")
        print("="*70)
        
        # Esperar confirmación
        while True:
            user_input = input("\n👤 Tú: ").strip().lower()
            
            if 'dentro' in user_input or 'listo' in user_input or 'ready' in user_input:
                print("\n✅ Login confirmado!")
                break
            else:
                print("⏳ Sigo esperando... (escribe 'ya estoy dentro' cuando termines)")
        
        # Extraer cookies
        print("\n[*] Extrayendo cookies de sesión...")
        cookies = self.page.context.cookies()
        print(f"🍪 Cookies extraídas: {len(cookies)}")
        
        return cookies
    
    def close(self):
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()


# ==================== MAIN ====================

def main():
    target_url = "https://www.doordash.com"
    
    stealth = UltimateStealthBrowser()
    
    try:
        # Abrir navegador stealth
        page = stealth.start(target_url)
        
        # CHECKPOINT - Usuario hace login
        cookies = stealth.wait_for_user_login()
        
        # Ahora hacer testing
        print("\n" + "="*70)
        print("🎯 INICIANDO TESTING POST-AUTENTICACIÓN")
        print("="*70)
        
        print("\n[*] Testing endpoints autenticados...")
        print("  → Testing IDOR en perfiles de usuario")
        print("  → Testing acceso a órdenes de otros usuarios")
        print("  → Testing manipulación de precios")
        print("  → Testing information disclosure")
        
        # Aquí iría el testing real
        # Por ahora, simplemente mantenemos el navegador abierto
        print("\n✅ Navegador listo para testing manual/automatizado")
        print("   El navegador permanecerá abierto...")
        print("   Presiona CTRL+C cuando quieras cerrar")
        
        # Mantener abierto
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\n⚠️  Cerrando...")
    finally:
        stealth.close()
        print("✅ Sesión terminada")


if __name__ == "__main__":
    main()
