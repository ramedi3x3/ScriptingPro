"""
Scripting Pro - Utilidades Generales
Funciones helper y utilidades comunes para todo el framework
"""

import os
import json
import yaml
import hashlib
import re
from datetime import datetime
from typing import Dict, List, Optional, Any
from colorama import Fore, Style, init

# Inicializar colorama para outputs con colores
init(autoreset=True)


class Logger:
    """
    Sistema de logging con colores para la consola
    """
    
    LEVELS = {
        'DEBUG': Fore.CYAN,
        'INFO': Fore.GREEN,
        'WARNING': Fore.YELLOW,
        'ERROR': Fore.RED,
        'SUCCESS': Fore.GREEN + Style.BRIGHT,
        'CRITICAL': Fore.RED + Style.BRIGHT
    }
    
    def __init__(self, verbose=False):
        self.verbose = verbose
        
    def log(self, message: str, level: str = 'INFO'):
        """Log message with color coding"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        color = self.LEVELS.get(level, Fore.WHITE)
        
        if level == 'DEBUG' and not self.verbose:
            return
            
        print(f"{Fore.WHITE}[{timestamp}]{Style.RESET_ALL} {color}[{level}]{Style.RESET_ALL} {message}")
    
    def debug(self, message: str):
        """Log debug message"""
        self.log(message, 'DEBUG')
    
    def info(self, message: str):
        """Log info message"""
        self.log(message, 'INFO')
    
    def warning(self, message: str):
        """Log warning message"""
        self.log(message, 'WARNING')
    
    def error(self, message: str):
        """Log error message"""
        self.log(message, 'ERROR')
    
    def success(self, message: str):
        """Log success message"""
        self.log(message, 'SUCCESS')
    
    def critical(self, message: str):
        """Log critical error"""
        self.log(message, 'CRITICAL')


class ConfigManager:
    """
    Gestor de configuración para cargar archivos YAML
    """
    
    def __init__(self, config_dir: str = "configuracion"):
        self.config_dir = config_dir
        self.config = {}
        self.scope = {}
        
    def load_settings(self) -> Dict:
        """Load main settings from ajustes.yaml"""
        settings_file = os.path.join(self.config_dir, "ajustes.yaml")
        
        if not os.path.exists(settings_file):
            raise FileNotFoundError(f"Configuration file not found: {settings_file}")
        
        with open(settings_file, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        return self.config
    
    def load_scope(self) -> Dict:
        """Load scope configuration from alcance.yaml"""
        scope_file = os.path.join(self.config_dir, "alcance.yaml")
        
        if not os.path.exists(scope_file):
            raise FileNotFoundError(f"Scope file not found: {scope_file}")
        
        with open(scope_file, 'r', encoding='utf-8') as f:
            self.scope = yaml.safe_load(f)
        
        return self.scope
    
    def get(self, key: str, default=None):
        """Get configuration value by key (dot notation supported)"""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        
        return value if value is not None else default
    
    def is_in_scope(self, target: str) -> bool:
        """Check if target is in scope"""
        if not self.scope:
            self.load_scope()
        
        in_scope_domains = self.scope.get('en_alcance', {}).get('dominios', [])
        out_of_scope = self.scope.get('fuera_alcance', {}).get('dominios', [])
        
        # Check if explicitly out of scope
        for excluded in out_of_scope:
            if self._match_domain(target, excluded):
                return False
        
        # Check if in scope
        for allowed in in_scope_domains:
            if self._match_domain(target, allowed):
                return True
        
        return False
    
    def _match_domain(self, target: str, pattern: str) -> bool:
        """Match domain against pattern (supports wildcards)"""
        # Convert wildcard pattern to regex
        pattern = pattern.replace('.', r'\.')
        pattern = pattern.replace('*', '.*')
        pattern = f'^{pattern}$'
        
        return bool(re.match(pattern, target, re.IGNORECASE))


class FileManager:
    """
    Gestor de archivos para entrada/salida
    """
    
    @staticmethod
    def read_file(filepath: str) -> str:
        """Read entire file content"""
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    
    @staticmethod
    def read_lines(filepath: str) -> List[str]:
        """Read file lines as list"""
        with open(filepath, 'r', encoding='utf-8') as f:
            return [line.strip() for line in f if line.strip()]
    
    @staticmethod
    def write_file(filepath: str, content: str):
        """Write content to file"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
    
    @staticmethod
    def write_lines(filepath: str, lines: List[str]):
        """Write lines to file"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
    
    @staticmethod
    def load_json(filepath: str) -> Dict:
        """Load JSON file"""
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    @staticmethod
    def save_json(filepath: str, data: Dict, pretty=True):
        """Save data as JSON"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            if pretty:
                json.dump(data, f, indent=2, ensure_ascii=False)
            else:
                json.dump(data, f, ensure_ascii=False)


class URLParser:
    """
    Utilidades para parsing y manipulación de URLs
    """
    
    @staticmethod
    def extract_domain(url: str) -> Optional[str]:
        """Extract domain from URL"""
        pattern = r'(?:https?://)?(?:www\.)?([^/]+)'
        match = re.search(pattern, url)
        return match.group(1) if match else None
    
    @staticmethod
    def extract_root_domain(domain: str) -> Optional[str]:
        """Extract root domain (example.com from sub.example.com)"""
        parts = domain.split('.')
        if len(parts) >= 2:
            return '.'.join(parts[-2:])
        return domain
    
    @staticmethod
    def is_valid_url(url: str) -> bool:
        """Validate if string is a valid URL"""
        pattern = r'^https?://[^\s/$.?#].[^\s]*$'
        return bool(re.match(pattern, url))
    
    @staticmethod
    def is_valid_domain(domain: str) -> bool:
        """Validate if string is a valid domain"""
        pattern = r'^([a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}$'
        return bool(re.match(pattern, domain))
    
    @staticmethod
    def normalize_url(url: str) -> str:
        """Normalize URL (add http:// if missing, remove trailing slash)"""
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        return url.rstrip('/')


class HashGenerator:
    """
    Generador de hashes para deduplicación
    """
    
    @staticmethod
    def md5(text: str) -> str:
        """Generate MD5 hash"""
        return hashlib.md5(text.encode()).hexdigest()
    
    @staticmethod
    def sha256(text: str) -> str:
        """Generate SHA256 hash"""
        return hashlib.sha256(text.encode()).hexdigest()
    
    @staticmethod
    def hash_url(url: str) -> str:
        """Generate hash for URL (normalized)"""
        normalized = URLParser.normalize_url(url)
        return HashGenerator.md5(normalized)


class Deduplicator:
    """
    Sistema de deduplicación de resultados
    """
    
    def __init__(self):
        self.seen_hashes = set()
    
    def is_duplicate(self, item: str) -> bool:
        """Check if item is duplicate"""
        item_hash = HashGenerator.md5(item)
        if item_hash in self.seen_hashes:
            return True
        self.seen_hashes.add(item_hash)
        return False
    
    def add(self, item: str):
        """Add item to seen set"""
        item_hash = HashGenerator.md5(item)
        self.seen_hashes.add(item_hash)
    
    def clear(self):
        """Clear all seen items"""
        self.seen_hashes.clear()
    
    def filter_list(self, items: List[str]) -> List[str]:
        """Filter list to remove duplicates"""
        unique = []
        for item in items:
            if not self.is_duplicate(item):
                unique.append(item)
        return unique


class ProgressTracker:
    """
    Tracker de progreso para operaciones largas
    """
    
    def __init__(self, total: int, description: str = "Processing"):
        self.total = total
        self.current = 0
        self.description = description
        
    def update(self, increment: int = 1):
        """Update progress"""
        self.current += increment
        percentage = (self.current / self.total) * 100 if self.total > 0 else 0
        print(f"\r{self.description}: {self.current}/{self.total} ({percentage:.1f}%)", end='', flush=True)
    
    def finish(self):
        """Mark as complete"""
        print()  # New line


# Instancia global del logger (puede ser usado en cualquier módulo)
logger = Logger()


def banner():
    """
    Mostrar banner del framework
    """
    banner_text = f"""
{Fore.CYAN}╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║   {Fore.GREEN}███████╗ ██████╗██████╗ ██╗██████╗ ████████╗██╗███╗   ██╗ {Fore.CYAN}║
║   {Fore.GREEN}██╔════╝██╔════╝██╔══██╗██║██╔══██╗╚══██╔══╝██║████╗  ██║ {Fore.CYAN}║
║   {Fore.GREEN}███████╗██║     ██████╔╝██║██████╔╝   ██║   ██║██╔██╗ ██║ {Fore.CYAN}║
║   {Fore.GREEN}╚════██║██║     ██╔══██╗██║██╔═══╝    ██║   ██║██║╚██╗██║ {Fore.CYAN}║
║   {Fore.GREEN}███████║╚██████╗██║  ██║██║██║        ██║   ██║██║ ╚████║ {Fore.CYAN}║
║   {Fore.GREEN}╚══════╝ ╚═════╝╚═╝  ╚═╝╚═╝╚═╝        ╚═╝   ╚═╝╚═╝  ╚═══╝ {Fore.CYAN}║
║                                                               ║
║              {Fore.YELLOW}Professional Pentesting Framework{Fore.CYAN}                ║
║                     {Fore.WHITE}v1.0.0 - 2026{Fore.CYAN}                          ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝{Style.RESET_ALL}
"""
    print(banner_text)


if __name__ == "__main__":
    # Tests
    banner()
    logger.info("Utilidades cargadas correctamente")
    logger.success("Sistema inicializado")
