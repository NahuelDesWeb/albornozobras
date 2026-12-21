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

## 2026-12-21 ART — Títulos y descripciones SEO de las 3 páginas (aprobado por Nahuel el 21/12 a las 08:12 ART)
**Qué cambió** (en cada página: `<title>`, meta description, og:title/og:description y twitter:title/twitter:description; nada más):

| Página | Campo | Antes | Después |
|---|---|---|---|
| Portada (`/`) | Título | Reformas de Baños y Cocinas en CABA \| AlbornozObras | AlbornozObras \| Reformas en CABA con Presupuesto Escrito |
| Portada (`/`) | Descripción | Remodelamos baños y cocinas en CABA. Instalaciones, revestimientos y muebles a medida. Presupuesto sin cargo y trato directo. Pedí tu visita. | Reformamos baños y cocinas en CABA con equipo propio y trato directo con quien hace la obra. Visita y presupuesto sin cargo. Escribinos. |
| Baños (`/reformas-de-banos/`) | Título | Reformas de Baños en CABA \| AlbornozObras | Reforma de Baño en CABA Sin Sorpresas \| AlbornozObras |
| Baños (`/reformas-de-banos/`) | Descripción | Reformas y remodelación de baños en CABA, de punta a punta. Visita a domicilio y presupuesto detallado sin cargo. Trato directo con quien hace la obra. | Presupuesto detallado por escrito, sin costos ocultos y el responsable siempre en obra. Renovamos tu baño de punta a punta en CABA. |
| Cocinas (`/remodelacion-de-cocinas/`) | Título | Remodelación de Cocinas en CABA \| AlbornozObras | Remodelación de Cocina en CABA Sin Sorpresas \| Albornoz |
| Cocinas (`/remodelacion-de-cocinas/`) | Descripción | Remodelación de cocinas y muebles a medida en melamina en CABA. Visita y presupuesto detallado sin cargo. Trato directo y equipo fijo. | Cocina nueva con muebles a medida y presupuesto detallado por escrito, sin costos ocultos. Equipo propio y visita sin cargo en CABA. |

**Por qué:** en Search Console, para las búsquedas de servicios (baños y cocinas) Google muestra la portada y no las páginas de servicio, y las apariciones tuvieron 0 clics. Los títulos nuevos de baños y cocinas apuntan al miedo a los sobrecostos ("Sin Sorpresas", presupuesto por escrito, sin costos ocultos). Se verificaron los largos para que no se corten en los resultados de Google.
**JSON-LD:** sin cambios, porque ningún campo name/description repetía exactamente el título o la descripción anterior.
**Aprobación:** Nahuel, 21/12/2026 08:12 ART (cambio y publicación en producción).
**Rama:** `seo-titulos-2026-12-21`, creada desde `sync-en-vivo-2026-12-21`. Se agrega también `README.md` con el flujo de trabajo (GitHub como fuente de verdad).

## 2026-12-21 ART — Baños: imagen para Google/redes · Baños y cocinas: bloque de reseñas de la portada — publicado en producción
**Aprobación:** Nahuel, 21/12/2026 08:22 ART, solo hasta vista previa (revisa antes de publicar). Ajuste de reseñas indicado a las 08:24 ART: copiar el bloque de reseñas que ya tiene la portada.
**Publicación:** Nahuel aprobó publicar exactamente lo que estaba en la vista previa, con nombres completos, el 21/12/2026 a las 11:09 ART. Se publicó en producción el deploy de Netlify `6b293368e64267313264a162` (21/12/2026 11:10 ART), con los mismos archivos que la vista previa `6b290cd6b2a3dc24c4d8c363`. Deploy anterior en producción: `6b290b86c6b51a574426e074`.
**Verificación en vivo:** bloque de reseñas justo después del hero en `/reformas-de-banos/` y `/remodelacion-de-cocinas/`, con las 3 tarjetas visibles en móvil (390) y escritorio (1366); og:image de baños apunta a `/og-reformas-de-banos-antes-despues-1200x630.jpg` (responde 200); la portada no cambió; sin errores de consola; los 183 archivos publicados coinciden byte a byte (SHA1) con el repo.
**Rama:** `banos-imagen-resenas-2026-12-21`, creada desde `main` (`ca5c6e6`). Después de publicar se unió a `main`.

**1. Imagen para Google y redes de `/reformas-de-banos/`**
- Nueva imagen `/og-reformas-de-banos-antes-despues-1200x630.jpg` (1200x630, ~164 KB): foto real "antes" (`bano-antiguo-antes-reforma-caba.webp`) a la izquierda con etiqueta "Antes", foto real "después" (`bano-moderno-despues-reforma-caba.webp`) a la derecha con etiqueta "Después", franja inferior azul marino (#0C2140, tomado de la imagen OG actual) con "Reformas de baños en CABA · Antes y después", línea naranja (#FF5E13) y logo AlbornozObras como marca de agua abajo a la derecha.

| Elemento | Antes | Después |
|---|---|---|
| og:image y og:image:secure_url | /og-albornozobras-1200x630.jpg | /og-reformas-de-banos-antes-despues-1200x630.jpg |
| twitter:image | /og-albornozobras-1200x630.jpg | /og-reformas-de-banos-antes-despues-1200x630.jpg |
| og:image:alt y twitter:image:alt | Reformas de baños en CABA | Antes y después de una reforma de baño en CABA |
| og:image:width / height | 1200 / 630 | 1200 / 630 (sin cambio) |
| JSON-LD (Service) | sin campo `image` | `image`: /og-reformas-de-banos-antes-despues-1200x630.jpg |

- No se agregó preload: la página precarga la imagen de fondo del hero (`/obras/bano-caba-fondo-v2-960.webp`), no las fotos de antes y después.
- La portada y la página de cocinas mantienen su og:image.

**2. Reseñas en `/reformas-de-banos/` y `/remodelacion-de-cocinas/`**
- Antes: ninguna de las dos páginas tenía reseñas.
- Después: se insertó, tal cual, el bloque "Lo que dicen nuestros clientes" de la portada (mismas 3 reseñas reales de Google: Pedro, Lucas y Julián, 5 estrellas, mismo carrusel y enlace "Ver todas las reseñas en Google"), justo después de la sección principal (hero) y antes de la primera sección de contenido.
- Para que el bloque funcione se copiaron también, tal cual, los 2 scripts de la portada que usa: el del carrusel y el de la animación de aparición. El CSS del carrusel ya estaba en las dos páginas, idéntico al de la portada. No se agregaron estilos nuevos.
- El id `testimonial-grid` no existía en estas páginas, así que no hay ids duplicados.
- Sin datos estructurados de reseñas (AggregateRating/Review).
- No cambió el orden de las secciones existentes, ni estilos, colores, fuentes o diseño.
