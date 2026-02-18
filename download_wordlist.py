"""
Descarga rockyou.txt y wordlists masivos
"""
import urllib.request
import os

def download_wordlist(url, filename):
    print(f"Descargando: {filename}")
    print(f"URL: {url}")
    try:
        urllib.request.urlretrieve(url, filename)
        
        # Contar líneas
        with open(filename, 'r', encoding='latin-1', errors='ignore') as f:
            count = sum(1 for _ in f)
        
        size_mb = os.path.getsize(filename) / (1024 * 1024)
        print(f"✅ Descargado: {count:,} passwords ({size_mb:.1f} MB)")
        return count
    except Exception as e:
        print(f"❌ Error: {e}")
        return 0

# Crear directorio
os.makedirs('wordlists', exist_ok=True)

print("="*70)
print("🔥 DESCARGANDO WORDLISTS PROFESIONALES")
print("="*70 + "\n")

# Top 100k (rápido para empezar)
count1 = download_wordlist(
    "https://raw.githubusercontent.com/danielmiessler/SecLists/master/Passwords/Common-Credentials/10-million-password-list-top-100000.txt",
    "wordlists/top-100k.txt"
)

print("\n" + "="*70)
print(f"✅ LISTO! {count1:,} passwords descargadas")
print("="*70)
