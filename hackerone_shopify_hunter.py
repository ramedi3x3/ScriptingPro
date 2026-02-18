"""
🎯 HACKERONE SHOPIFY HUNTER
Busca automáticamente programas de bug bounty de tiendas Shopify en HackerOne

ESTRATEGIA:
1. Buscar programas en HackerOne que sean tiendas Shopify
2. Filtrar por: nuevos, bounty > $200, activos
3. Extraer targets y scope
4. Guardar en base de datos para análisis
"""

import sys, io, subprocess, time, json, re
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
except ImportError:
    print("❌ DrissionPage no instalado")
    print("pip install DrissionPage")
    sys.exit(1)


def connect_brave():
    """Conecta a Brave"""
    tasklist = subprocess.run(['tasklist'], capture_output=True, text=True).stdout
    
    if 'brave.exe' not in tasklist:
        print("❌ Brave no está abierto. Ábrelo primero.")
        return None
    
    co = ChromiumOptions()
    co.set_browser_path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")
    
    try:
        return ChromiumPage(addr_or_opts=co)
    except Exception as e:
        print(f"❌ Error conectando: {e}")
        return None


def search_hackerone_shopify(page):
    """Busca programas de Shopify en HackerOne"""
    
    print("\n" + "="*70)
    print("🔍 BUSCANDO PROGRAMAS SHOPIFY EN HACKERONE")
    print("="*70)
    
    targets = []
    
    # Búsqueda 1: Directory de programas
    print("\n[1/3] Explorando HackerOne Directory...")
    
    try:
        page.get('https://hackerone.com/directory/programs', timeout=15)
        time.sleep(3)
        
        # Scroll para cargar más programas
        print("   📜 Cargando programas...")
        for i in range(5):
            page.run_js('window.scrollTo(0, document.body.scrollHeight)')
            time.sleep(1.5)
        
        # Extraer programas
        programs = page.run_js('''
            (() => {
                const programs = [];
                const cards = document.querySelectorAll('[class*="program"], [class*="Program"]');
                
                cards.forEach(card => {
                    const text = card.innerText.toLowerCase();
                    const html = card.innerHTML.toLowerCase();
                    
                    // Buscar menciones de shopify, e-commerce, store
                    if (text.includes('shopify') || 
                        text.includes('store') || 
                        text.includes('shop') ||
                        text.includes('commerce') ||
                        text.includes('retail')) {
                        
                        // Extraer nombre y URL
                        const link = card.querySelector('a[href*="/"]');
                        if (link) {
                            programs.push({
                                name: link.innerText || 'Unknown',
                                url: link.href || '',
                                text: text.substring(0, 200)
                            });
                        }
                    }
                });
                
                return programs;
            })()
        ''')
        
        if programs:
            print(f"\n   ✅ Encontrados {len(programs)} programas potenciales:")
            for p in programs[:10]:
                print(f"      → {p['name']}: {p['url']}")
                targets.append(p)
        
    except Exception as e:
        print(f"   ⚠️ Error: {e}")
    
    # Búsqueda 2: Búsqueda directa en HackerOne
    print("\n[2/3] Búsqueda directa de 'shopify'...")
    
    try:
        search_url = 'https://hackerone.com/directory/programs?query=shopify'
        page.get(search_url, timeout=12)
        time.sleep(4)
        
        # Extraer resultados
        results = page.run_js('''
            (() => {
                const results = [];
                const allText = document.body.innerText;
                const links = document.querySelectorAll('a[href*="hackerone.com/"]');
                
                links.forEach(link => {
                    if (link.href.includes('/security') || 
                        link.href.match(/hackerone\\.com\\/[a-z]/)) {
                        results.push({
                            name: link.innerText.trim(),
                            url: link.href
                        });
                    }
                });
                
                return results.slice(0, 20);
            })()
        ''')
        
        if results:
            print(f"   ✅ {len(results)} resultados de búsqueda")
            for r in results[:5]:
                print(f"      → {r['name']}")
                targets.append(r)
        
    except Exception as e:
        print(f"   ⚠️ Error: {e}")
    
    # Búsqueda 3: Programas conocidos de Shopify stores
    print("\n[3/3] Verificando programas conocidos...")
    
    known_shopify_programs = [
        'https://hackerone.com/shopify',
        'https://hackerone.com/shopify-scripts'
    ]
    
    for program_url in known_shopify_programs:
        try:
            print(f"   🔍 Verificando: {program_url}")
            page.get(program_url, timeout=10)
            time.sleep(2)
            
            # Extraer info del programa
            program_info = page.run_js('''
                (() => {
                    const info = {
                        title: document.title,
                        bounty_range: '',
                        scope: [],
                        active: false
                    };
                    
                    const bodyText = document.body.innerText;
                    
                    // Buscar bounty range
                    const bountyMatch = bodyText.match(/\\$\\d+[,\\d]*\\s*-\\s*\\$\\d+[,\\d]*/);
                    if (bountyMatch) {
                        info.bounty_range = bountyMatch[0];
                    }
                    
                    // Buscar scope URLs
                    const urls = bodyText.match(/https?:\\/\\/[\\w\\-.]+(\\.[a-z]{2,})+[^\\s]*/gi);
                    if (urls) {
                        info.scope = urls.slice(0, 10);
                    }
                    
                    // Verificar si está activo
                    info.active = bodyText.toLowerCase().includes('active') || 
                                  bodyText.toLowerCase().includes('accepting');
                    
                    return info;
                })()
            ''')
            
            if program_info:
                print(f"      ✅ {program_info['title']}")
                print(f"         Bounty: {program_info.get('bounty_range', 'N/A')}")
                print(f"         Activo: {program_info.get('active', False)}")
                print(f"         Scope items: {len(program_info.get('scope', []))}")
                
                targets.append({
                    'url': program_url,
                    'info': program_info
                })
        
        except Exception as e:
            print(f"      ⚠️ Error: {e}")
    
    return targets


def analyze_shopify_store(page, url):
    """Analiza una tienda Shopify para detectar info útil"""
    
    print(f"\n🔍 Analizando: {url}")
    
    try:
        page.get(url, timeout=10)
        time.sleep(2)
        
        # Detectar Shopify
        is_shopify = page.run_js('''
            (() => {
                const html = document.documentElement.innerHTML;
                const shopify_indicators = [
                    'myshopify.com',
                    'shopify.com',
                    'cdn.shopify',
                    'Shopify.theme',
                    'ShopifyAnalytics'
                ];
                
                for (let indicator of shopify_indicators) {
                    if (html.includes(indicator)) {
                        return true;
                    }
                }
                return false;
            })()
        ''')
        
        if is_shopify:
            print("   ✅ Es tienda Shopify!")
            
            # Extraer más info
            info = page.run_js('''
                (() => {
                    return {
                        title: document.title,
                        has_checkout: !!document.querySelector('[href*="checkout"]'),
                        has_cart: !!document.querySelector('[href*="cart"]'),
                        has_login: !!document.querySelector('[href*="login"], [href*="account"]'),
                        endpoints: Array.from(document.querySelectorAll('script[src]'))
                            .map(s => s.src)
                            .filter(src => src.includes('shopify') || src.includes('cdn'))
                            .slice(0, 5)
                    };
                })()
            ''')
            
            print(f"      Título: {info.get('title', 'N/A')}")
            print(f"      Checkout: {info.get('has_checkout', False)}")
            print(f"      Cart: {info.get('has_cart', False)}")
            print(f"      Login: {info.get('has_login', False)}")
            
            return info
        else:
            print("   ❌ No parece ser Shopify")
            return None
            
    except Exception as e:
        print(f"   ⚠️ Error: {e}")
        return None


def main():
    """Función principal"""
    
    print("="*70)
    print("🎯 HACKERONE SHOPIFY HUNTER")
    print("="*70)
    print(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Conectar a Brave
    print("[PASO 1] Conectando a Brave...")
    page = connect_brave()
    
    if not page:
        print("\n❌ No se pudo conectar. Abre Brave e intenta de nuevo.")
        return
    
    print("✅ Conectado\n")
    
    # Buscar programas
    print("[PASO 2] Buscando programas Shopify...")
    targets = search_hackerone_shopify(page)
    
    # Guardar resultados
    print(f"\n[PASO 3] Guardando resultados...")
    
    output_file = f'shopify_targets_{int(time.time())}.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(targets, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Guardado en: {output_file}")
    
    # Resumen
    print("\n" + "="*70)
    print("📊 RESUMEN")
    print("="*70)
    print(f"\n✅ Total de targets encontrados: {len(targets)}")
    print(f"📁 Archivo: {output_file}")
    print("\nPróximos pasos:")
    print("1. Revisar el archivo JSON con los targets")
    print("2. Visitar cada programa para confirmar scope y bounties")
    print("3. Comenzar reconnaissance en los targets más prometedores")
    
    print("\n⏰ Presiona CTRL+C para cerrar\n")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n👋 ¡Buena caza!")


if __name__ == "__main__":
    main()
