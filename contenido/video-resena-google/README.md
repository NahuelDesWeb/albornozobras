# Video «Contanos cómo te fue con tu obra» · AlbornozObras

Video vertical de 40 s que explica en 5 pasos cómo dejar una reseña en Google.
Tiene la identidad de AlbornozObras: martillo naranja, azul marino `#0B213F`, naranja `#FF5E13`, títulos en Libre Baskerville y textos en Manrope.

## Archivos finales

| Archivo | Uso |
|---|---|
| `albornozobras-resena-google-1080x1920.mp4` | Reels, TikTok, Historias y YouTube Shorts (Full HD) |
| `albornozobras-resena-google-whatsapp.mp4` | Versión más liviana (720×1280) para mandar por WhatsApp |
| `portada.jpg` | Imagen de portada |

## Guion

1. **Intro**: martillo + «Contanos cómo te fue con *tu obra*», «Te lleva un par de minutos».
2. «Tu experiencia le sirve a quien está por renovar *su baño o cocina*», con reseñas de Palermo, Belgrano y Villa Urquiza.
3. **Paso 01. Tocá el enlace**: mensaje de AlbornozObras con el link `g.page/r/…/review`.
4. **Paso 02. Elegí las estrellas**: se completan las 5 estrellas.
5. **Paso 03. Contá tu experiencia con tus palabras**: tres ideas para escribir (Qué hicimos · Cómo te fue · En qué barrio) y una reseña de ejemplo tipeada.
6. **Paso 04. Si querés, sumá fotos**: en la galería aparecen fotos reales de obras del sitio.
7. **Paso 05. Tocá «Publicar»**: confeti y «¡Reseña publicada!».
8. **Cierre**: logo, «Gracias por *tu tiempo*», «Reformas de baños y cocinas · CABA · +23 años» y `albornozobras.com.ar`.

El audio es original: la música y los efectos se sintetizan con `audio.py`, así que no usa pistas con derechos de autor.

## Cómo volver a generarlo

Necesitás Node con Playwright, Python con numpy y scipy, y ffmpeg.

```bash
# 1) servir la raíz del repo (el HTML usa rutas relativas)
python3 -m http.server 8765        # desde la raíz del repo

# 2) vista previa en el navegador
#    http://127.0.0.1:8765/contenido/video-resena-google/index.html?play
#    o un instante puntual:  ...index.html?t=12.5

# 3) render cuadro a cuadro (1200 PNG) + eventos para el audio
node render.js /tmp/video/frames 3

# 4) audio sincronizado
python3 audio.py /tmp/video/events.json /tmp/video/audio_raw.wav
ffmpeg -i /tmp/video/audio_raw.wav -af loudnorm=I=-14:TP=-1.0:LRA=9 -ar 48000 /tmp/video/audio.wav

# 5) armado final
ffmpeg -framerate 30 -i /tmp/video/frames/f_%05d.png -i /tmp/video/audio.wav \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k \
  -movflags +faststart -shortest albornozobras-resena-google-1080x1920.mp4
```

Para capturar instantes sueltos: `node preview.js /tmp/capturas 12.5 20 33.8`.

Los textos y los tiempos se editan en `index.html`: el objeto `T` tiene la línea de tiempo y `SEG` tiene la reseña que se tipea.
