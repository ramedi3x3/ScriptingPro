"""
🎯 BRAVE GAMES ROUND 3 - INVESTIGADOR AUTOMÁTICO
Investiga automáticamente las pistas del juego

FUNCIÓN:
1. Conecta a tu sesión de Brave (donde ya estás logueado)
2. Investiga Twitter de @FanonClub buscando pistas
3. Examina el Locker Wall
4. Extrae información relevante
5. Te da la recomendación final
"""

import sys, io, subprocess, time, re
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
except ImportError:
    print("❌ ERROR: DrissionPage no instalado")
    print("Instalar con: pip install DrissionPage")
    sys.exit(1)


def connect_brave():
    """Conecta a Brave existente"""
    
    # Verificar Brave
    tasklist = subprocess.run(['tasklist'], capture_output=True, text=True).stdout
    
    if 'brave.exe' not in tasklist:
        print("❌ Brave no está abierto")
        print("✅ SOLUCIÓN: Abre Brave manualmente primero")
        return None
    
    # Configurar
    co = ChromiumOptions()
    co.set_browser_path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")
    
    try:
        page = ChromiumPage(addr_or_opts=co)
        return page
    except Exception as e:
        print(f"❌ Error al conectar: {e}")
        return None


def investigate_twitter(page):
    """Investiga Twitter de @FanonClub"""
    
    print("\n" + "="*70)
    print("🐦 INVESTIGANDO TWITTER @FanonClub")
    print("="*70)
    
    try:
        print("\n[1/3] Navegando a @FanonClub...")
        page.get('https://twitter.com/FanonClub', timeout=15)
        time.sleep(3)
        
        print("✅ Página cargada")
        
        # Capturar screenshot
        screenshot_name = f'fanon_twitter_{int(time.time())}.png'
        page.get_screenshot(path=screenshot_name)
        print(f"📸 Screenshot guardado: {screenshot_name}")
        
        # Extraer tweets recientes
        print("\n[2/3] Extrayendo tweets recientes...")
        
        tweets_data = page.run_js('''
            (() => {
                const tweets = [];
                const articles = document.querySelectorAll('article[data-testid="tweet"]');
                
                for (let i = 0; i < Math.min(articles.length, 10); i++) {
                    const article = articles[i];
                    const textEl = article.querySelector('[data-testid="tweetText"]');
                    const timeEl = article.querySelector('time');
                    
                    if (textEl) {
                        tweets.push({
                            text: textEl.innerText,
                            time: timeEl ? timeEl.getAttribute('datetime') : 'unknown'
                        });
                    }
                }
                
                return tweets;
            })()
        ''')
        
        if tweets_data:
            print(f"\n✅ Encontrados {len(tweets_data)} tweets recientes:\n")
            
            clues_found = []
            
            for idx, tweet in enumerate(tweets_data, 1):
                print(f"📝 Tweet #{idx}")
                print(f"   Fecha: {tweet['time']}")
                print(f"   Texto: {tweet['text'][:150]}...")
                
                # Buscar pistas
                text_lower = tweet['text'].lower()
                
                if any(keyword in text_lower for keyword in ['round 3', 'locker', 'clue', 'letter', 'code']):
                    print("   🎯 ¡POSIBLE PISTA DETECTADA!")
                    clues_found.append(tweet['text'])
                
                print()
            
            return clues_found
        else:
            print("⚠️ No se pudieron extraer tweets (protección de Twitter)")
            return []
            
    except Exception as e:
        print(f"❌ Error investigando Twitter: {e}")
        return []


def investigate_locker_wall(page):
    """Investiga el Locker Wall del juego"""
    
    print("\n" + "="*70)
    print("🔓 INVESTIGANDO LOCKER WALL")
    print("="*70)
    
    try:
        print("\n[1/3] Navegando al Locker Wall...")
        
        # Intentar diferentes URLs posibles
        urls_to_try = [
            'https://fanon.club/games/brave',
            'https://fanon.dailygames.review',
            'https://dailygames.review/brave'
        ]
        
        loaded = False
        for url in urls_to_try:
            try:
                print(f"   Intentando: {url}")
                page.get(url, timeout=10)
                time.sleep(2)
                
                # Verificar que cargó
                title = page.title
                if title and 'brave' in title.lower():
                    print(f"   ✅ Cargado: {title}")
                    loaded = True
                    break
            except:
                continue
        
        if not loaded:
            print("⚠️ No se pudo cargar el Locker Wall")
            print("   Verifica manualmente la URL correcta")
            return None
        
        # Screenshot
        screenshot_name = f'locker_wall_{int(time.time())}.png'
        page.get_screenshot(path=screenshot_name)
        print(f"📸 Screenshot guardado: {screenshot_name}")
        
        # Buscar información de lockers
        print("\n[2/3] Buscando información de lockers...")
        
        locker_info = page.run_js('''
            (() => {
                // Buscar cualquier texto que mencione "locker", "code", "clue"
                const bodyText = document.body.innerText;
                
                const keywords = ['locker', 'code', 'clue', 'letter', 'fanon', 'round 3'];
                const findings = [];
                
                keywords.forEach(keyword => {
                    const regex = new RegExp(`.{0,50}${keyword}.{0,50}`, 'gi');
                    const matches = bodyText.match(regex);
                    if (matches) {
                        findings.push(...matches.slice(0, 3));
                    }
                });
                
                return findings;
            })()
        ''')
        
        if locker_info:
            print("\n✅ Información encontrada en Locker Wall:")
            for info in locker_info[:10]:
                print(f"   → {info}")
        
        return locker_info
        
    except Exception as e:
        print(f"❌ Error investigando Locker Wall: {e}")
        return None


def analyze_clues(twitter_clues, locker_info):
    """Analiza todas las pistas encontradas"""
    
    print("\n" + "="*70)
    print("🧠 ANÁLISIS DE PISTAS")
    print("="*70)
    
    all_text = ""
    
    if twitter_clues:
        all_text += " ".join(twitter_clues)
    
    if locker_info:
        all_text += " " + " ".join(locker_info)
    
    # Buscar patrones
    patterns = {
        'letters': re.findall(r'\b[A-Z]{5,}\b', all_text),
        'words': re.findall(r'\b(fanon|brave|vault|token|prize|reward)\b', all_text.lower()),
        'numbers': re.findall(r'\b\d{1,3}\b', all_text)
    }
    
    print("\n📊 Patrones encontrados:")
    print(f"   Palabras mayúsculas (5+ letras): {patterns['letters'][:10]}")
    print(f"   Palabras clave: {set(patterns['words'])}")
    print(f"   Números: {patterns['numbers'][:10]}")
    
    # Análisis simple
    text_lower = all_text.lower()
    
    recommendations = []
    
    if 'fanon' in text_lower:
        recommendations.append(('FANON', 90, 'Mencionado en pistas'))
    
    if 'brave' in text_lower:
        recommendations.append(('BRAVE', 70, 'Nombre del navegador'))
    
    if 'vault' in text_lower:
        recommendations.append(('VAULT', 60, 'Tema del juego'))
    
    return recommendations


def main():
    """Función principal"""
    
    print("="*70)
    print("🎯 BRAVE GAMES ROUND 3 - INVESTIGADOR AUTOMÁTICO")
    print("="*70)
    print(f"⏰ Hora actual: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Conectar
    print("[PASO 1] Conectando a Brave...")
    page = connect_brave()
    
    if not page:
        print("\n❌ NO se pudo conectar a Brave")
        print("\n✅ SOLUCIÓN:")
        print("   1. Abre Brave manualmente")
        print("   2. Ve a fanon.club/games/brave")
        print("   3. Ejecuta este script de nuevo")
        return
    
    print("✅ Conectado a Brave\n")
    
    # Investigar Twitter
    print("[PASO 2] Investigando Twitter...")
    twitter_clues = investigate_twitter(page)
    
    # Esperar un poco
    time.sleep(2)
    
    # Investigar Locker Wall
    print("\n[PASO 3] Investigando Locker Wall...")
    locker_info = investigate_locker_wall(page)
    
    # Analizar
    print("\n[PASO 4] Analizando pistas...")
    recommendations = analyze_clues(twitter_clues, locker_info)
    
    # RESULTADO FINAL
    print("\n" + "="*70)
    print("🎯 RESULTADO FINAL")
    print("="*70)
    
    if recommendations:
        recommendations.sort(key=lambda x: x[1], reverse=True)
        
        print("\n📊 RECOMENDACIONES (ordenadas por confianza):")
        print()
        
        for word, confidence, reason in recommendations:
            print(f"   {confidence}% → {word}")
            print(f"           Razón: {reason}")
            print()
        
        # Mejor candidato
        best_word = recommendations[0][0]
        best_confidence = recommendations[0][1]
        
        print("="*70)
        print(f"✨ RECOMENDACIÓN PRINCIPAL: {best_word}")
        print(f"   Confianza: {best_confidence}%")
        print("="*70)
        
    else:
        print("\n⚠️ No se encontraron pistas específicas")
        print("\n🎯 RECOMENDACIÓN POR DEFECTO: FANON")
        print("   Razón: Es la única pista que mencionaste originalmente")
    
    print("\n📸 Screenshots guardados en el directorio actual")
    print("\n⏰ Navegador permanece abierto para que verifiques manualmente")
    print("   Ahora ve a la página del juego e ingresa la palabra")
    print("\n   Presiona CTRL+C cuando termines\n")
    
    # Mantener abierto
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n👋 ¡Buena suerte con el juego!")


if __name__ == "__main__":
    main()
