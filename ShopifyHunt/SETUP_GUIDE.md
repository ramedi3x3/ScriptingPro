# 🛍️ Guía: Crear Cuenta Shopify para Bug Bounty

## ⚠️ REQUISITO CRÍTICO

**DEBES usar un email:** `tunombre@wearehackerone.com`

> **¿Por qué?** HackerOne proporciona estos emails a los researchers para que Shopify sepa que es testing autorizado. **Si usas otro email, podrías ser baneado del programa.**

---

## Paso 1: Obtener tu Email @wearehackerone.com

### Opción A: Si ya tienes cuenta en HackerOne

1. Ve a https://hackerone.com
2. Inicia sesión
3. Ve a tu perfil → Settings
4. Busca "Hacker Email Aliases"
5. Verás tu email: `username@wearehackerone.com`

### Opción B: Si NO tienes cuenta en HackerOne

1. Crea cuenta en HackerOne: https://hackerone.com/users/sign_up
2. Verifica tu email principal
3. Una vez verificado, ve a Settings
4. HackerOne te asignará automáticamente: `username@wearehackerone.com`

---

## Paso 2: Crear la Tienda de Shopify

### URL de Registro

**Ir a:** https://www.shopify.com/free-trial

### Datos a Ingresar

```
Email: TU_USERNAME@wearehackerone.com
       ⬆️ CRÍTICO - Debe ser este dominio

Nombre de tienda: bugbounty-test-[tu-nombre]
Ejemplo: bugbounty-test-ramed

URL resultante: bugbounty-test-ramed.myshopify.com
```

### Información del Negocio

```
¿Qué vendes?: "Testing products" (no importa)
¿Ya vendes?: "No estoy configurado aún"
País: Colombia (o tu país real)
```

### Trial Period

✅ Shopify ofrece **14 días de prueba GRATIS**  
✅ No necesitas tarjeta de crédito inmediatamente  
✅ Suficiente tiempo para bug hunting

---

## Paso 3: Configurar la Tienda

Una vez creada:

1. **Agregar productos de prueba** (mínimo 2-3)
   - Producto 1: $10.00
   - Producto 2: $99.99
   - Producto 3: $0.01 (para testing)

2. **Habilitar métodos de pago de prueba**
   - Settings → Payments
   - Activar "Shopify Payments (test mode)"
   - O usar "Bogus Gateway" para testing

3. **Crear cuenta de cliente (segunda cuenta)**
   - Abrir tu tienda: `tu-tienda.myshopify.com`
   - Crear cuenta como "customer"
   - Hacer una compra de prueba
   - **Objetivo:** Tener datos para testear IDOR

---

## Paso 4: Obtener API Credentials

Para testing automatizado:

1. Admin Panel: `admin.shopify.com/store/tu-tienda`
2. Settings → Apps and sales channels
3. Develop apps → "Create an app"
4. Nombre: "Bug Bounty Testing"
5. Configure Admin API scopes:
   - `read_orders` ✅
   - `read_customers` ✅
   - `read_products` ✅
   - `write_orders` ✅ (para testing)
6. Install app
7. Copiar: **Admin API access token**

Guardar en: `ShopifyHunt/credentials.txt`

---

## ✅ Checklist de Verificación

Antes de empezar testing:

- [ ] Email es `@wearehackerone.com`
- [ ] Tienda creada: `*.myshopify.com`
- [ ] Al menos 2-3 productos agregados
- [ ] Una orden de prueba completada
- [ ] API credentials obtenidos
- [ ] Test mode activado en payments

---

## 🚫 NO HACER

❌ **NUNCA testear en:**
- Tiendas de merchants reales (ej: `nike.myshopify.com`)
- Tu propia tienda personal/comercial
- Tiendas de amigos/conocidos

❌ **NUNCA hacer:**
- Compras reales con dinero real
- Ataques DoS/spam
- Modificar datos de otros merchants

---

## URLs Importantes

**Tu Admin:** `https://admin.shopify.com/store/TU-TIENDA`  
**Tu Tienda:** `https://TU-TIENDA.myshopify.com`  
**API Endpoint:** `https://TU-TIENDA.myshopify.com/admin/api/2024-01/`

---

## Próximo Paso

Una vez creada la cuenta:
1. Anótame el nombre de tu tienda: `????.myshopify.com`
2. Confirma que usaste `@wearehackerone.com`
3. ¡Empezamos el hunting! 🎯

---

## Tiempo Estimado

⏱️ **15-20 minutos** para completar todo el setup
