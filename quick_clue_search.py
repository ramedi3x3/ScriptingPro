"""
🔍 BRAVE GAMES - BÚSQUEDA RÁPIDA DE PISTAS
Investigación más agresiva y rápida
"""

import sys, io, subprocess, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
except ImportError:
    print("❌ DrissionPage no instalado")
    sys.exit(1)


def quick_search():
    """Búsqueda rápida de pistas"""
    
    print("="*70)
    print("🔍 BÚSQUEDA RÁPIDA DE PISTAS - BRAVE GAMES")
    print("="*70)
    
    # Verificar Brave
    tasklist = subprocess.run(['tasklist'], capture_output=True, text=True).stdout
    if 'brave.exe' not in tasklist:
        print("\n❌ Brave no está abierto")
        print("Por favor abre Brave y ejecuta de nuevo")
        return
    
    # Conectar
    co = ChromiumOptions()
    co.set_browser_path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")
    
    try:
        page = ChromiumPage(addr_or_opts=co)
        print("✅ Conectado a Brave\n")
    except Exception as e:
        print(f"❌ Error: {e}")
        return
    
    # === BÚSQUEDA 1: Twitter @FanonClub ===
    print("🐦 [1/3] Revisando @FanonClub...\n")
    
    try:
        page.get('https://twitter.com/FanonClub', timeout=12)
        time.sleep(4)
        
        # Screenshot
        ts = int(time.time())
        screenshot_1 = f'twitter_search_{ts}.png'
        page.get_screenshot(path=screenshot_1)
        print(f"   📸 Screenshot: {screenshot_1}")
        
        # Extraer TODO el texto visible
        all_text = page.run_js('document.body.innerText')
        
        if all_text:
            # Buscar palabras clave
            keywords = ['round 3', 'locker', 'clue', 'letter', 'code', 'fanon', 'brave games']
            
            print("\n   🔍 Búsqueda de palabras clave:")
            for kw in keywords:
                if kw.lower() in all_text.lower():
                    # Extraer contexto
                    idx = all_text.lower().find(kw.lower())
                    context = all_text[max(0, idx-100):min(len(all_text), idx+100)]
                    print(f"\n   ✅ '{kw}' encontrado:")
                    print(f"      {context.strip()}")
        
    except Exception as e:
        print(f"   ⚠️ Error en Twitter: {e}")
    
    # === BÚSQUEDA 2: Locker Wall ===
    print("\n\n🔓 [2/3] Revisando Locker Wall...\n")
    
    try:
        page.get('https://fanon.club/games/brave', timeout=10)
        time.sleep(3)
        
        # Screenshot
        screenshot_2 = f'locker_search_{ts}.png'
        page.get_screenshot(path=screenshot_2)
        print(f"   📸 Screenshot: {screenshot_2}")
        
        # Extraer TODO el texto
        all_text = page.run_js('document.body.innerText')
        
        if all_text:
            print("\n   📋 Texto completo del Locker Wall:")
            print("   " + "="*60)
            
            # Mostrar primeras líneas relevantes
            lines = [l.strip() for l in all_text.split('\n') if l.strip()]
            for line in lines[:30]:
                if any(kw in line.lower() for kw in ['locker', 'round', 'clue', 'letter', 'code']):
                    print(f"   → {line}")
        
    except Exception as e:
        print(f"   ⚠️ Error en Locker Wall: {e}")
    
    # === BÚSQUEDA 3: Buscar tweets específicos con letra clues ===
    print("\n\n🔎 [3/3] Buscando 'brave games clues' en Twitter...\n")
    
    try:
        search_url = 'https://twitter.com/search?q=brave%20games%20round%203%20clues%20fanon&src=typed_query&f=live'
        page.get(search_url, timeout=12)
        time.sleep(4)
        
        screenshot_3 = f'twitter_clues_search_{ts}.png'
        page.get_screenshot(path=screenshot_3)
        print(f"   📸 Screenshot: {screenshot_3}")
        
        # Buscar tweets
        tweets = page.run_js('''
            (() => {
                const results = [];
                const articles = document.querySelectorAll('article');
                
                articles.forEach(article => {
                    const text = article.innerText;
                    if (text.toLowerCase().includes('round 3') || 
                        text.toLowerCase().includes('clue') ||
                        text.toLowerCase().includes('letter')) {
                        results.push(text.substring(0, 300));
                    }
                });
                
                return results.slice(0, 5);
            })()
        ''')
        
        if tweets and len(tweets) > 0:
            print("\n   ✅ Tweets relevantes encontrados:")
            for i, tweet in enumerate(tweets, 1):
                print(f"\n   📝 Tweet #{i}:")
                print(f"      {tweet[:250]}...")
        else:
            print("   ⚠️ No se encontraron tweets específicos")
        
    except Exception as e:
        print(f"   ⚠️ Error buscando tweets: {e}")
    
    # === RESULTADO ===
    print("\n\n" + "="*70)
    print("📊 BÚSQUEDA COMPLETADA")
    print("="*70)
    print(f"\n✅ Screenshots guardados:")
    print(f"   - {screenshot_1}")
    print(f"   - {screenshot_2}")
    print(f"   - {screenshot_3}")
    print("\nRevisa los screenshots y el output de arriba para pistas.")
    print("\n⏰ Presiona CTRL+C para cerrar\n")
    
    # Mantener abierto
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n👋 ¡Suerte!")


if __name__ == "__main__":
    quick_search()
