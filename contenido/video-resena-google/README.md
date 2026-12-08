# Video «Tu opinión ayuda a otros a decidir» · AlbornozObras

Video vertical de 41,5 s que guía al cliente, en 5 pasos, para dejar una reseña en Google. Se manda por WhatsApp al terminar cualquier tipo de trabajo: el texto es general y no nombra un servicio puntual.
Tiene la identidad de AlbornozObras: martillo naranja, azul marino `#0B213F`, naranja `#FF5E13`, títulos en Libre Baskerville y textos en Manrope.

## Archivos finales

| Archivo | Uso | Peso |
|---|---|---|
| `albornozobras-resena-google-whatsapp.mp4` | Para mandar a los clientes por WhatsApp (720×1280, liviano) | ~4 MB |
| `albornozobras-resena-google-1080x1920.mp4` | Reels, TikTok, Historias, YouTube Shorts (Full HD) | ~11 MB |
| `portada.jpg` | Portada del Reel | ~0,5 MB |
| `textos-para-publicar.md` | Mensajes de WhatsApp, recordatorio, respuestas en Google y caption para redes | — |

## Guion

1. **Inicio** (queda 5 s en pantalla, es lo que decide si el cliente sigue): martillo + «Gracias por elegirnos» + «Tu opinión ayuda a otros *a decidir*» + «Son 2 minutos y te mostramos cómo».
2. «Y a nosotros nos ayuda a seguir mejorando en *cada trabajo*», con tarjetas de reseñas.
3. **Paso 01 · Tocá el enlace**: mensaje de AlbornozObras con el link `g.page/r/…/review`.
4. **Paso 02 · Elegí las estrellas**: «Según cómo te fue» (no pide 5 estrellas: cumple las reglas de Google).
5. **Paso 03 · Contá tu experiencia con tus palabras**: tres ideas (Qué hicimos · Cómo te fue · En qué barrio) y una reseña de ejemplo general tipeada.
6. **Paso 04 · Si querés, sumá fotos**: «Una o dos del trabajo terminado».
7. **Paso 05 · Tocá «Publicar»**: «¡Y listo! Tu reseña ya quedó publicada», con confeti.
8. **Cierre**: logo, «Gracias por *tu tiempo*», «y por compartir tu opinión con nosotros», «Villa del Parque · CABA» y `albornozobras.com.ar`.

**Audio.** Los efectos son grabaciones reales con licencia CC0 (martillo, teclas, aire, papel, campanita de metal), en `assets/sfx/` con sus fuentes en `assets/sfx/FUENTES.md`. La música es una guitarra criolla punteada generada con un modelo físico de cuerda (`audio.py`). Nada tiene derechos de terceros.

## Cómo volver a generarlo

Necesitás Node con Playwright, Python con numpy y scipy, y ffmpeg.

```bash
# 1) servir la raíz del repo (el HTML usa rutas relativas)
python3 -m http.server 8765        # desde la raíz del repo

# 2) vista previa en el navegador
#    http://127.0.0.1:8765/contenido/video-resena-google/index.html?play
#    o un instante puntual:  ...index.html?t=12.5

# 3) render cuadro a cuadro (1245 PNG) + eventos para el audio
node render.js /tmp/video/frames 3

# 4) audio sincronizado
python3 audio.py /tmp/video/events.json /tmp/video/audio_raw.wav 41.5
ffmpeg -i /tmp/video/audio_raw.wav -af loudnorm=I=-14:TP=-1.0:LRA=9 -ar 48000 /tmp/video/audio.wav

# 5) armado final
ffmpeg -framerate 30 -i /tmp/video/frames/f_%05d.png -i /tmp/video/audio.wav \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k \
  -movflags +faststart -shortest albornozobras-resena-google-1080x1920.mp4
```

Para capturar instantes sueltos: `node preview.js /tmp/capturas 12.5 20 33.8`.

Los textos y los tiempos se editan en `index.html`: el objeto `T` tiene la línea de tiempo, `SEG` tiene la reseña que se tipea y `HOLD` es cuánto más se sostiene la escena de inicio.
