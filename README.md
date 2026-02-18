# Scripting Pro - Framework Profesional de Pentesting

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.10+-green)
![License](https://img.shields.io/badge/license-MIT-orange)

**Framework de automatización profesional diseñado para bug bounty hunters y pentesters éticos.**

---

## 📋 Descripción

Scripting Pro es un framework modular de pentesting que automatiza las tareas repetitivas del reconocimiento y análisis de vulnerabilidades, permitiéndote enfocarte en el análisis profundo y la explotación creativa.

### Características Principales

✅ **Reconocimiento Automatizado**
- Enumeración masiva de subdominios (10+ fuentes)
- Escaneo inteligente de puertos con Nmap
- Detección de tecnologías y stack
- Análisis DNS completo
- Google dorking automatizado

✅ **Escaners de Vulnerabilidades**
- **XSS**: Reflected, DOM-based, Stored
- **SQLi**: Error-based, Blind, Time-based
- **IDOR**: Fuzzing de parámetros y autorización

✅ **Reportes Profesionales**
- Generación automática de PoC
- Múltiples formatos (Markdown, HTML, PDF)
- Plantillas listas para HackerOne
- Screenshots automáticos

✅ **Integración Completa**
- Nmap para port scanning
- Burp Suite para proxy
- Nuclei templates
- API keys para servicios externos

---

## 🚀 Instalación

### Requisitos Previos

```bash
# Python 3.10 o superior
python --version

# Herramientas necesarias
sudo apt install nmap
```

### Instalación del Framework

```bash
# Clonar o descargar el proyecto
cd ScriptingPro

# Instalar dependencias de Python
pip install -r requirements.txt

# Verificar instalación
python scriptingpro.py --version
```

### Configuración Inicial

1. **Configurar API Keys** (opcional pero recomendado):

```bash
# Editar archivo de configuración
nano configuracion/ajustes.yaml
```

Agregar tus API keys:
```yaml
api_keys:
  securitytrails: "TU_API_KEY"
  shodan: "TU_API_KEY"
  virustotal: "TU_API_KEY"
```

2. **Configurar Alcance del Programa**:

```bash
nano configuracion/alcance.yaml
```

---

## 💻 Uso

### Comandos Principales

#### 1. Reconocimiento

```bash
# Reconocimiento básico
python scriptingpro.py reconocer -d ejemplo.com

# Reconocimiento profundo (todas las fuentes)
python scriptingpro.py reconocer -d ejemplo.com --profundo

# Guardar resultados
python scriptingpro.py reconocer -d ejemplo.com -o salida/recon.json
```

#### 2. Escaneo de Vulnerabilidades

```bash
# Escanear XSS
python scriptingpro.py escanear xss -i urls.txt

# Escanear SQLi
python scriptingpro.py escanear sqli -i urls.txt

# Escanear IDOR
python scriptingpro.py escanear idor -i endpoints.txt

# Escanear todo
python scriptingpro.py escanear todos -i targets.txt
```

#### 3. Generación de Reportes

```bash
# Generar reporte en Markdown
python scriptingpro.py reportar -i hallazgos.json -f markdown

# Generar reporte en PDF
python scriptingpro.py reportar -i hallazgos.json -f pdf -o reporte_final.pdf

# Generar plantilla HackerOne
python scriptingpro.py reportar -i hallazgos.json --hackerone
```

#### 4. Pipeline Automatizado Completo

```bash
# Ejecutar todo el workflow automáticamente
python scriptingpro.py auto -d target.com --profundo
```

### Opciones Globales

```bash
-v, --verbose       # Modo verboso con logs detallados
-q, --quiet         # Modo silencioso
--proxy            # Usar proxy (Burp Suite: http://127.0.0.1:8080)
--config FILE      # Usar archivo de configuración personalizado
--threads N        # Número de threads (default: 10)
```

---

## 📚 Ejemplos de Uso

### Ejemplo 1: Reconocimiento Rápido

```bash
# Buscar subdominios y puertos abiertos
python scriptingpro.py reconocer -d hackerone.com --profundo

# Resultados en: salida/reconocimiento/hackerone.com/
```

### Ejemplo 2: Buscar XSS en Lista de URLs

```bash
# Crear archivo con URLs
cat > targets.txt << EOF
https://example.com/search?q=test
https://example.com/profile?id=123
EOF

# Escanear
python scriptingpro.py escanear xss -i targets.txt -o hallazgos_xss.json

# Ver resultados
cat hallazgos_xss.json
```

### Ejemplo 3: Workflow Completo de Bug Bounty

```bash
# 1. Configurar alcance
nano configuracion/alcance.yaml  # Agregar *.target.com

# 2. Reconocimiento
python scriptingpro.py reconocer -d target.com --profundo -o recon.json

# 3. Escanear vulnerabilidades
python scriptingpro.py escanear todos -i salida/reconocimiento/target.com/urls.txt -o scan.json

# 4. Generar reporte para HackerOne
python scriptingpro.py reportar -i scan.json --hackerone -o reporte_target.md
```

---

## 🏗️ Estructura del Proyecto

```
ScriptingPro/
├── scriptingpro.py              # CLI principal
├── README.md                     # Este archivo
├── requirements.txt              # Dependencias Python
│
├── configuracion/               # Configuración
│   ├── ajustes.yaml            # Config global
│   └── alcance.yaml            # Scope management
│
├── nucleo/                      # Módulos principales
│   ├── reconocimiento.py       # Motor de recon
│   ├── escaner.py              # Base scanner
│   ├── cliente_http.py         # HTTP client
│   └── utilidades.py           # Utilities
│
├── escaners/                    # Vulnerability scanners
│   ├── escaner_xss.py          # XSS scanner
│   ├── escaner_sqli.py         # SQLi scanner
│   └── escaner_idor.py         # IDOR scanner
│
├── reportes/                    # Report system
│   ├── generador.py            # Report generator
│   └── plantillas/             # Templates
│       ├── markdown.j2
│       └── html.j2
│
├── datos/                       # Payloads & wordlists
│   ├── payloads/
│   │   ├── payloads_xss.txt
│   │   ├── payloads_sqli.txt
│   │   └── patrones_idor.txt
│   └── diccionarios/
│       ├── subdominios.txt
│       └── directorios.txt
│
└── salida/                      # Output directory
    ├── reconocimiento/         # Recon results
    ├── escaneos/               # Scan results
    └── reportes/               # Generated reports
```

---

## ⚠️ Consideraciones Legales y Éticas

> [!CAUTION]
> **IMPORTANTE**: Este framework está diseñado EXCLUSIVAMENTE para:
> - Programas de bug bounty autorizados
> - Pruebas en tus propios sistemas
> - Ambientes de laboratorio (DVWA, WebGoat, HackTheBox, etc.)
>
> **NUNCA** uses estas herramientas en sistemas sin autorización explícita.
> El uso no autorizado es ILEGAL y puede resultar en consecuencias criminales.

### Mejores Prácticas

1. ✅ **Siempre configura el alcance** en `configuracion/alcance.yaml`
2. ✅ **Lee las reglas del programa** de bug bounty antes de empezar
3. ✅ **Respeta rate limits** para evitar DoS accidental
4. ✅ **Documenta todo** para reportes profesionales
5. ✅ **Reporta responsablemente** sin explotación maliciosa

---

## 🎓 Recursos de Aprendizaje

### Plataformas de Práctica (GRATIS)

- **HackTheBox**: https://hackthebox.com
- **TryHackMe**: https://tryhackme.com
- **PortSwigger Web Security Academy**: https://portswigger.net/web-security
- **PentesterLab**: https://pentesterlab.com

### Programas de Bug Bounty

- **HackerOne**: https://hackerone.com
- **Bugcrowd**: https://bugcrowd.com
- **Intigriti**: https://intigriti.com
- **YesWeHack**: https://yeswehack.com

### Documentación Útil

- **OWASP Top 10**: https://owasp.org/www-project-top-ten/
- **PortSwigger Cheat Sheets**: https://portswigger.net/web-security/cheat-sheet
- **HackerOne Disclosure Guidelines**: https://hackerone.com/disclosure-guidelines

---

## 🔧 Troubleshooting

### Problema: "ModuleNotFoundError"

```bash
# Reinstalar dependencias
pip install -r requirements.txt --force-reinstall
```

### Problema: Nmap no funciona

```bash
# Verificar instalación
which nmap

# Instalar si falta
sudo apt install nmap
```

### Problema: "Permission denied" en escaneo de puertos

```bash
# Algunos escaneos requieren privilegios de root
sudo python scriptingpro.py reconocer -d target.com
```

---

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork del proyecto
2. Crea una branch para tu feature
3. Commit tus cambios
4. Push a la branch
5. Abre un Pull Request

---

## 📝 License

Este proyecto está bajo la licencia MIT. Ver archivo LICENSE para más detalles.

---

## 👨‍💻 Autor

Creado por un bug bounty hunter apasionado. 

**Contacto para bug bounties:**
- HackerOne: [tu_usuario]
- Twitter: [tu_twitter]

---

## ⭐ Soporte

Si este framework te ayuda a encontrar bugs y ganar bounties, ¡considera darle una estrella! 

**Happy Hacking! 🎯**
