"""
🛍️ SHOPIFY SCOPE READER
Extrae el scope del programa de Shopify en HackerOne
"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from DrissionPage import ChromiumPage
import json
import time

def extract_shopify_scope():
    print("="*70)
    print("🛍️ SHOPIFY BUG BOUNTY - SCOPE EXTRACTOR")
    print("="*70)
    
    # Conectar a Brave
    print("\n🌐 Conectando a Brave...")
    page = ChromiumPage()
    print("✅ Conectado\n")
    
    # Navegar a Shopify en HackerOne
    url = 'https://hackerone.com/shopify'
    print(f"📍 Navegando a: {url}\n")
    page.get(url)
    time.sleep(5)
    
    # Screenshot inicial
    page.get_screenshot(path='ShopifyHunt/hackerone_page.png')
    
    # Extraer información visible
    print("📋 Extrayendo información del programa...\n")
    
    # Buscar scope en la página
    scope_data = page.run_js('''
        (() => {
            const data = {
                program_name: null,
                bounty_range: null,
                in_scope: [],
                out_of_scope: [],
                policy_summary: null
            };
            
            // Buscar título del programa
            const title = document.querySelector('h1, h2');
            if (title) data.program_name = title.textContent.trim();
            
            // Buscar rango de bounty
            const bountyElements = document.querySelectorAll('[class*="bounty"], [class*="reward"]');
            for (let el of bountyElements) {
                const text = el.textContent;
                if (text.includes('$')) {
                    data.bounty_range = text.trim();
                    break;
                }
            }
            
            // Buscar assets en scope
            const assetElements = document.querySelectorAll('[class*="asset"], [class*="scope"]');
            for (let el of assetElements) {
                const text = el.textContent.trim();
                if (text && text.length < 200) {
                    data.in_scope.push(text);
                }
            }
            
            // Extraer todo el texto para buscar URLs
            const bodyText = document.body.innerText;
            
            // Buscar dominios de Shopify
            const shopifyDomains = bodyText.match(/[a-z0-9-]+\.shopify\.(com|io|dev|app)/gi);
            if (shopifyDomains) {
                data.in_scope.push(...new Set(shopifyDomains));
            }
            
            return data;
        })()
    ''')
    
    print(f"📊 Programa: {scope_data.get('program_name', 'Shopify')}")
    print(f"💰 Bounty Range: {scope_data.get('bounty_range', 'No disponible')}\n")
    
    print("🎯 IN SCOPE (detectados):")
    for item in scope_data.get('in_scope', [])[:20]:
        if item.strip():
            print(f"   ✅ {item[:100]}")
    
    # Guardar data
    with open('ShopifyHunt/scope_data.json', 'w') as f:
        json.dump(scope_data, f, indent=2)
    
    print(f"\n💾 Data guardada en: ShopifyHunt/scope_data.json")
    
    # URLs conocidas de Shopify para empezar
    known_targets = {
        'main_app': 'https://www.shopify.com',
        'admin': 'https://admin.shopify.com',
        'partners': 'https://partners.shopify.com',
        'app_store': 'https://apps.shopify.com',
        'themes': 'https://themes.shopify.com',
        'help': 'https://help.shopify.com',
        'api': 'https://shopify.dev/api'
    }
    
    print("\n" + "="*70)
    print("🎯 TARGETS CONOCIDOS DE SHOPIFY")
    print("="*70 + "\n")
    
    for name, url in known_targets.items():
        print(f"   {name}: {url}")
    
    with open('ShopifyHunt/known_targets.json', 'w') as f:
        json.dump(known_targets, f, indent=2)
    
    print(f"\n💾 Targets guardados en: ShopifyHunt/known_targets.json")
    
    # Recomendaciones
    print("\n" + "="*70)
    print("💡 VECTORES DE ATAQUE RECOMENDADOS PARA SHOPIFY")
    print("="*70 + "\n")
    
    attack_vectors = [
        "🛒 [HIGH] IDOR en Orders/Invoices (acceso a datos de otros merchants)",
        "💳 [CRITICAL] Payment Processing Bypass (checkout manipulation)",
        "🔐 [HIGH] Authentication Bypass en Admin Panel",
        "📱 [MEDIUM] XSS en Apps/Themes (User-Generated Content)",
        "🔗 [MEDIUM] SSRF en Import/Export funciones",
        "📊 [HIGH] GraphQL Authorization (similar a GitLab pero más superficial)",
        "🎨 [MEDIUM] Template Injection en Liquid templates",
        "🔄 [MEDIUM] Race Conditions en Inventory/Orders",
        "💰 [HIGH] Price Manipulation vía API",
        "🌐 [MEDIUM] Subdomain Takeover (muchos subdomains)"
    ]
    
    for vector in attack_vectors:
        print(f"   {vector}")
    
    print("\n⏳ Navegador permanece abierto para más research...")
    input("Presiona ENTER para cerrar...")
    
    return scope_data

if __name__ == "__main__":
    extract_shopify_scope()
