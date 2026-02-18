# 🚀 Guía de Inicio Rápido - Scripting Pro

## Instalación en 3 Pasos

### 1. Instalar Dependencias

```bash
cd ScriptingPro
pip install -r requirements.txt
```

### 2. Instalar Nmap (si no lo tienes)

**En Kali Linux / Debian / Ubuntu:**
```bash
sudo apt update
sudo apt install nmap python3-nmap
```

**En Windows:**
- Descarga desde: https://nmap.org/download.html
- Instala Nmap
- Ejecuta: `pip install python-nmap`

### 3. Configurar Alcance (Opcional)

```bash
nano configuracion/alcance.yaml
```

Edita y agrega tu target autorizado:
```yaml
en_alcance:
  dominios:
    - "*.tu-target.com"
```

---

## 🎯 Uso Básico

### Reconocimiento Rápido

```bash
# Reconocimiento básico
python scriptingpro.py reconocer -d ejemplo.com

# Reconocimiento profundo (más completo pero más lento)
python scriptingpro.py reconocer -d ejemplo.com --profundo
```

**Salida:** `salida/reconocimiento/ejemplo.com/recon_ejemplo.com.json`

### Escaneo de Vulnerabilidades

#### Paso 1: Crear archivo con URLs

Crea un archivo `targets.txt`:
```
https://ejemplo.com/search?q=test
https://ejemplo.com/user?id=123
https://ejemplo.com/page?name=home
```

#### Paso 2: Ejecutar Escáner

```bash
# Escanear XSS
python scriptingpro.py escanear xss -i targets.txt

# Escanear SQL Injection
python scriptingpro.py escanear sqli -i targets.txt

# Escanear IDOR
python scriptingpro.py escanear idor -i targets.txt

# Escanear TODO (XSS + SQLi + IDOR)
python scriptingpro.py escanear todos -i targets.txt
```

**Salida:** `salida/escaneos/scan_[tipo].json`

### Generar Reporte Profesional

```bash
# Reporte en Markdown
python scriptingpro.py reportar -i salida/escaneos/scan_todos.json -f markdown

# Reporte en JSON
python scriptingpro.py reportar -i salida/escaneos/scan_todos.json -f json
```

**Salida:** `salida/reportes/reporte.md`

---

## ⚡ Pipeline Automático Completo

```bash
# Ejecuta: Reconocimiento → Escaneo → Reporte (TODO EN UNO)
python scriptingpro.py auto -d ejemplo.com --profundo
```

Esto ejecutará automáticamente:
1. Reconocimiento completo
2. Escaneo de todos los hosts encontrados
3. Generación de reporte final

---

## 🎓 Ejemplos Prácticos

### Ejemplo 1: Bug Bounty en HackerOne

```bash
# 1. Configurar alcance
nano configuracion/alcance.yaml
# Agregar: *.target.com

# 2. Reconocimiento
python scriptingpro.py reconocer -d target.com --profundo -o target_recon.json

# 3. Revisar hosts encontrados
cat target_recon.json | grep "live_hosts"

# 4. Crear lista de URLs manualmente o automáticamente
# (el pipeline auto hace esto por ti)

# 5. Escanear
python scriptingpro.py escanear todos -i urls.txt -o target_scan.json

# 6. Generar reporte
python scriptingpro.py reportar -i target_scan.json -f markdown -o reporte_target.md
```

### Ejemplo 2: Práctica en HackTheBox

```bash
# Escanear máquina de práctica
python scriptingpro.py reconocer -d 10.10.10.123 --profundo

# Crear targets.txt con endpoints encontrados
echo "http://10.10.10.123/login.php?user=admin" > targets.txt

# Escanear SQLi
python scriptingpro.py escanear sqli -i targets.txt -v
```

### Ejemplo 3: Testing Rápido

```bash
# Test rápido en una URL específica
echo "https://testphp.vulnweb.com/artists.php?artist=1" > test.txt

# Escanear SQLi
python scriptingpro.py escanear sqli -i test.txt -v

# Ver resultados inmediatamente
cat salida/escaneos/scan_sqli.json
```

---

## 🔧 Opciones Avanzadas

### Modo Verboso (Ver Todo)

```bash
python scriptingpro.py reconocer -d ejemplo.com -v
```

### Usar con Burp Suite (Proxy)

1. Editar `configuracion/ajustes.yaml`:
```yaml
proxy:
  habilitado: true
  http: "http://127.0.0.1:8080"
  https: "http://127.0.0.1:8080"
```

2. Ejecutar normalmente:
```bash
python scriptingpro.py escanear xss -i targets.txt
```

Todas las peticiones pasarán por Burp Suite.

### Configurar API Keys

Editar `configuracion/ajustes.yaml`:
```yaml
api_keys:
  securitytrails: "TU_API_KEY_AQUI"
  shodan: "TU_API_KEY_AQUI"
```

Esto mejora el reconocimiento de subdominios.

---

## 📁 Estructura de Salidas

```
salida/
├── reconocimiento/
│   └── ejemplo.com/
│       └── recon_ejemplo.com.json
├── escaneos/
│   ├── scan_xss.json
│   ├── scan_sqli.json
│   └── scan_todos.json
└── reportes/
    └── reporte.md
```

---

## ⚠️ Recordatorios Importantes

1. ✅ **Siempre** obtén permiso antes de escanear
2. ✅ **Configura el alcance** en `configuracion/alcance.yaml`
3. ✅ **Lee las reglas** del programa de bug bounty
4. ✅ **Respeta rate limits** para no causar DoS
5. ✅ **Reporta responsablemente** tus hallazgos

---

## 🆘 Troubleshooting

### Error: "ModuleNotFoundError"

```bash
pip install -r requirements.txt --force-reinstall
```

### Error: "Nmap not found"

```bash
sudo apt install nmap python3-nmap
```

### Error: "Permission denied" en escaneo de puertos

```bash
# Algunos escaneos requieren root
sudo python scriptingpro.py reconocer -d ejemplo.com --profundo
```

---

## 📚 Recursos para Practicar

### Ambientes Legales y Seguros:

1. **DVWA** - http://www.dvwa.co.uk/
2. **WebGoat** - https://owasp.org/www-project-webgoat/
3. **Juice Shop** - https://owasp.org/www-project-juice-shop/
4. **HackTheBox** - https://hackthebox.com
5. **TryHackMe** - https://tryhackme.com
6. **PortSwigger Academy** - https://portswigger.net/web-security

### Plataformas de Bug Bounty:

1. **HackerOne** - https://hackerone.com
2. **Bugcrowd** - https://bugcrowd.com
3. **Intigriti** - https://intigriti.com

---

## 💡 Tips para Maximizar Bounties

1. **Automatiza lo repetitivo**: Usa Scripting Pro para reconocimiento y escaneo básico
2. **Enfoque manual en lo complejo**: Los big bounties vienen de lógica de negocio y chains
3. **Documenta todo**: Usa el generador de reportes para profesionalismo
4. **Diversifica**: No te enfoques solo en un tipo de vulnerabilidad
5. **Sé paciente**: El reconocimiento profundo toma tiempo pero vale la pena

---

**¡Happy Hacking! 🎯**

*Recuerda: El pentesting ético es una carrera de maratón, no de sprint.*
