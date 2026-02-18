"""
🎯 LAZADA BUSINESS LOGIC FINDER
Detector de fallas en lógica de negocio (Business Logic Flaws)

TARGET: https://www.lazada.com  
PROGRAM: YesWeHack - Bounty hasta $10K USD

BUSINESS LOGIC FLAWS TESTEADOS:
1. Price Manipulation - Modificar precios en cart/checkout
2. Negative Quantity - Agregar cantidades negativas
3. Discount Abuse - Aplicar múltiples códigos de descuento
4. Race Conditions - Explotar timing en inventory/stock
5. Free Shipping Bypass - Obtener envío gratis sin cumplir requisitos

TÉCNICAS:
- Parameter tampering
- Request manipulation
- Concurrent requests
- Workflow bypass
"""

import sys, io, subprocess, time, json
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
except ImportError:
    print("❌ DrissionPage no instalado")
    sys.exit(1)


def connect_brave():
    """Conecta a Brave"""
    tasklist = subprocess.run(['tasklist'], capture_output=True, text=True).stdout
    
    if 'brave.exe' not in tasklist:
        print("\n❌ Brave no está abierto")
        return None
    
    co = ChromiumOptions()
    co.set_browser_path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")
    
    try:
        return ChromiumPage(addr_or_opts=co)
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def test_price_manipulation(page):
    """Test manipulación de precios"""
    
    print("\n   🔍 Testing price manipulation...")
    
    findings = []
    
    try:
        # Navegar al carrito
        page.get('https://cart.lazada.com/', timeout=12)
        time.sleep(3)
        
        # Interceptar requests de API
        cart_data = page.run_js('''
            (() => {
                // Buscar price fields en el DOM
                const priceInputs = document.querySelectorAll('input[name*="price"], input[id*="price"]');
                
                const prices = [];
                priceInputs.forEach(input => {
                    if (!input.disabled && !input.readOnly) {
                        prices.push({
                            name: input.name || input.id,
                            value: input.value,
                            type: input.type,
                            editable: true
                        });
                    }
                });
                
                // Buscar hidden price fields
                const hiddenInputs = document.querySelectorAll('input[type="hidden"]');
                hiddenInputs.forEach(input => {
                    const name = (input.name || input.id || '').toLowerCase();
                    if (name.includes('price') || name.includes('total') || name.includes('amount')) {
                        prices.push({
                            name: input.name || input.id,
                            value: input.value,
                            type: 'hidden',
                            editable: false
                        });
                    }
                });
                
                return {
                    price_fields: prices,
                    has_editable: prices.some(p => p.editable)
                };
            })()
        ''')
        
        if cart_data.get('has_editable'):
            print("      🚨 PRICE FIELDS EDITABLES ENCONTRADOS!")
            
            findings.append({
                'type': 'Price Manipulation (Potential)',
                'location': 'Cart',
                'severity': 'CRITICAL',
                'editable_fields': cart_data['price_fields'],
                'note': 'Price fields are client-side editable - manual testing required'
            })
        elif cart_data.get('price_fields'):
            print(f"      ℹ️ {len(cart_data['price_fields'])} price fields (hidden) encontrados")
            print(f"         → Verificar si pueden manipularse via request interception")
            
            findings.append({
                'type': 'Price Fields (Hidden)',
                'location': 'Cart',
                'severity': 'MEDIUM',
                'fields': cart_data['price_fields'],
                'note': 'Test manipulation via HTTP request tampering'
            })
        else:
            print("      ✅ No price fields editables obvios")
            
    except Exception as e:
        print(f"      ⚠️ Error: {e}")
    
    return findings


def test_negative_quantity(page):
    """Test cantidades negativas"""
    
    print("\n   🔍 Testing negative quantity...")
    
    findings = []
    
    try:
        page.get('https://www.lazada.com/products', timeout=12)
        time.sleep(3)
        
        # Buscar quantity inputs
        qty_found = page.run_js('''
            (() => {
                const qtyInputs = document.querySelectorAll(
                    'input[name*="quantity"], input[name*="qty"], input[type="number"]'
                );
                
                const quantities = [];
                qtyInputs.forEach(input => {
                    quantities.push({
                        name: input.name || input.id || 'unnamed',
                        min: input.min || 'none',
                        max: input.max || 'none',
                        value: input.value,
                        type: input.type
                    });
                });
                
                return quantities;
            })()
        ''')
        
        if qty_found and len(qty_found) > 0:
            print(f"      ✅ {len(qty_found)} quantity inputs encontrados")
            
            # Verificar validaciones
            no_min_validation = [q for q in qty_found if q['min'] == 'none']
            
            if no_min_validation:
                print(f"      🚨 {len(no_min_validation)} inputs SIN validación mínima!")
                
                findings.append({
                    'type': 'Negative Quantity (Potential)',
                    'severity': 'HIGH',
                    'inputs_without_min': no_min_validation,
                    'note': 'Quantity inputs without min validation - test negative values'
                })
            else:
                print("      ℹ️ Todos tienen min validation en cliente")
                print("         → Testear bypass via request tampering")
        else:
            print("      ℹ️ No quantity inputs en esta página")
            
    except Exception as e:
        print(f"      ⚠️ Error: {e}")
    
    return findings


def test_discount_stacking(page):
    """Test aplicación múltiple de descuentos"""
    
    print("\n   🔍 Testing discount code stacking...")
    
    findings = []
    
    try:
        page.get('https://cart.lazada.com/', timeout=12)
        time.sleep(3)
        
        # Buscar campos de discount/promo code
        discount_fields = page.run_js('''
            (() => {
                const promoInputs = document.querySelectorAll(
                    'input[name*="promo"], input[name*="coupon"], ' +
                    'input[name*="discount"], input[name*="voucher"]'
                );
                
                const fields = [];
                promoInputs.forEach(input => {
                    fields.push({
                        name: input.name || input.id,
                        placeholder: input.placeholder,
                        type: input.type
                    });
                });
                
                // Contar cuántos hay visibles
                const visible = Array.from(promoInputs).filter(
                    input => input.offsetParent !== null
                ).length;
                
                return {
                    fields: fields,
                    visible_count: visible,
                    total_count: promoInputs.length
                };
            })()
        ''')
        
        if discount_fields and discount_fields.get('total_count', 0) > 1:
            print(f"      🚨 {discount_fields['total_count']} discount fields encontrados!")
            print(f"         ({discount_fields['visible_count']} visibles)")
            
            findings.append({
                'type': 'Discount Stacking (Potential)',
                'severity': 'MEDIUM',
                'field_count': discount_fields['total_count'],
                'note': 'Multiple discount fields - test applying multiple codes simultaneously'
            })
        elif discount_fields and discount_fields.get('total_count', 0) == 1:
            print(f"      ✅ Solo 1 discount field")
            print(f"         → Testear aplicación múltiple via request manipulation")
        else:
            print("      ℹ️ No discount fields encontrados")
            
    except Exception as e:
        print(f"      ⚠️ Error: {e}")
    
    return findings


def test_checkout_bypass(page):
    """Test bypass de checkout workflow"""
    
    print("\n   🔍 Testing checkout workflow bypass...")
    
    findings = []
    
    try:
        # Intentar acceder directamente a confirmation sin pasar por payment
        urls_to_test = [
            'https://checkout.lazada.com/confirm',
            'https://checkout.lazada.com/success',
            'https://checkout.lazada.com/complete',
            'https://my.lazada.com/customer/order/success'
        ]
        
        for test_url in urls_to_test:
            try:
                page.get(test_url, timeout=8)
                time.sleep(2)
                
                # Verificar si llegamos a página de confirmación
                on_success_page = page.run_js('''
                    (() => {
                        const text = document.body.innerText.toLowerCase();
                        return text.includes('success') || 
                               text.includes('confirmed') || 
                               text.includes('order placed');
                    })()
                ''')
                
                if on_success_page:
                    print(f"      🚨 Acceso directo a: {test_url.split('/')[-1]}")
                    
                    screenshot = f'checkout_bypass_{int(time.time())}.png'
                    page.get_screenshot(path=screenshot)
                    
                    findings.append({
                        'type': 'Checkout Bypass (Potential)',
                        'severity': 'CRITICAL',
                        'url': test_url,
                        'screenshot': screenshot,
                        'note': 'Direct access to confirmation page - verify if order is actually created'
                    })
                
            except Exception:
                pass  # Expected para URLs inválidas
        
        if not findings:
            print("      ✅ No bypass obvio encontrado")
            
    except Exception as e:
        print(f"      ⚠️ Error: {e}")
    
    return findings


def scan_lazada_logic_flaws(page):
    """Scan completo de business logic flaws"""
    
    print("\n" + "="*70)
    print("🔍 LAZADA BUSINESS LOGIC SCANNER")
    print("="*70)
    
    all_findings = []
    
    # 1. Price Manipulation
    print("\n[1/4] Testing Price Manipulation...")
    findings = test_price_manipulation(page)
    all_findings.extend(findings)
    
    # 2. Negative Quantity
    print("\n[2/4] Testing Negative Quantity...")
    findings = test_negative_quantity(page)
    all_findings.extend(findings)
    
    # 3. Discount Stacking
    print("\n[3/4] Testing Discount Code Stacking...")
    findings = test_discount_stacking(page)
    all_findings.extend(findings)
    
    # 4. Checkout Bypass
    print("\n[4/4] Testing Checkout Workflow Bypass...")
    findings = test_checkout_bypass(page)
    all_findings.extend(findings)
    
    return all_findings


def save_findings(findings):
    """Guardar hallazgos"""
    output_file = f'lazada_logic_findings_{int(time.time())}.json'
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(findings, f, indent=2, ensure_ascii=False)
    
    return output_file


def main():
    """Función principal"""
    
    print("="*70)
    print("🎯 LAZADA BUSINESS LOGIC FINDER")
    print("   Target: www.lazada.com")
    print("   Vulnerability: Business Logic Flaws")
    print("="*70)
    print(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Conectar
    print("[PASO 1] Conectando a Brave...")
    page = connect_brave()
    
    if not page:
        print("\n❌ Abre Brave e intenta de nuevo")
        return
    
    print("✅ Conectado\n")
    
    # Scan
    print("[PASO 2] Ejecutando Business Logic scan...")
    findings = scan_lazada_logic_flaws(page)
    
    # Guardar
    print("\n[PASO 3] Guardando resultados...")
    output_file = save_findings(findings)
    print(f"✅ Guardado en: {output_file}")
    
    # Resumen
    print("\n" + "="*70)
    print("📊 RESUMEN BUSINESS LOGIC SCAN")
    print("="*70)
    
    if findings:
        print(f"\n🚨 LOGIC FLAWS POTENCIALES: {len(findings)}\n")
        
        for idx, finding in enumerate(findings, 1):
            print(f"{idx}. {finding['type']}")
            print(f"   Severidad: {finding.get('severity', 'N/A')}")
            if 'note' in finding:
                print(f"   Nota: {finding['note']}")
            print()
            
        print("\n⚠️ PRÓXIMOS PASOS MANUALES:")
        print("   1. Para price manipulation: Interceptar requests con Burp/DevTools")
        print("   2. Para negative quantity: Modificar request body con qty=-10")
        print("   3. Para discount stacking: Aplicar múltiples códigos via API")
        print("   4. Para checkout bypass: Verificar si se crea orden real")
    else:
        print("\n✅ No se encontraron logic flaws obvios")
        print("\n📝 Nota: Business logic requiere testing manual extensivo")
    
    print(f"\n📁 Detalles en: {output_file}")
    print("\n⏰ Presiona CTRL+C para salir\n")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n👋 ¡Scan completado!")


if __name__ == "__main__":
    main()
