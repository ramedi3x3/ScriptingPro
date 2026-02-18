# 🛍️ Shopify Bug Bounty Hunt

**New Target - Fresh Start!** 🚀

## Por qué Shopify > GitLab

**GitLab:**
- ❌ 14+ años, muy maduro
- ❌ 0 vulnerabilidades reportables
- ❌ Controles robustos (SSRF, authz todos bloqueados)

**Shopify:**
- ✅ E-commerce = más superficie de ataque
- ✅ Payment processing = high-value targets
- ✅ Apps/Themes = user-generated content (XSS)
- ✅ Multi-tenant = IDOR opportunities
- ✅ Active bounty program con buenos pagos

---

## Targets Iniciales

### Core Platform
- `shopify.com` - Main application
- `admin.shopify.com` - Merchant admin panel
- `*.myshopify.com` - Individual stores

### Ecosystem
- `apps.shopify.com` - App marketplace
- `themes.shopify.com` - Theme marketplace
- `partners.shopify.com` - Partner portal
- `shopify.dev` - Developer docs/API

---

## Vectores de Ataque Priorizados

### 🔴 CRITICAL (Test First)
1. **Payment Bypass** - Manipular checkout/pricing
2. **IDOR en Orders** - Acceso a orders de otros merchants
3. **Admin Auth Bypass** - Acceso no autorizado a admin panel

### 🟠 HIGH  
4. **GraphQL Authorization** - Similar a GitLab pero quizás más débil
5. **SSRF via Import** - Import products desde URLs maliciosas
6. **Liquid Template Injection** - RCE en themes

### 🟡 MEDIUM
7. **XSS en Apps** - Apps maliciosas en marketplace
8. **Race Conditions** - Inventory manipulation
9. **Price Manipulation** - API abuse para precios negativos

---

## Herramientas a Crear

1. `shopify_scope_reader.py` ✅ (running)
2. `shopify_subdomain_hunter.py`
3. `shopify_api_discovery.py`
4. `shopify_idor_tester.py`
5. `shopify_payment_bypass.py`
6. `shopify_graphql_hunter.py`

---

## Próximos Pasos

1. ✅ Extraer scope de HackerOne
2. Enumerar subdomains
3. Descubrir APIs
4. Testear IDOR en orders
5. Analizar checkout flow

Let's hunt! 🦊
