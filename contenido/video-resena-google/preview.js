// Uso: node preview.js <carpeta_salida> t1 t2 t3 ...  -> capturas PNG de cuadros sueltos
const { chromium } = require('playwright');
(async () => {
  const out = process.argv[2]; const times = process.argv.slice(3).map(Number);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const errs=[]; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type()==='error') errs.push(m.text()); });
  await p.goto(process.env.URL || 'http://127.0.0.1:8765/contenido/video-resena-google/index.html');
  await p.evaluate(() => window.ready);
  for (const t of times) { await p.evaluate(t => window.render(t), t); await p.screenshot({ path: `${out}/p_${t.toFixed(2)}.png` }); }
  if (errs.length) console.log('ERRORES:', errs.join('\n'));
  await b.close();
})();
