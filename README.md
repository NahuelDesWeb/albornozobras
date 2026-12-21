# AlbornozObras — sitio web

Este repositorio es la **fuente de verdad** del sitio https://albornozobras.com.ar.

El sitio está publicado en **Netlify**, en el sitio `lucent-squirrel-005605` (dominio albornozobras.com.ar). Netlify **no está conectado a GitHub**: hoy se publica subiendo la carpeta completa a mano (deploy manual). El repositorio contiene el sitio ya compilado (HTML, imágenes, `_astro/`, etc.), sin paso de build: la carpeta a publicar es la raíz.

## Flujo de trabajo obligatorio

1. **Todo cambio se hace primero en GitHub.** Nunca se sube un cambio directo al hosting sin antes haberlo commiteado.
2. **Cada cambio va en una rama propia** (por ejemplo `seo-titulos-2026-12-21`), con un **mensaje de commit claro** que diga qué se cambió y cuándo.
3. **Cada cambio se anota en `HISTORIAL_CAMBIOS.md`**: fecha y hora en ART, qué cambió, por qué, y el antes → después cuando se tocan títulos o descripciones. Quién lo aprobó, si corresponde.
4. **Se verifica en una URL de vista previa** (deploy preview de Netlify, que no afecta producción): títulos, descripciones, que todas las páginas y recursos respondan y que el diseño siga igual.
5. **Recién después se une a `main` y se publica.** `main` debe quedar igual a lo que está en vivo.
6. **Al publicar se sube la carpeta completa**, nunca solo los archivos cambiados: una subida parcial puede borrar páginas o recursos.
7. Después de publicar se verifica en vivo que el HTML publicado sea byte a byte igual al del repositorio (SHA1).

## Estado publicado (al 2026-12-21, antes del cambio de títulos aprobado ese día)

| Página | Título | Descripción |
|---|---|---|
| Portada (`/`) | Reformas de Baños y Cocinas en CABA \| AlbornozObras | Remodelamos baños y cocinas en CABA. Instalaciones, revestimientos y muebles a medida. Presupuesto sin cargo y trato directo. Pedí tu visita. |
| Baños (`/reformas-de-banos/`) | Reformas de Baños en CABA \| AlbornozObras | Reformas y remodelación de baños en CABA, de punta a punta. Visita a domicilio y presupuesto detallado sin cargo. Trato directo con quien hace la obra. |
| Cocinas (`/remodelacion-de-cocinas/`) | Remodelación de Cocinas en CABA \| AlbornozObras | Remodelación de cocinas y muebles a medida en melamina en CABA. Visita y presupuesto detallado sin cargo. Trato directo y equipo fijo. |

Otras páginas: `/privacidad/`, `/terminos/` y `404.html`.

## Archivos del repositorio que no se publican

`HISTORIAL_CAMBIOS.md`, `README.md`, `_astro/FAQ.BNvd3lvX.js`, `_astro/Navbar.CqpAPvcz.js` y `videos/readme.md` están en el repositorio pero no forman parte del sitio publicado. Al publicar, se excluyen para que el sitio quede igual a lo que había.

## Archivos de configuración de Netlify

- `_headers`: cabeceras de seguridad y caché.
- `_redirects`: redirecciones 301 de imágenes viejas de cocinas.
