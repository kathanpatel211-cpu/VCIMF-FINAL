const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const S = '/path/to/work', W = S + '/film2', DIR = '/home/user/VCIMF-FINAL/gee/PPI-SK_v2.1/portal/VanDrishti_SD2_Server/public/';
const D2 = '/home/user/VCIMF-FINAL/gee/PPI-SK_v2.1/portal/sd2/';
const LIB = { 'leaflet.js': S + '/npm/leaflet-1.9.4/package/dist/leaflet.js', 'turf.min.js': S + '/npm/turf-turf-6.5.0/package/turf.min.js', 'jszip.min.js': S + '/npm/jszip-3.10.1/package/dist/jszip.min.js', 'three.min.js': S + '/npm/three-0.160.0/package/build/three.min.js' };
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await b.newContext({ viewport: { width: 1080, height: 734 }, deviceScaleFactor: 2, hasTouch: true });
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
  const seed = JSON.stringify((() => { const s = JSON.parse(fs.readFileSync(D2 + '../VanDrishti_SD2_Server/seed/works.json')); return Array.isArray(s) ? s : Object.values(s); })());
  await ctx.addInitScript((s) => { try { if (!localStorage.getItem('vd_sd2_works_v1')) localStorage.setItem('vd_sd2_works_v1', s); } catch (e) {} }, seed);
  const ff = { Sora: 'Sora', Inter: 'Inter', 'JetBrains Mono': 'JetBrainsMono', 'Noto Sans Gujarati': 'NotoSansGujarati' };
  await ctx.route('**/*', (r) => { const u = r.request().url();
    for (const k in LIB) if (u.endsWith(k)) return r.fulfill({ path: LIB[k], contentType: 'application/javascript' });
    if (u.includes('googleapis.com/css')) return r.fulfill({ contentType: 'text/css', body: Object.entries(ff).map(([n, f]) => `@font-face{font-family:'${n}';font-weight:100 900;src:url(http://local/fonts/${f}.ttf)}`).join('') });
    if (u.startsWith('http://local/fonts/')) return r.fulfill({ path: W + '/fonts/' + u.split('/').pop(), contentType: 'font/ttf' });
    if (u.startsWith('http://local/')) { const f = u.slice(13); if (f === '') return r.fulfill({ contentType: 'text/html; charset=utf-8', body: '<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">' + fs.readFileSync(D2 + 'vandrishti_sd2.html', 'utf8') }); return fs.existsSync(D2 + f) ? r.fulfill({ path: D2 + f }) : r.fulfill({ status: 404, body: '' }); }
    return r.abort(); });
  const O='/path/to/work/report/pad/';const REC={};
  const shot = async (n,q={}) => { if(process.argv[2]==='x'){ q={}; } const r={}; for(const k in q){ r[k]=await p.evaluate((sel)=>{const [css,txt]=sel.split('::');let e=[...document.querySelectorAll(css)].filter(x=>!txt||x.textContent.trim().includes(txt)).sort((a,b)=>a.textContent.length-b.textContent.length)[0];if(!e)return null;const b=e.getBoundingClientRect();return [b.x,b.y,b.width,b.height]},q[k]); } REC[n]=r; await p.screenshot({ path: O + n + '.png' }); fs.writeFileSync(O+'rec.json',JSON.stringify(REC,null,1)); console.log(n, JSON.stringify(r)); };
  const mid = async (css) => { await p.evaluate((sel)=>{const [c,t]=sel.split('::');const e=[...document.querySelectorAll(c)].filter(x=>!t||x.textContent.trim().includes(t)).sort((a,b)=>a.textContent.length-b.textContent.length)[0];e&&e.scrollIntoView({block:'center'})},css); await p.waitForTimeout(600); };
  const login = async (role, pick) => { if (await p.locator('text=Sign out').count()) { await p.click('text=Sign out'); await p.waitForSelector('.rolebtn'); }
    await p.click('.rolebtn[data-role="' + role + '"]'); if (pick) await p.click(pick); await p.click('button.go'); await p.waitForSelector('main'); await p.waitForTimeout(3500); };
  try {
    await p.goto('http://local/'); await p.waitForSelector('.rangebtn', { timeout: 60000 }); await p.waitForTimeout(3500); await p.click('.rolebtn[data-role="RFO"]'); await p.click('.rangebtn[data-r="2"]'); await p.waitForTimeout(500); await shot('s_sign');
    await p.click('button.go'); await p.waitForSelector('main'); await p.waitForTimeout(3500); await shot('r_desk'); await p.click('nav >> text=New proposal'); await p.waitForTimeout(900); await shot('a_new');
    await p.setInputFiles('#p-file', W + '/shots/Dharoi_restoration_site.kml'); await p.waitForTimeout(4000); await shot('b_check');
    await p.evaluate(() => { const e = document.querySelector('.verdict'); e && e.scrollIntoView({ block: 'center' }); }); await p.waitForTimeout(600); await shot('c_verdict');
    await p.fill('#p-name', 'Dharoi restoration site'); await p.selectOption('#p-treat', 'SMC').catch(() => {}); await p.selectOption('#p-treat', 'PLANT_SMC');
    await p.evaluate(() => { const m = document.querySelector('#p-model'); const o = [...m.querySelectorAll('option')].filter((o) => o.value); m.value = o[0].value; m.dispatchEvent(new Event('change', { bubbles: true })); });
    await p.fill('#p-est', '9.7'); await p.fill('#p-cost', '4.8'); await p.fill('#p-seed', '873');
    for (let i = 0; i < 6; i++) if (await p.locator('#rc' + i).count()) await p.check('#rc' + i);
    await p.check('input[name=smcSuit][value="Suitable"]'); await p.locator('input[name=smcWorks]').first().check(); await p.locator('input[name=water]').first().check();
    await p.evaluate(() => document.querySelector('#rc0').scrollIntoView({ block: 'center' })); await p.waitForTimeout(500); await shot('d_certify');
    await mid('button::Certify and submit'); await shot('d2_submit'); await p.click('text=Certify and submit'); await p.waitForTimeout(2500); await shot('e_submitted');
    await p.click('nav >> text=Drafts'); await p.waitForTimeout(900); await shot('e2_drafts'); await login('ACF', '.sdbtn[data-sd="2"]'); await shot('f_acf'); await p.click('nav >> text=Inbox'); await p.waitForTimeout(900); await shot('f2_inbox'); await p.click('.item:has-text("Dharoi restoration site")'); await p.waitForTimeout(2500);
    for (let i = 0; i < 6; i++) if (await p.locator('#ac' + i).count()) await p.check('#ac' + i); if (await p.locator('#ac-insp').count()) await p.check('#ac-insp');
    await p.evaluate(() => window.scrollTo(0, 0)); await p.waitForTimeout(400); await shot('g_acf_file'); await mid('.tile.go'); await shot('g2_send'); await p.click('.tile.go'); await p.waitForTimeout(2200); await shot('g3_sent');
    await login('DCF'); await shot('h_dcf'); await p.click('nav >> text=Inbox'); await p.waitForTimeout(900); await p.click('.item:has-text("Dharoi restoration site")'); await p.waitForTimeout(2500); await shot('i_dcf_file'); await mid('.tile.go'); await shot('i2_decide');
    await p.click('.tile.go'); await p.waitForTimeout(2500); await shot('j_approved');
    await p.evaluate(() => { const t = [...document.querySelectorAll('h2,h3')].find((h) => /movement/i.test(h.textContent)); t && t.scrollIntoView({ block: 'center' }); }); await p.waitForTimeout(600); await shot('k_movement');
    await p.click('nav >> text=Command'); await p.waitForTimeout(4000); await shot('l_dcf_final');
    await p.click('nav >> text=Maps'); await p.waitForTimeout(5000); await shot('m_maps'); await p.click('nav >> text=Register'); await p.waitForTimeout(1500); await shot('n_register'); await login('RFO','.rangebtn[data-r="2"]'); await p.click('nav >> text=Maps'); await p.waitForTimeout(3000); await p.click('main >> text=/^Map$/'); await p.waitForTimeout(3000); await p.setViewportSize({width:820,height:1130}); await p.waitForTimeout(2500); await shot('q_map_portrait'); await p.evaluate(()=>{const m=document.querySelector('.leaflet-container');m&&m.scrollIntoView({block:'center'})}); await p.waitForTimeout(800); await shot('q2_map_portrait');
  } catch (e) { console.log('ERR', e.message.slice(0, 400)); await shot('err'); }
  console.log('errs', errs.slice(0, 4)); await b.close();
})();
