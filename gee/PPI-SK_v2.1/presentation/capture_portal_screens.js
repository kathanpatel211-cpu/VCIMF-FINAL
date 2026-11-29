// Screenshots of VanDrishti with the real RDF Khedbrahma 2027-28 works loaded (local copy; the live register is not touched).
const { chromium } = require('playwright');
const fs = require('fs');
const SP = '/tmp/claude-0/-home-user-VCIMF-FINAL/df0d37e5-92db-5064-abd2-1326e8535230/scratchpad/';
const DIR = '/home/user/VCIMF-FINAL/gee/PPI-SK_v2.1/portal/sd2/';
const OUT = SP + 'deck/shots/';
const LOCAL = {
  'leaflet@1.9.4': SP + 'npmlib/leaflet-1.9.4/package/dist/leaflet.js',
  '@turf/turf@6.5.0': SP + 'npmlib/turf-turf-6.5.0/package/turf.min.js',
  'jszip@3.10.1': SP + 'npmlib/jszip-3.10.1/package/dist/jszip.min.js',
  'three@0.160.0': SP + 'npmlib/three/package/build/three.min.js',
};
const FONTS = SP + 'fonts/';
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await b.newContext({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1.5 });
  const seed = fs.readFileSync(SP + 'deck/works_seed.json', 'utf8');
  await ctx.addInitScript((s) => { try { if (!localStorage.getItem('vd_sd2_works_v1')) localStorage.setItem('vd_sd2_works_v1', s); } catch (e) {} }, seed);
  const p = await ctx.newPage();
  const errs = [];
  p.on('pageerror', (e) => errs.push(e.message));
  await p.route('**/*', (r) => {
    const u = r.request().url();
    for (const k in LOCAL) if (u.includes(k)) return r.fulfill({ body: fs.readFileSync(LOCAL[k]), contentType: 'application/javascript' });
    if (u.includes('fonts.googleapis.com/css')) {
      const css = ['Sora:400:Sora_400Regular', 'Sora:500:Sora_500Medium', 'Sora:600:Sora_600SemiBold', 'Sora:700:Sora_700Bold', 'Sora:800:Sora_800ExtraBold', 'Inter:400:Inter_400Regular', 'Inter:500:Inter_500Medium', 'Inter:600:Inter_600SemiBold', 'Inter:700:Inter_700Bold']
        .map((x) => { const [f, w, file] = x.split(':'); return `@font-face{font-family:'${f}';font-weight:${w};src:url(http://fonts.local/${file}.ttf)}`; }).join('');
      return r.fulfill({ body: css, contentType: 'text/css' });
    }
    if (u.startsWith('http://fonts.local/')) return r.fulfill({ body: fs.readFileSync(FONTS + u.slice(19)), contentType: 'font/ttf' });
    if (u.startsWith('http://portal.test/')) { const f = u.slice('http://portal.test/'.length);
      return r.fulfill({ body: f.endsWith('.html') ? '<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">' + fs.readFileSync(DIR + f, 'utf8') : fs.readFileSync(DIR + f),
        contentType: f.endsWith('.html') ? 'text/html; charset=utf-8' : f.endsWith('.webp') ? 'image/webp' : f.endsWith('.jpg') ? 'image/jpeg' : 'application/json' }); }
    return r.abort();
  });
  const shot = (n, full) => p.screenshot({ path: OUT + n + '.jpg', type: 'jpeg', quality: 88, fullPage: !!full });
  const login = async (role, r) => {
    if (await p.$('.who .ghostbtn')) { await p.click('.who .ghostbtn'); await p.waitForTimeout(600); }
    await p.click('.rolebtn[data-role="' + role + '"]'); if (r != null) await p.click('.rangebtn[data-r="' + r + '"]');
    await p.waitForTimeout(500); await p.click('form.signin button[type=submit]'); await p.waitForTimeout(3500);
  };
  await p.goto('http://portal.test/vandrishti_sd2.html'); await p.waitForTimeout(4500);
  await p.click('.rolebtn[data-role="RFO"]'); await p.click('.rangebtn[data-r="2"]'); await p.waitForTimeout(3000);
  await shot('01_login');
  await p.click('form.signin button[type=submit]'); await p.waitForTimeout(4500);
  await shot('02_rfo_desk');
  await p.evaluate(() => window.scrollTo(0, 560)); await p.waitForTimeout(800); await shot('03_rfo_desk_beats');
  // register with real works
  await p.click('nav >> text=Register'); await p.waitForTimeout(1200); await shot('04_register');
  // new proposal: real KML upload, FRPIM check
  await p.click('nav >> text=New proposal'); await p.waitForTimeout(900);
  await p.setInputFiles('#p-file', SP + 'realkml2/k2.kml'); await p.waitForTimeout(3500);
  await shot('05_new_check');
  await p.evaluate(() => { const e = document.querySelector('.verdict'); e && e.scrollIntoView({ block: 'start' }); window.scrollBy(0, -90); }); await p.waitForTimeout(600); await shot('06_new_findings');
  // open the real draft RKB-2027-28-006 and its large map panel
  await p.click('nav >> text=Register'); await p.waitForTimeout(900);
  await p.click('table.t tbody tr:has-text("RKB/2027-28/006")'); await p.waitForTimeout(1800);
  await p.click('.maps3 figure.zoomable >> nth=2'); await p.waitForTimeout(3000); await shot('07_panel');
  await p.click('.mpanel .seg >> text=Need'); await p.waitForTimeout(1200); await shot('07b_panel_need');
  await p.keyboard.press('Escape'); await p.waitForTimeout(500);
  // RFO certifies and submits the real draft
  await p.click('text=Open and submit'); await p.waitForTimeout(1500);
  await p.selectOption('#p-scheme', 'CAMPA'); await p.fill('#p-cost', '11.5'); await p.fill('#p-seed', '22000'); await p.fill('#p-est', '24.59');
  for (let i = 0; i < 5; i++) await p.check('#rc' + i);
  await p.check('input[name=smcSuit][value="Suitable"]'); await p.check('input[name=smcWorks][value="Continuous contour trenches (CCT)"]'); await p.check('input[name=smcWorks][value="Pits with saucers"]'); await p.check('input[name=water][value="Tank / check dam within 1 km"]');
  await p.fill('#rc-note', 'Boundary walked with GPS. Gentle slopes, shallow gravelly soil, scattered khair rootstock.');
  await p.evaluate(() => { const e = document.querySelector('#rc0'); e.scrollIntoView({ block: 'center' }); }); await p.waitForTimeout(500); await shot('08_rfo_certify');
  await p.click('text=Certify and submit to ACF'); await p.waitForTimeout(2500); await shot('09_rfo_submitted');
  // ACF
  await login('ACF'); await shot('10_acf_command');
  await p.evaluate(() => window.scrollTo(0, 520)); await p.waitForTimeout(800); await shot('11_acf_ranges');
  await p.click('nav >> text=Inbox'); await p.waitForTimeout(900); await p.click('.item:has-text("RKB/2027-28/006")'); await p.waitForTimeout(1800);
  await p.check('#ac0'); await p.check('#ac1'); await p.check('#ac2'); await p.check('#ac-insp');
  await p.fill('#acf-rem', 'Site inspected with the RFO. 96 % Phase 1-2; SMC and khair-ber planting as proposed. Recommended.');
  await shot('12_acf_scrutiny');
  await p.click('.tile.go'); await p.waitForTimeout(2200);
  // DCF
  await login('DCF'); await shot('13_dcf_command');
  await p.click('nav >> text=Inbox'); await p.waitForTimeout(900); await p.click('.item:has-text("RKB/2027-28/006")'); await p.waitForTimeout(1800);
  await shot('14_dcf_decision');
  await p.fill('#dcf-rem', 'Approved. Take up CCT before the monsoon.'); await p.click('.tile.go'); await p.waitForTimeout(2500);
  await shot('15_dcf_approved');
  await p.evaluate(() => { const t = [...document.querySelectorAll('h2')].find((h) => h.textContent.includes('File movement')); t && t.scrollIntoView({ block: 'start' }); window.scrollBy(0, -100); }); await p.waitForTimeout(600); await shot('16_file_movement');
  await p.click('nav >> text=Maps'); await p.waitForTimeout(4500); await shot('17_map3d');
  await p.click('.seg >> text=Map'); await p.waitForTimeout(4000);
  await p.click('.rangechips >> text=RDF Khedbrahma'); await p.waitForTimeout(2500); await shot('18_map2d');
  console.log('errors', errs);
  await b.close();
})();
