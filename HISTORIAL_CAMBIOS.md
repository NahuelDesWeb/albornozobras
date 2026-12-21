# Historial de cambios y deploys — AlbornozObras (NRVERTEX)

## 2026-09-11 22:56 ART — Deploy `6aa4b1453de1606e2a416575` (producción)
**Qué cambió:**
- Tracking exacto de oportunidades en los 3 HTML (`index.html`, `privacidad/`, `terminos/`).
- GTM unificado al contenedor nuevo `GTM-NLJH9QCG` (antes: homepage sin GTM, solo `AW-880897335` suelto).
- GA4 `G-67BKKSQPRG` agregado al homepage (antes no medía nada ahí).
- Eliminado `AW-880897335` del homepage (ID de Ads distinto al resto del sitio).
- Cada click en WhatsApp (`generate_lead_whatsapp`) y llamada (`click_call`) envía la sección exacta: hero, nav_menu, float, servicios, nosotros, proyectos, contacto, cta_final, footer, legal, header, soluciones, faq.
- Número único en todo el sitio: `5491172383806`.
- Diseño y contenido intactos (solo se agregaron atributos y scripts de medición).

**Commits GitHub (rama `main`):** `f54cf91` (respaldo inicial) → `001df2f` (tracking) → `5a8f615` (GTM-NLJH9QCG) → `d3201d8` (merge).
**Deploy Netlify:** manual por API (solo se subieron los 3 HTML cambiados), título con fecha/hora, estado `ready` y publicado como deploy de producción.
**Pendiente del lado del cliente:** marcar los 2 eventos como clave en GA4 + crear dimensiones `cta_location` y `cta_text` + prueba en Tiempo real.

## 2026-09-11 23:11 ART — Deploy `6aa4b4f2fc4c3e63c01da86c` (producción, CARPETA COMPLETA)
**Qué cambió:**
- Re-subida de la carpeta entera (113 archivos, zip 13.99MB) con el mismo contenido de tracking, a pedido (método manual habitual).
- Verificado: el `index.html` en vivo es byte-idéntico al local (SHA1 coincidente) y el deploy quedó publicado como producción.
- Estructura validada: 9/9 secciones, divs y scripts balanceados, JS validado con `node --check` en las 3 páginas.

## 2026-09-11 23:20 ART — ROLLBACK a deploy `6aa34b8b` (producción)
**Qué pasó:** la landing se veía vacía/rota en el navegador después de los deploys con tracking.
**Qué se hizo:** restore al deploy anterior (11/09 00:30) vía API. Verificado en vivo: versión original servida (109755 bytes, sin tracking).
**Lección:** los cambios con scripts se prueban primero en URL preview, recién después van a producción.
**Estado:** tracking a salvo en GitHub (rama `feat/tracking-cta-exacto` + `main`). Producción intacta como antes.

## 2026-09-11 23:29 ART — Deploy `6aa4b921c2d4c668cb354b5b` (producción, CARPETA COMPLETA)
**Qué cambió:** solo snippet `GTM-NLJH9QCG` instalado en las 3 páginas (head + noscript). Nada más: sin eventos, sin cambios de tags viejos, sin diseño tocado.
**Verificación previa:** probado en staging `albornozobras.netlify.app` con OK visual del cliente.
**Verificación en vivo:** GTM nuevo presente, 9 secciones, sin restos de tracking.
**Pendiente del cliente en GTM:** apretar Enviar/Publicar el contenedor (aunque esté vacío) para activarlo.

## 2026-12-21 ART — Sincronización con el sitio publicado en vivo (sin cambios de contenido)
**Qué se hizo:**
- Se descargó el sitio en vivo https://albornozobras.com.ar (hosting Netlify, sitio `lucent-squirrel-005605`, deploy publicado `6b1ee695578c1ec2e0ae90bd` del 13/12/2026) y se guardó en esta rama `sync-en-vivo-2026-12-21`, creada desde `cloudflare-migration`.
- Motivo: GitHub estaba desactualizado. Ninguna rama tenía las páginas `/reformas-de-banos/` y `/remodelacion-de-cocinas/`, que sí están publicadas. Si alguien publicaba desde GitHub, esas páginas desaparecían.
- Páginas publicadas hoy: portada (`/`), `/reformas-de-banos/`, `/remodelacion-de-cocinas/`, `/privacidad/`, `/terminos/` y `404.html`.
- Se agregaron 73 archivos que estaban en vivo y faltaban en GitHub (las 2 páginas de servicio, fuentes, íconos, imágenes optimizadas, videos de `/obras/`, scripts de medición, `_redirects`, etc.) y se actualizaron 10 archivos al contenido publicado (`index.html`, `404.html`, `privacidad/`, `terminos/`, `llms.txt`, `robots.txt`, `sitemap.xml`, `sitemap-0.xml`, `_headers`, `pintor-profesional-edificios-buenos-aires.webp`).
- `_headers` y `_redirects` no se pueden descargar desde la web (dan 404). Se tomaron del respaldo de Drive `respaldo-v4-antes-texto-seo.zip` (13/12/2026), verificando que su SHA1 coincide con el del deploy publicado en Netlify.
- No se borró ningún archivo. Quedan en el repo 4 archivos que no están publicados: `HISTORIAL_CAMBIOS.md`, `_astro/FAQ.BNvd3lvX.js`, `_astro/Navbar.CqpAPvcz.js` y `videos/readme.md`.
- **Sin cambios de contenido:** los archivos quedan byte a byte iguales a lo publicado. Se verificó contra la lista de archivos del deploy de Netlify (184 archivos, mismo SHA1).
- `main` y `cloudflare-migration` no se tocaron. No se publicó nada.
