# 🌐 GUÍA DE SETUP - Brave + DrissionPage

## 📋 Para tu compañero

### PASO 1: Instalar Python
- Python 3.8 o superior
- Descargar de: https://python.org

### PASO 2: Instalar Brave Browser
- Descargar de: https://brave.com
- Instalar en ubicación por defecto:
  ```
  C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe
  ```

### PASO 3: Instalar DrissionPage
```bash
pip install DrissionPage
```

### PASO 4: Verificar instalación
Ejecutar:
```bash
python BRAVE_CONNECTION_TEMPLATE.py
```

---

## 🔧 CONFIGURACIÓN

### Si Brave está en otra ubicación:

Editar la línea en el script:
```python
co.set_browser_path(r"RUTA_A_TU_BRAVE\brave.exe")
```

Ubicaciones comunes:
- **Windows (default):** `C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe`
- **Windows (user):** `C:\Users\USERNAME\AppData\Local\BraveSoftware\Brave-Browser\Application\brave.exe`

---

## 🎯 CÓMO USAR

### 1. Abrir Brave manualmente
- Importante: El script se conecta a Brave EXISTENTE
- NO abre un nuevo navegador

### 2. Ejecutar script Python:
```python
from BRAVE_CONNECTION_TEMPLATE import connect_brave

page = connect_brave()

if page:
    # Navegar
    page.get('https://ejemplo.com')
    
    # Ejecutar JavaScript
    title = page.run_js('document.title')
    print(title)
    
    # Interactuar con elementos
    page.ele('#search-box').input('búsqueda')
```

---

## 📚 FUNCIONES ÚTILES

### Navegación:
```python
page.get('https://url.com', timeout=15)  # Ir a URL
page.back()  # Atrás
page.forward()  # Adelante
page.refresh()  # Recargar
```

### JavaScript:
```python
result = page.run_js('document.title')  # Ejecutar JS
page.run_js('alert("Hola")')  # Alert
```

### Screenshots:
```python
page.get_screenshot(path='screenshot.png')
```

### Elementos:
```python
elem = page.ele('#id')  # Por ID
elem = page.ele('.class')  # Por clase
elem = page.ele('button')  # Por tag
elem.click()  # Click
elem.input('text')  # Escribir
```

---

## 🎯 USO PARA PENTESTING

### Ejemplo completo:
```python
from BRAVE_CONNECTION_TEMPLATE import connect_brave
import time

# Conectar
page = connect_brave()

# Ir a target
page.get('https://target.com')
time.sleep(2)

# Analizar
scripts = page.run_js('''
    Array.from(document.querySelectorAll('script[src]'))
        .map(s => s.src)
''')

print("Scripts encontrados:")
for script in scripts:
    print(f"  - {script}")

# Screenshot de evidencia
page.get_screenshot('evidencia.png')
```

---

## ⚠️ TROUBLESHOOTING

### Error: "brave.exe not found"
**Solución:** Abre Brave manualmente primero

### Error: "DrissionPage not installed"
**Solución:** 
```bash
pip install DrissionPage
```

### Error: "Can't connect"
**Solución:** Verifica que Brave esté corriendo:
```bash
tasklist | findstr brave
```

---

## 🔒 BUENAS PRÁCTICAS

1. **Siempre abre Brave primero** antes de ejecutar script
2. **Un solo Brave por vez** (cerrar otros ChromiumPages)
3. **Timeouts apropiados** para cargas lentas
4. **Screenshots de evidencia** para reportes
5. **Logging** para debugging

---

## 📁 ARCHIVOS PARA COMPARTIR

**Mínimo necesario:**
1. `BRAVE_CONNECTION_TEMPLATE.py` - Script base
2. Este `README.md` - Instrucciones

**Opcional:**
- Scripts de ejemplo adicionales
- Playbooks de pentesting

---

## 💡 SCRIPTS DE EJEMPLO

Todos los scripts en `ScriptingPro/` usan este mismo patrón:

```python
from DrissionPage import ChromiumPage, ChromiumOptions
import subprocess

def connect():
    if 'brave.exe' not in subprocess.run(['tasklist'], 
                                        capture_output=True, 
                                        text=True).stdout:
        return None
    
    co = ChromiumOptions()
    co.set_browser_path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")
    return ChromiumPage(addr_or_opts=co)

page = connect()
# ... tu código aquí
```

---

## 🎓 RECURSOS

**DrissionPage Docs:**
- GitHub: https://github.com/g1879/DrissionPage
- Documentación completa en el repo

**Pentesting con DrissionPage:**
- Ver playbooks en: `brain/` carpeta
- Ejemplos: todos los `anduril_*.py` scripts

---

**¿Dudas?** Revisa los scripts existentes como ejemplos.
