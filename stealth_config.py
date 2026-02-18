"""
🎯 LAZADA STEALTH CONFIG
Configuración para modo sigiloso - Evita detección de IPS/WAF/Cloudflare

TÉCNICAS ANTI-DETECCIÓN:
- Random delays entre requests (3-8 segundos)
- User-Agent rotation
- Rate limiting estricto
- Request throttling
- Timeout extendidos para no parecer bot
"""

import time
import random

# CONFIGURACIÓN SIGILOSA
STEALTH_CONFIG = {
    # Delays entre requests (segundos)
    'min_delay': 3,
    'max_delay': 8,
    
    # Delays entre tests de mismo tipo
    'payload_delay_min': 5,
    'payload_delay_max': 10,
    
    # Delays entre cambio de página/endpoint
    'page_change_delay': 10,
    
    # Timeouts (más largos = menos sospechoso)
    'page_load_timeout': 20,
    'request_timeout': 15,
    
    # Rate limiting
    'max_requests_per_minute': 10,
    'max_payloads_per_endpoint': 3,  # Reducido de 10 a 3
    
    # User agents (rotar para evitar detección)
    'user_agents': [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    ]
}


def stealth_delay(min_sec=None, max_sec=None):
    """Delay aleatorio para evitar patrones"""
    min_d = min_sec or STEALTH_CONFIG['min_delay']
    max_d = max_sec or STEALTH_CONFIG['max_delay']
    delay = random.uniform(min_d, max_d)
    time.sleep(delay)
    return delay


def payload_delay():
    """Delay más largo entre payloads"""
    return stealth_delay(
        STEALTH_CONFIG['payload_delay_min'],
        STEALTH_CONFIG['payload_delay_max']
    )


def page_change_delay():
    """Delay al cambiar de página"""
    time.sleep(STEALTH_CONFIG['page_change_delay'])


def get_random_user_agent():
    """User agent aleatorio"""
    return random.choice(STEALTH_CONFIG['user_agents'])


# Contador de requests para rate limiting
_request_count = 0
_request_start_time = time.time()


def check_rate_limit():
    """Verifica y aplica rate limiting"""
    global _request_count, _request_start_time
    
    current_time = time.time()
    elapsed = current_time - _request_start_time
    
    # Reset cada minuto
    if elapsed >= 60:
        _request_count = 0
        _request_start_time = current_time
        return
    
    # Si excedemos límite, esperar
    if _request_count >= STEALTH_CONFIG['max_requests_per_minute']:
        wait_time = 60 - elapsed
        if wait_time > 0:
            print(f"      [RATE LIMIT] Esperando {wait_time:.1f}s...")
            time.sleep(wait_time)
            _request_count = 0
            _request_start_time = time.time()
    
    _request_count += 1


def stealth_print(message):
    """Print con timestamp para tracking"""
    timestamp = time.strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}")
