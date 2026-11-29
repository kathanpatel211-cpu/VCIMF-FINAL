// Frame renderer. node render.js stills | node render.js full [fps] [start] [end]
const { chromium } = require('playwright');
const fs = require('fs');
const V = '/tmp/claude-0/-home-user-VCIMF-FINAL/df0d37e5-92db-5064-abd2-1326e8535230/scratchpad/video/';
const mode = process.argv[2] || 'stills';
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--allow-file-access-from-files'] });
  const p = await (await b.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 })).newPage();
  const errs = []; p.on('pageerror', (e) => errs.push(e.message)); p.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('file://' + V + 'film.html'); await p.waitForFunction(() => window.ready); await p.waitForTimeout(1500);
  await p.evaluate(() => document.fonts.ready);
  if (mode === 'stills') {
    const ts = [2.5, 8, 15, 19.5, 22, 25, 29, 36, 47, 50, 56, 59.5, 64, 69.5, 75, 79.5, 82, 86, 89, 91.5, 93, 97, 100, 103, 105, 110, 112.5, 115, 119.5, 123, 126, 130];
    fs.mkdirSync(V + 'stills', { recursive: true });
    for (const t of ts) { await p.evaluate(([t, f]) => window.renderFrame(t, f), [t, Math.round(t * 24)]); await p.screenshot({ path: V + 'stills/' + String(t).padStart(5, '0') + '.jpg', type: 'jpeg', quality: 80 }); }
  } else {
    const fps = +(process.argv[3] || 24), s = +(process.argv[4] || 0), e = +(process.argv[5] || 133.8);
    fs.mkdirSync(V + 'frames', { recursive: true });
    const f0 = Math.round(s * fps), f1 = Math.round(e * fps);
    for (let f = f0; f < f1; f++) {
      await p.evaluate(([t, f]) => window.renderFrame(t, f), [f / fps, f]);
      await p.screenshot({ path: V + 'frames/' + String(f).padStart(5, '0') + '.jpg', type: 'jpeg', quality: 92 });
      if (f % 240 === 0) console.log('frame', f, '/', f1);
    }
  }
  console.log('errors', errs.slice(0, 5));
  await b.close();
})();
