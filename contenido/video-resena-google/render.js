// Render cuadro a cuadro del video (1080x1920, 30 fps) con Playwright.
// Uso: node render.js <carpeta_frames> [workers]
const { chromium } = require('playwright');
const fs = require('fs');
const URL = process.env.URL || 'http://127.0.0.1:8765/contenido/video-resena-google/index.html';
const FPS = 30;
(async () => {
  const out = process.argv[2]; const W = parseInt(process.argv[3] || '4');
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const meta = await (async () => {
    const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
    await p.goto(URL); await p.evaluate(() => window.ready);
    const m = await p.evaluate(() => ({ dur: window.DUR || window.T.dur, events: window.EVENTS }));
    await p.close(); return m;
  })();
  fs.writeFileSync(out + '/../events.json', JSON.stringify(meta.events));
  const N = Math.round(meta.dur * FPS);
  let next = 0, done = 0; const t0 = Date.now();
  async function worker() {
    const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
    p.on('pageerror', e => console.log('ERR', e.message));
    await p.goto(URL); await p.evaluate(() => window.ready);
    while (true) {
      const f = next++; if (f >= N) break;
      await p.evaluate(t => window.render(t), f / FPS);
      await p.screenshot({ path: `${out}/f_${String(f).padStart(5, '0')}.png` });
      if (++done % 100 === 0) console.log(`${done}/${N}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    await p.close();
  }
  await Promise.all(Array.from({ length: W }, worker));
  console.log('listo', N, 'cuadros en', ((Date.now() - t0) / 1000).toFixed(0), 's');
  await b.close();
})();
