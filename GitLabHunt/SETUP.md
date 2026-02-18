# 🎯 SETUP RÁPIDO - GitLab SSRF & Upload Testing

## 🚨 ESTADO ACTUAL

Hemos creado 2 herramientas de testing avanzadas:
- ✅ **SSRF Tester** - Tests de Server-Side Request Forgery
- ✅ **Upload Tester** - Tests de File Upload vulnerabilities

**PROBLEMA**: Ambas requieren autenticación para testear.

---

## 📋 SETUP EN 5 MINUTOS

### Paso 1: Crear Cuenta GitLab (1 min)
```
https://gitlab.com/users/sign_up
```
- Email
- Username
- Password
- ✅ Gratis

### Paso 2: Crear Proyecto de Testing (30 seg)
```
https://gitlab.com/projects/new
```
- Nombre: `SSRF-Test-Project` 
- Visibility: Private
- Initialize with README: ✅
- **COPIAR EL PROJECT ID** (Settings → General)

### Paso 3: Obtener API Token (1 min)
```
https://gitlab.com/-/profile/personal_access_tokens
```
- Token name: `bug-bounty-testing`
- Expiration: Tomorrow (1 día es suficiente)
- Scopes: 
  - ✅ `api` (full access)
- **COPIAR EL TOKEN** (solo se muestra una vez)

### Paso 4: Configurar Scripts (30 seg)

Editar ambos archivos:
- `GitLabHunt/gitlab_ssrf_tester.py`
- `GitLabHunt/gitlab_upload_tester.py`

Buscar las líneas:
```python
token = None  # "glpat-tu-token-aqui"
project_id = None  # "12345678"
```

Reemplazar con:
```python
token = "glpat-TU-TOKEN-REAL"
project_id = "TU-PROJECT-ID-REAL"
```

### Paso 5: Ejecutar Tests (2 min)

```bash
# Test SSRF
python GitLabHunt\gitlab_ssrf_tester.py

# Test File Upload
python GitLabHunt\gitlab_upload_tester.py
```

---

## 🔥 ¿QUÉ TESTEARÁN?

### SSRF Tester:
- ☁️ AWS Metadata (169.254.169.254)
- 🔴 Redis interno (127.0.0.1:6379)
- 🐘 PostgreSQL interno (127.0.0.1:5432)
- 🌐 Network scanning

**Bounty potencial**: $3,000 - $12,000

### Upload Tester:
- 📄 SVG con XSS (`<script>alert(1)</script>`)
- 🗂️ Path traversal (`../../../evil.txt`)
- 🐚 Polyglot files (`shell.php.png`)
- 🖼️ Avatar XSS
- 📎 Issue attachment bypass

**Bounty potencial**: $1,000 - $5,000

---

## ⚡ TESTING SIN CUENTA (Limitado)

### Opción A: Usar proyecto público existente
Algunos usuarios tienen proyectos públicos donde PODRÍAS testear uploads sin auth, pero es ARRIESGADO legalmente.

### Opción B: Self-Hosted GitLab
Instalar GitLab localmente:
```bash
docker run --detach \
  --hostname gitlab.example.com \
  --publish 443:443 --publish 80:80 --publish 22:22 \
  --name gitlab \
  gitlab/gitlab-ce:latest
```

Esto te da un ambiente 100% seguro para testear TODO.

---

## 💡 RECOMENDACIÓN

**OPCIÓN 1: Crear cuenta ahora** (5 minutos)
- Testing inmediato
- Scope autorizado
- Reportable a HackerOne

**OPCIÓN 2: Self-hosted GitLab** (30 minutos)
- Testing ilimitado
- Ambiente seguro
- Descubrir vulnerabilidades sin límites

**OPCIÓN 3: Pivotar a otro target**
- Shopify, Slack, Coinbase
- Algunos tienen testing sin requisitos de cuenta

---

## 🎯 ¿Cuál prefieres?

1. **Crear cuenta GitLab AHORA** → Te guío paso a paso
2. **Instalar Docker GitLab** → Setup completo local
3. **Pivotar a otro target** → Buscar targets más fáciles

**¿Qué hacemos?** 🦊
