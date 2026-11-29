// VanDrishti / FRPIM presentation deck, 16:9 (13.333 x 7.5 in), structured with theme, layouts and sections.
const pptxgen = require('pptxgenjs');
const React = require('react');
const ReactDOMServer = require('react-dom/server');
const sharp = require('sharp');
const fa = require('react-icons/fa');
const fs = require('fs');
const path = require('path');
const { applyTheme } = require(process.env.SKILL + '/scripts/apply_theme.js');

const S = '/tmp/claude-0/-home-user-VCIMF-FINAL/df0d37e5-92db-5064-abd2-1326e8535230/scratchpad/';
const D = S + 'deck/';
const IMG = S + 'report/img/';
const SH = D + 'shots/';
const DIMS = JSON.parse(fs.readFileSync(D + 'dims.json', 'utf8'));
const OUT = process.argv[2] || D + 'deck.pptx';

const THEME = {
  name: 'VanDrishti Forest', headFontFace: 'Arial', bodyFontFace: 'Calibri',
  colors: { dk1: '16211A', lt1: 'FFFFFF', dk2: '0F3D2A', lt2: 'EEF3EE', accent1: '1D6B47', accent2: 'C8860A', accent3: 'D7263D',
    accent4: 'F46036', accent5: '1F78C8', accent6: '2BB673', hlink: '1D6B47', folHlink: '5B6B60' }
};
const HEX = { forest: '0F3D2A', canopy: '1D6B47', gold: 'C8860A', goldL: 'F6C46A', ink: '16211A', muted: '5B6B60', soft: 'EEF3EE', rule: 'D5DDD6',
  p1: 'D7263D', p2: 'F46036', p3: 'FBB13C', p4: 'FFE066', p5: 'FFF6C2', prot: '2BB673', excl: '8A978E', mint: '9BE3B6', light: 'CFE2D6', blue: '1F78C8', red: 'B4261C', amber: 'E0A21B' };

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE';
pres.author = 'Kathan H. Patel';
pres.title = 'Satellite-Guided Forest Restoration Planning: FRPIM, Van Punarjeevan Atlas and VanDrishti';
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
const W = 13.333, H = 7.5;

// ---------------------------------------------------------------- icons
async function icon(name, color, px = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(fa[name], { color: '#' + color, size: px }));
  const buf = await sharp(Buffer.from(svg)).resize(px, px).png().toBuffer();
  return 'image/png;base64,' + buf.toString('base64');
}

// ---------------------------------------------------------------- layouts
const FOOT = 'VanDrishti  ·  FRPIM v2.2  ·  Sub-division 2, Sabarkantha Forest Division';
pres.defineSlideMaster({
  title: 'CONTENT', background: { color: 'FFFFFF' }, margin: [0.4, 0.6, 0.6, 0.6],
  objects: [
    { text: { text: FOOT, options: { x: 0.6, y: 7.0, w: 9, h: 0.3, fontSize: 9, color: HEX.muted, fontFace: 'Calibri', margin: 0 } } },
    { image: { x: 12.33, y: 6.93, w: 0.42, h: 0.42, path: IMG + 'logo.png' } },
    { placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 0.38, w: 11.4, h: 0.8, fontSize: 28, bold: true, color: C.text2, fontFace: 'Arial', valign: 'top', align: 'left', margin: 0 }, text: '' } },
    { placeholder: { options: { name: 'kicker', type: 'body', x: 0.6, y: 0.12, w: 11, h: 0.28, fontSize: 11, bold: true, color: C.accent2, charSpacing: 2, margin: 0, align: 'left' }, text: '' } }
  ],
  slideNumber: { x: 11.75, y: 7.0, w: 0.45, h: 0.3, fontSize: 9, color: HEX.muted, align: 'right' }
});
pres.defineSlideMaster({
  title: 'CONTENT_DARK', background: { path: D + 'bg_dark.jpg' }, margin: [0.4, 0.6, 0.6, 0.6],
  objects: [
    { text: { text: FOOT, options: { x: 0.6, y: 7.0, w: 9, h: 0.3, fontSize: 9, color: '9FB8A8', fontFace: 'Calibri', margin: 0 } } },
    { placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 0.38, w: 11.4, h: 0.8, fontSize: 28, bold: true, color: C.background1, fontFace: 'Arial', valign: 'top', align: 'left', margin: 0 }, text: '' } },
    { placeholder: { options: { name: 'kicker', type: 'body', x: 0.6, y: 0.12, w: 11, h: 0.28, fontSize: 11, bold: true, color: 'F6C46A', charSpacing: 2, margin: 0, align: 'left' }, text: '' } }
  ],
  slideNumber: { x: 11.75, y: 7.0, w: 0.45, h: 0.3, fontSize: 9, color: '9FB8A8', align: 'right' }
});
pres.defineSlideMaster({
  title: 'DIVIDER', background: { path: D + 'bg_div.jpg' },
  objects: [
    { placeholder: { options: { name: 'num', type: 'body', x: 0.9, y: 1.6, w: 4, h: 1.6, fontSize: 96, bold: true, color: 'F6C46A', fontFace: 'Arial', margin: 0, align: 'left' }, text: '' } },
    { placeholder: { options: { name: 'title', type: 'title', x: 0.9, y: 3.3, w: 8.6, h: 1.1, fontSize: 40, bold: true, color: C.background1, fontFace: 'Arial', margin: 0, valign: 'top', align: 'left' }, text: '' } },
    { placeholder: { options: { name: 'body', type: 'body', x: 0.9, y: 4.5, w: 7.6, h: 1.3, fontSize: 18, color: 'CFE2D6', margin: 0, valign: 'top', align: 'left' }, text: '' } }
  ]
});
pres.defineSlideMaster({ title: 'DARK', background: { path: D + 'bg_dark.jpg' }, objects: [] });

// ---------------------------------------------------------------- helpers
function fit(file, x, y, w, h, align = 'center') {          // contain within box, keep aspect
  const [iw, ih] = DIMS[file];
  const s = Math.min(w / iw, h / ih), ww = iw * s, hh = ih * s;
  const xx = align === 'left' ? x : align === 'right' ? x + w - ww : x + (w - ww) / 2;
  return { path: file, x: xx, y: y + (h - hh) / 2, w: ww, h: hh };
}
const shadow = () => ({ type: 'outer', color: '000000', opacity: 0.22, blur: 8, offset: 3, angle: 90 });
function img(slide, file, x, y, w, h, opts = {}) {
  const f = fit(file, x, y, w, h, opts.align);
  slide.addImage(Object.assign(f, { shadow: opts.shadow ? shadow() : undefined, rounding: false, altText: opts.alt || path.basename(file), objectName: opts.name }));
  return f;
}
function card(slide, x, y, w, h, fill = HEX.soft, opts = {}) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill, transparency: opts.transparency || 0 },
    line: opts.line ? { color: opts.line, width: 1.25 } : { type: 'none' }, shadow: opts.shadow ? shadow() : undefined, objectName: opts.name });
}
function text(slide, t, x, y, w, h, o = {}) {
  slide.addText(t, Object.assign({ x, y, w, h, isTextBox: true, margin: 0, fontSize: 15, color: HEX.ink, valign: 'top', fontFace: 'Calibri' }, o));
}
function stat(slide, x, y, w, big, label, dark = false, bigSize = 34) {
  text(slide, big, x, y, w, 0.62, { fontSize: bigSize, bold: true, fontFace: 'Arial', color: dark ? HEX.goldL : HEX.forest, valign: 'bottom' });
  text(slide, label, x, y + 0.68, w, 0.6, { fontSize: 13, color: dark ? HEX.light : HEX.muted });
}
function pill(slide, x, y, w, label, fill, color = 'FFFFFF') {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.32, rectRadius: 0.16, fill: { color: fill }, line: { type: 'none' } });
  text(slide, label, x, y, w, 0.32, { fontSize: 12, bold: true, color, align: 'center', valign: 'middle' });
}
async function iconCircle(slide, x, y, d, name, bg, fg = 'FFFFFF') {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: bg }, line: { type: 'none' } });
  slide.addImage({ data: await icon(name, fg), x: x + d * 0.24, y: y + d * 0.24, w: d * 0.52, h: d * 0.52, altText: name });
}
let SEC = '';
function newSlide(master, title, kicker) {
  const s = pres.addSlide({ masterName: master, sectionTitle: SEC });
  if (title) s.addText(title, { placeholder: 'title' });
  if (kicker) s.addText(kicker.toUpperCase(), { placeholder: 'kicker' });
  return s;
}
function section(t) { SEC = t; pres.addSection({ title: t }); }
function divider(num, title, body, notes) {
  const s = pres.addSlide({ masterName: 'DIVIDER', sectionTitle: SEC });
  s.addText(num, { placeholder: 'num' }); s.addText(title, { placeholder: 'title' }); s.addText(body, { placeholder: 'body' });
  s.addImage(Object.assign(fit(IMG + 'hero.png', 7.2, 1.2, 6.2, 5.6), { transparency: 15, altText: '3D priority field' }));
  s.addNotes(notes);
  return s;
}

(async () => {
  // ============================================================ 1. TITLE
  section('Opening');
  {
    const s = pres.addSlide({ masterName: 'DARK', sectionTitle: SEC });
    s.addImage(Object.assign(fit(IMG + 'hero.png', 5.6, 1.4, 7.9, 5.9), { altText: '3D view of Sub-division 2, block height = priority' }));
    s.addShape(pres.shapes.OVAL, { x: 11.6, y: 0.45, w: 1.2, h: 1.2, fill: { color: 'FFFFFF' }, line: { color: HEX.goldL, width: 2.5 } });
    s.addImage({ path: IMG + 'logo.png', x: 11.72, y: 0.57, w: 0.96, h: 0.96, altText: 'VanDrishti logo' });
    text(s, 'GUJARAT FOREST DEPARTMENT  ·  SABARKANTHA FOREST DIVISION, HIMATNAGAR', 0.7, 0.6, 10, 0.3, { fontSize: 12, bold: true, color: HEX.goldL, charSpacing: 2 });
    text(s, 'Satellite-Guided Forest Restoration Planning', 0.7, 1.35, 7.4, 1.9, { fontSize: 44, bold: true, fontFace: 'Arial', color: 'FFFFFF' });
    text(s, 'FRPIM model  ·  Van Punarjeevan Restoration Atlas  ·  VanDrishti works portal', 0.7, 3.35, 6.6, 0.8, { fontSize: 18, color: HEX.mint });
    text(s, 'Sub-division 2: Poshina, RDF Poshina, RDF Khedbrahma and Vadali ranges', 0.7, 4.2, 6.4, 0.6, { fontSize: 15, color: HEX.light });
    text(s, 'Right land. Right treatment. Right order.', 0.7, 5.55, 6.5, 0.45, { fontSize: 20, bold: true, color: HEX.goldL, fontFace: 'Arial' });
    text(s, [{ text: 'Kathan H. Patel', options: { bold: true, color: 'FFFFFF', breakLine: true } }, { text: 'Assistant Conservator of Forests (Trainee), CASFOS Coimbatore', options: { color: HEX.light } }], 0.7, 6.15, 7, 0.75, { fontSize: 14 });
    s.addNotes('Opening. This presentation shows a complete decision-support system for forest restoration that we built for Sub-division 2 of Sabarkantha: a satellite model, a printed atlas of every map, and a portal that puts those maps into the approval of every work. The 3D picture on the right is the whole sub-division: each column is a 10-hectare block and its height shows how urgently it needs restoration.');
  }
  // ============================================================ 2. PROBLEM
  {
    const s = newSlide('CONTENT', 'Every year, every range faces three questions', 'The problem');
    const items = [['FaMapMarkedAlt', HEX.p1, 'Which land first?', 'Plantation targets compete for land. Without a common yardstick, money can go to land that would recover on its own, or that is not degraded at all.'],
      ['FaSeedling', HEX.canopy, 'What treatment?', 'Blank planting, SMC with hardy species, ANR or protection: the right treatment depends on soil, moisture and slope, which vary block by block.'],
      ['FaSortAmountDown', HEX.gold, 'In what order?', 'Five-year targets need a sequence. Today the choice rests on local knowledge alone and is hard to explain, compare or audit.']];
    for (let i = 0; i < 3; i++) {
      const x = 0.6 + i * 4.1;
      card(s, x, 1.55, 3.8, 3.9, HEX.soft);
      await iconCircle(s, x + 0.35, 1.85, 0.9, items[i][0], items[i][1]);
      text(s, items[i][2], x + 0.35, 2.95, 3.2, 0.5, { fontSize: 20, bold: true, fontFace: 'Arial', color: HEX.forest });
      text(s, items[i][3], x + 0.35, 3.5, 3.15, 1.8, { fontSize: 15, color: HEX.ink });
    }
    card(s, 0.6, 5.75, 12.1, 0.95, HEX.forest);
    text(s, [{ text: 'The aim: ', options: { bold: true, color: HEX.goldL } }, { text: 'one transparent, evidence-based yardstick that ranks every hectare by need and feasibility, recommends the treatment, and checks every proposed work before approval.', options: { color: 'FFFFFF' } }], 0.95, 5.88, 11.5, 0.7, { fontSize: 16, valign: 'middle' });
    s.addNotes('The problem we set out to solve. Restoration money under CAMPA, Green India Mission, Nagar Van and MGNREGA is spent site by site. Each year the RFO must decide which land, which treatment and in what order. These choices are usually made from field knowledge alone, which is valuable but cannot be compared across ranges or explained with evidence. Our aim was a common yardstick.');
  }
  // ============================================================ 3. ANSWER
  {
    const s = newSlide('CONTENT', 'Our answer: one yardstick, three connected products', 'The solution');
    const prods = [['01', 'FRPIM model', 'Forest Restoration Priority and Intervention Model: 22 satellite indicators scored for every 10 ha block, giving need, feasibility, priority and treatment.', IMG + 'hero.png'],
      ['02', 'Van Punarjeevan Atlas', '74 A3 pages: every decision map and every layer behind it, with hectares by class, range by range.', D + 'atlas1.png'],
      ['03', 'VanDrishti portal', 'The RFO uploads a work boundary from the phone; it is checked on the maps at once and moves RFO → ACF → DCF on record.', SH + '01_login.jpg']];
    for (let i = 0; i < 3; i++) {
      const x = 0.6 + i * 4.1;
      card(s, x, 1.5, 3.8, 5.2, 'FFFFFF', { line: HEX.rule, shadow: true });
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 0.2, y: 1.7, w: 3.4, h: 2.3, rectRadius: 0.1, fill: { color: i === 1 ? 'F4F6F2' : '07231A' }, line: { type: 'none' } });
      img(s, prods[i][3], x + 0.25, 1.75, 3.3, 2.2);
      text(s, prods[i][0], x + 0.25, 4.1, 0.8, 0.4, { fontSize: 18, bold: true, color: HEX.gold, fontFace: 'Arial' });
      text(s, prods[i][1], x + 0.25, 4.48, 3.4, 0.42, { fontSize: 19, bold: true, color: HEX.forest, fontFace: 'Arial' });
      text(s, prods[i][2], x + 0.25, 4.98, 3.35, 1.6, { fontSize: 14 });
    }
    s.addNotes('Our answer has three parts that work together. The model does the science. The atlas presents every map in print, so the reasoning can be read. VanDrishti puts the maps to work: every proposed work is checked against them and moves through the RFO, ACF and DCF with a full record.');
  }
  // ============================================================ 4. STUDY AREA
  {
    const s = newSlide('CONTENT', 'Study area: Sub-division 2, Sabarkantha', 'Where we worked');
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 1.45, w: 3.0, h: 5.35, rectRadius: 0.1, fill: { color: 'F4F6F2' }, line: { color: HEX.rule, width: 1 } });
    img(s, IMG + 'mo_M3.jpg', 0.68, 1.5, 2.84, 5.25, { alt: 'Priority map of Sub-division 2' });
    const st = [['38,689 ha', 'forest area mapped'], ['5,089', 'blocks of 10 ha'], ['4', 'ranges'], ['22', 'satellite indicators']];
    st.forEach((v, i) => stat(s, 4.0 + (i % 2) * 2.6, 1.5 + Math.floor(i / 2) * 1.45, 2.4, v[0], v[1]));
    const rows = [['Range', 'Blocks', 'Forest ha', 'Phase 1-2 ha'], ['Poshina', '1,682', '13,587', '4,406'], ['RDF Poshina', '1,126', '8,063', '2,421'], ['RDF Khedbrahma', '1,375', '10,488', '4,164'], ['Vadali', '906', '6,550', '926'], ['Sub-division 2', '5,089', '38,689', '11,917']];
    s.addTable(rows.map((r, i) => r.map((c, j) => ({ text: c, options: { bold: i === 0 || i === 5, color: i === 0 ? 'FFFFFF' : HEX.ink, fill: { color: i === 0 ? HEX.forest : i === 5 ? 'DFEBE2' : i % 2 ? 'FFFFFF' : 'F6F9F6' }, align: j ? 'right' : 'left' } }))),
      { x: 4.0, y: 4.55, w: 5.3, colW: [2.0, 1.0, 1.1, 1.2], fontSize: 13, fontFace: 'Calibri', rowH: 0.34, border: { type: 'none' }, margin: [0.03, 0.08, 0.03, 0.08] });
    card(s, 9.7, 1.5, 3.0, 5.3, HEX.forest);
    text(s, [{ text: 'The landscape', options: { bold: true, color: HEX.goldL, fontSize: 17, breakLine: true } },
      { text: 'Aravalli foothills of north-east Gujarat along the Rajasthan border.', options: { breakLine: true } },
      { text: ' ', options: { breakLine: true, fontSize: 6 } },
      { text: 'Dry deciduous forest (teak, khair, dhavdo, timru) on rocky hills with shallow, stony soils.', options: { breakLine: true } },
      { text: ' ', options: { breakLine: true, fontSize: 6 } },
      { text: 'Upper catchment of the Sabarmati; monsoon rain, about eight dry months.', options: {} }], 9.95, 1.75, 2.55, 4.9, { fontSize: 14, color: 'FFFFFF' });
    s.addNotes('The study covers all forest of Sub-division 2: four ranges, 38,689 hectares, cut into 5,089 blocks of 10 hectares. The map on the left is the final priority map, with the range boundaries dashed. RDF Khedbrahma and Poshina hold most of the first-priority land; Vadali has the least.');
  }
  // ============================================================ SECTION: HOW IT WORKS
  section('How the model works');
  divider('01', 'How the model works', 'From satellite archives to a priority for every 10-hectare block, in six transparent steps.', 'Section one explains the method in plain terms: the planning unit, the data, the indicators, the formulas and the decision matrix.');
  // ---- 6. block
  {
    const s = newSlide('CONTENT', 'Every 10 ha block is scored on its own', 'The planning unit');
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 1.45, w: 7.4, h: 5.3, rectRadius: 0.1, fill: { color: '061a10' }, line: { type: 'none' } });
    s.addImage({ path: SH + '07_panel.jpg', x: 0.6, y: 1.45, w: 7.4, h: 5.3, sizing: { type: 'crop', x: 2.9, y: 0.65, w: 7.3, h: 5.25 }, altText: 'Blocks around a real work' });
    const pts = [['FaThLarge', '316 m × 316 m squares', 'A regular grid in UTM 43N, clipped to the forest boundary; blocks under 2 ha are dropped.'],
      ['FaWalking', 'Walkable in an hour', 'Every statement on a map can be checked on the ground by the beat guard.'],
      ['FaDatabase', 'About 170 values per block', 'Indicators, indices, classes, phase, treatment, species, SMC and reliability.'],
      ['FaLayerGroup', 'Same block on every map', 'Need, feasibility, priority and all 47 atlas layers share one grid.']];
    for (let i = 0; i < 4; i++) {
      const y = 1.5 + i * 1.32;
      await iconCircle(s, 8.35, y, 0.62, pts[i][0], HEX.canopy);
      text(s, pts[i][1], 9.15, y - 0.02, 3.6, 0.38, { fontSize: 17, bold: true, color: HEX.forest, fontFace: 'Arial' });
      text(s, pts[i][2], 9.15, y + 0.38, 3.6, 0.8, { fontSize: 14 });
    }
    s.addNotes('The planning unit is a 10-hectare square block. That is about the size of a plantation coupe and can be walked in an hour, so every map statement can be verified. The picture shows real blocks around a 2027-28 site in Digthali beat, coloured by priority.');
  }
  // ---- 7. data
  {
    const s = newSlide('CONTENT', 'Free satellite data with 25 years of record', 'Data used');
    const data = [['FaSatellite', 'Sentinel-2', '10 m · 2021-25', 'Bare soil, cover, moisture, shrubs'], ['FaHistory', 'Landsat 5-9', '30 m · 2000-25', 'Greenness trend since 2000'],
      ['FaTree', 'Canopy height (Meta/WRI)', '1 m', 'Canopy cover, dense forest'], ['FaCut', 'Global Forest Change', '30 m · 2000-24', 'Tree loss and recovery'],
      ['FaMountain', 'FABDEM elevation', '30 m', 'Slope, aspect, curvature, rock'], ['FaWater', 'MERIT Hydro, Hydrography90m', '90 m', 'Wetness, drains, height above drainage'],
      ['FaCloudRain', 'CHIRPS rainfall', 'daily · 2000-25', 'Rain-corrected trend, erosion, water balance'], ['FaFire', 'MODIS and VIIRS fire', '375-500 m', 'Fire frequency 2015-25'],
      ['FaLayerGroup', 'SoilGrids 2.0', '250 m', 'Texture, stones, pH, water capacity'], ['FaUsers', 'GHSL, WorldCover, roads', '10-100 m', 'People, settlements, cropland'],
      ['FaShieldAlt', 'JRC water, WDPA', '30 m', 'Water bodies, protected areas'], ['FaServer', 'Google Earth Engine', 'cloud', 'All processing, at no cost']];
    for (let i = 0; i < 12; i++) {
      const x = 0.6 + (i % 4) * 3.05, y = 1.5 + Math.floor(i / 4) * 1.75;
      card(s, x, y, 2.85, 1.55, HEX.soft);
      await iconCircle(s, x + 0.2, y + 0.22, 0.55, data[i][0], i === 11 ? HEX.gold : HEX.canopy);
      text(s, data[i][1], x + 0.9, y + 0.17, 1.85, 0.5, { fontSize: 14, bold: true, color: HEX.forest });
      text(s, data[i][2], x + 0.9, y + 0.65, 1.85, 0.3, { fontSize: 11, color: HEX.gold, bold: true });
      text(s, data[i][3], x + 0.2, y + 0.98, 2.5, 0.5, { fontSize: 12, color: HEX.ink });
    }
    s.addNotes('All data are free and open. Sentinel-2 and Landsat give vegetation condition now and its trend over 25 years; very high resolution canopy height gives canopy cover; elevation and hydrology give terrain and moisture; rainfall and fire records, soil, people and roads complete the picture. Everything was processed in Google Earth Engine at no cost.');
  }
  // ---- 8. indicators
  {
    const s = newSlide('CONTENT', '22 indicators answer two questions', 'What we measure');
    card(s, 0.6, 1.45, 5.9, 5.3, 'FCEDEE');
    text(s, 'How degraded is it?', 0.9, 1.6, 5.3, 0.45, { fontSize: 20, bold: true, color: HEX.p1, fontFace: 'Arial' });
    text(s, 'Restoration Need Index (RNI) · 8 indicators · 100 points', 0.9, 2.05, 5.3, 0.3, { fontSize: 13, color: HEX.muted });
    const N = [['N1', 'Canopy deficit', 20.8], ['N2', 'Bare soil at peak greenness', 16.1], ['N3', 'NDVI decline after rain (RESTREND)', 16.1], ['N4', 'Erosion risk (RUSLE)', 16.1],
      ['N5', 'Biomass deficit', 10.7], ['N6', 'Unrecovered tree loss', 10.7], ['N7', 'Evergreen shrub invasion', 5.4], ['N8', 'Nearness to dense forest', 4.2]];
    N.forEach((n, i) => { const y = 2.5 + i * 0.5;
      text(s, n[0], 0.9, y, 0.55, 0.4, { fontSize: 13, bold: true, color: HEX.p1 }); text(s, n[1], 1.45, y, 3.4, 0.4, { fontSize: 14 });
      s.addShape(pres.shapes.RECTANGLE, { x: 4.85, y: y + 0.1, w: 1.2 * n[2] / 21, h: 0.2, fill: { color: HEX.p1 }, line: { type: 'none' } });
      text(s, n[2].toFixed(1), 6.1 - 0.05 + 0, y, 0.38, 0.4, { fontSize: 12, color: HEX.muted, align: 'right' }); });
    card(s, 6.8, 1.45, 5.9, 5.3, 'E8F1FA');
    text(s, 'Can restoration succeed here?', 7.1, 1.6, 5.4, 0.45, { fontSize: 20, bold: true, color: HEX.blue, fontFace: 'Arial' });
    text(s, 'Restoration Feasibility Index (RFI) · 14 indicators in 4 groups', 7.1, 2.05, 5.4, 0.3, { fontSize: 13, color: HEX.muted });
    const G = [['Moisture · 35', 'Wetness index, soil water capacity, water balance, nearness to seasonal water'], ['Soil · 35', 'Soil depth proxy, rockiness, texture, stones, pH'],
      ['Terrain · 18', 'Slope, cool aspect (heat load), concave curvature'], ['Risk · 12', 'Fire frequency, biotic pressure (people, roads)']];
    G.forEach((g, i) => { const y = 2.55 + i * 1.02;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.1, y, w: 1.65, h: 0.82, rectRadius: 0.08, fill: { color: HEX.blue }, line: { type: 'none' } });
      text(s, g[0], 7.1, y, 1.65, 0.82, { fontSize: 14, bold: true, color: 'FFFFFF', align: 'center', valign: 'middle' });
      text(s, g[1], 8.95, y, 3.55, 0.82, { fontSize: 14, valign: 'middle' }); });
    s.addNotes('Twenty-two indicators answer two separate questions. Need asks how degraded the block is: canopy deficit carries the most weight, followed by bare soil, the rainfall-corrected greenness trend and erosion. Feasibility asks whether planting can succeed: water and soil carry most weight, then terrain and risk. Weights shown are the final weights after the safeguards on the next slides.');
  }
  // ---- 9. process
  {
    const s = newSlide('CONTENT', 'Six steps from satellite value to priority', 'The method');
    const steps = [['Measure', 'Compute every layer for every block in Earth Engine'], ['Scale 0-1', 'Between 2nd and 98th percentile of local natural vegetation'],
      ['Safeguard', 'Drop flat indicators; merge correlated pairs'], ['Two indices', 'RNI (need) and RFI (feasibility) for each block'],
      ['Five classes', 'Quintiles of the 3,824 plantable blocks'], ['Phase 1-5', 'Need × feasibility matrix; ranked by RPS']];
    for (let i = 0; i < 6; i++) {
      const x = 0.6 + i * 2.05;
      s.addShape(pres.shapes.OVAL, { x: x + 0.55, y: 1.75, w: 0.85, h: 0.85, fill: { color: i === 5 ? HEX.gold : HEX.forest }, line: { type: 'none' } });
      text(s, String(i + 1), x + 0.55, 1.75, 0.85, 0.85, { fontSize: 24, bold: true, color: 'FFFFFF', align: 'center', valign: 'middle', fontFace: 'Arial' });
      if (i < 5) s.addShape(pres.shapes.LINE, { x: x + 1.5, y: 2.17, w: 1.0, h: 0, line: { color: HEX.rule, width: 2, endArrowType: 'triangle' } });
      text(s, steps[i][0], x, 2.85, 1.95, 0.45, { fontSize: 17, bold: true, color: HEX.forest, align: 'center', fontFace: 'Arial' });
      text(s, steps[i][1], x + 0.05, 3.35, 1.85, 1.3, { fontSize: 13, align: 'center', color: HEX.ink });
    }
    card(s, 0.6, 4.95, 5.9, 1.75, HEX.soft);
    text(s, [{ text: 'Safeguards applied in Sub-division 2', options: { bold: true, color: HEX.forest, breakLine: true } },
      { text: 'Texture, pH and fire frequency barely vary here (CV < 0.05): weight 0, points shared in their group.', options: { bullet: true, breakLine: true } },
      { text: 'Canopy deficit and nearness to dense forest are 77 % correlated: counted once.', options: { bullet: true } }], 0.85, 5.1, 5.5, 1.5, { fontSize: 13, paraSpaceAfter: 4 });
    card(s, 6.8, 4.95, 5.9, 1.75, HEX.forest);
    text(s, [{ text: 'Why it can be trusted', options: { bold: true, color: HEX.goldL, breakLine: true } },
      { text: 'Every step is a script with a fixed random seed: the same inputs always give the same map, and any block can be recalculated by hand (next slides).', options: { color: 'FFFFFF' } }], 7.05, 5.1, 5.5, 1.5, { fontSize: 14 });
    s.addNotes('The method runs in six steps. Values are scaled to 0-1 against the local landscape, so a block is judged against its neighbours, not against a distant region. Two safeguards remove indicators that do not vary and avoid counting one property twice. The two indices are then cut into five classes and combined in a decision matrix.');
  }
  // ---- 10. formulas
  {
    const s = newSlide('CONTENT', 'Two simple formulas', 'The calculation');
    card(s, 0.6, 1.5, 5.9, 5.2, 'FCEDEE');
    text(s, 'Restoration Need Index', 0.95, 1.75, 5.3, 0.45, { fontSize: 20, bold: true, color: HEX.p1, fontFace: 'Arial' });
    card(s, 0.95, 2.4, 5.2, 1.05, 'FFFFFF');
    text(s, 'RNI = Σ ( weight × indicator ) / 100', 0.95, 2.4, 5.2, 1.05, { fontSize: 22, bold: true, color: HEX.ink, align: 'center', valign: 'middle', fontFace: 'Cambria' });
    text(s, [{ text: 'A weighted average of the 8 need indicators.', options: { bullet: true, breakLine: true } }, { text: '0 = intact forest, 1 = most degraded in the sub-division.', options: { bullet: true, breakLine: true } },
      { text: 'Canopy deficit (21 points) matters most.', options: { bullet: true } }], 0.95, 3.75, 5.3, 2.5, { fontSize: 15, paraSpaceAfter: 6 });
    card(s, 6.8, 1.5, 5.9, 5.2, 'E8F1FA');
    text(s, 'Restoration Feasibility Index', 7.15, 1.75, 5.3, 0.45, { fontSize: 20, bold: true, color: HEX.blue, fontFace: 'Arial' });
    card(s, 7.15, 2.4, 5.2, 1.05, 'FFFFFF');
    text(s, 'RFI = M^0.325 × S^0.325 × (0.55 + 0.45 TR)', 7.15, 2.4, 5.2, 1.05, { fontSize: 19, bold: true, color: HEX.ink, align: 'center', valign: 'middle', fontFace: 'Cambria' });
    text(s, [{ text: 'M = moisture, S = soil, TR = terrain and risk.', options: { bullet: true, breakLine: true } }, { text: 'Moisture and soil are multiplied: a site with no water or no soil cannot be rescued by good terrain.', options: { bullet: true, breakLine: true } },
      { text: 'Terrain and risk adjust the result by up to ± 45 %.', options: { bullet: true } }], 7.15, 3.75, 5.3, 2.6, { fontSize: 15, paraSpaceAfter: 6 });
    s.addNotes('Need is a weighted average. Feasibility is a product, deliberately: in dry forests a seedling needs both water and soil, so a low value of either pulls feasibility down and cannot be compensated by the others. Terrain and risk then adjust the result.');
  }
  // ---- 11. worked example
  {
    const s = newSlide('CONTENT', 'Worked example: one real block in Digthali beat', 'The calculation, step by step');
    const rows = [['Need indicator', 'Score', 'Weight', 'Points'], ['N1 Canopy deficit', '0.997', '20.83', '20.78'], ['N2 Bare soil', '0.822', '16.07', '13.21'], ['N3 NDVI decline', '0.592', '16.07', '9.51'],
      ['N4 Erosion', '0.345', '16.07', '5.54'], ['N5 Biomass deficit', '0.972', '10.71', '10.41'], ['N6 Tree loss', '0.000', '10.71', '0.00'], ['N7 Shrub invasion', '0.000', '5.36', '0.00'],
      ['N8 Near dense forest', '0.410', '4.17', '1.71'], ['RNI = 61.17 / 100', '', '100', '0.612']];
    s.addTable(rows.map((r, i) => r.map((c, j) => ({ text: c, options: { bold: i === 0 || i === 9, color: i === 0 ? 'FFFFFF' : HEX.ink, fill: { color: i === 0 ? HEX.p1 : i === 9 ? 'FCE4E6' : i % 2 ? 'FFFFFF' : 'F9F4F4' }, align: j ? 'right' : 'left' } }))),
      { x: 0.6, y: 1.5, w: 5.6, colW: [2.6, 0.95, 1.0, 1.05], fontSize: 13, rowH: 0.43, border: { type: 'none' }, margin: [0.03, 0.08, 0.03, 0.08] });
    card(s, 6.5, 1.5, 6.2, 2.45, 'E8F1FA');
    text(s, [{ text: 'Feasibility', options: { bold: true, color: HEX.blue, fontSize: 17, breakLine: true } },
      { text: 'Moisture M 0.438 · Soil S 0.881 · Terrain T 0.681 · Risk R 0.433', options: { breakLine: true } },
      { text: 'TR = (18 × 0.681 + 12 × 0.433) / 30 = 0.582', options: { breakLine: true } },
      { text: 'RFI = 0.438^0.325 × 0.881^0.325 × (0.55 + 0.45 × 0.582) = 0.596', options: { bold: true } }], 6.8, 1.7, 5.7, 2.1, { fontSize: 14, paraSpaceAfter: 4 });
    card(s, 6.5, 4.15, 3.0, 2.6, HEX.forest);
    text(s, [{ text: 'Result', options: { bold: true, color: HEX.goldL, breakLine: true } }, { text: 'Need: Very high (≥ 0.597)', options: { breakLine: true } }, { text: 'Feasibility: Very high (≥ 0.592)', options: { breakLine: true } },
      { text: 'Phase 1', options: { bold: true, fontSize: 26, color: 'FFFFFF' } }], 6.75, 4.3, 2.6, 2.35, { fontSize: 14, color: HEX.light, paraSpaceAfter: 4 });
    card(s, 9.7, 4.15, 3.0, 2.6, HEX.soft);
    text(s, [{ text: 'Treatment', options: { bold: true, color: HEX.forest, breakLine: true } }, { text: 'Driest quartile of moisture → SMC + drought-hardy planting (khair, ber, desi babul).', options: { breakLine: true } },
      { text: 'Stable in 100 % of 500 test runs.', options: { bold: true, color: HEX.canopy } }], 9.95, 4.3, 2.6, 2.35, { fontSize: 13.5, paraSpaceAfter: 4 });
    s.addNotes('This is a real block, SBK_300258_2672915 in Digthali beat, RDF Khedbrahma. Canopy is almost nil and bare soil high, so need is 0.612, in the top class. Soil is good but moisture low, so feasibility is 0.596, also top class. Matrix cell five-five gives Phase 1. Because moisture is in the driest quarter, the rule engine recommends SMC with drought-hardy species. A third of this block lies inside the RFO\'s 2027-28 site Digthali Ha. 20.');
  }
  // ---- 12. matrix
  {
    const s = newSlide('CONTENT', 'Need × feasibility decides the order of work', 'The decision matrix');
    const M = [[5, 5, 5, 5, 4], [5, 4, 4, 4, 3], [4, 3, 3, 3, 2], [3, 2, 2, 2, 1], [2, 2, 1, 1, 1]];
    const PC = { 1: HEX.p1, 2: HEX.p2, 3: HEX.p3, 4: HEX.p4, 5: HEX.p5 };
    const names = ['Very low', 'Low', 'Moderate', 'High', 'Very high'];
    const rows = [[{ text: 'Need ↓  Feasibility →', options: { fontSize: 11, color: HEX.muted, bold: true } }].concat(names.map((n) => ({ text: n, options: { bold: true, color: HEX.muted, align: 'center' } })))];
    for (let i = 4; i >= 0; i--) rows.push([{ text: names[i], options: { bold: true, color: HEX.muted } }].concat(M[i].map((v) => ({ text: String(v), options: { bold: true, fontSize: 22, align: 'center', valign: 'middle', color: v <= 2 ? 'FFFFFF' : HEX.ink, fill: { color: PC[v] } } }))));
    s.addTable(rows, { x: 0.6, y: 1.55, w: 7.2, colW: [1.7, 1.1, 1.1, 1.1, 1.1, 1.1], rowH: [0.45, 0.82, 0.82, 0.82, 0.82, 0.82], fontSize: 13, border: { type: 'solid', color: 'FFFFFF', pt: 3 }, valign: 'middle' });
    const notes = [['Need dominates', 'A very degraded block stays high priority; feasibility moves it by one or two phases at most.'],
      ['Ranked within a phase', 'Restoration Priority Score RPS = 0.6 × RNI + 0.4 × RFI orders blocks inside each phase.'],
      ['Set aside first', 'Canopy ≥ 40 % → Protected. Water, drains, slope > 45 %, built-up, crop or rock > 30 % → Excluded.']];
    notes.forEach((n, i) => { const y = 1.55 + i * 1.75; card(s, 8.2, y, 4.5, 1.55, i === 2 ? HEX.soft : 'FFFFFF', { line: HEX.rule });
      text(s, n[0], 8.45, y + 0.15, 4.0, 0.4, { fontSize: 17, bold: true, color: HEX.forest, fontFace: 'Arial' }); text(s, n[1], 8.45, y + 0.6, 4.0, 0.9, { fontSize: 14 }); });
    s.addNotes('The two classes meet in this matrix. Read a row for need and a column for feasibility. Phase 1 is very high need with high feasibility. The matrix is deliberately need-dominated: degraded land is never pushed to the bottom just because it is difficult; feasibility shifts it by at most one or two phases.');
  }
  // ---- 13. constraints & treatments
  {
    const s = newSlide('CONTENT', 'Not every hectare is for planting', 'Constraints and treatments');
    stat(s, 0.6, 1.45, 2.8, '462', 'blocks Protected: dense forest, protection and ANR');
    stat(s, 0.6, 2.95, 2.8, '803', 'blocks Excluded: water, drains, steep, built-up, crop, rock');
    stat(s, 0.6, 4.45, 2.8, '3,824', 'blocks ranked in the matrix (27,931 ha net plantable)');
    s.addChart(pres.charts.BAR, [{ name: 'Net plantable ha', labels: ['Blank-area plantation', 'SMC + drought-hardy planting', 'ANR + gap planting', 'Soil stabilisation first', 'Hydro-compatible planting', 'Fire protection first', 'Clear invasives, then plant'], values: [11947, 10115, 4932, 899, 24, 10, 6] }],
      { x: 3.8, y: 1.45, w: 8.9, h: 5.3, barDir: 'bar', chartColors: [HEX.canopy], showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '#,##0', dataLabelFontSize: 12, dataLabelColor: HEX.ink,
        catAxisLabelFontSize: 13, catAxisLabelColor: HEX.ink, catAxisOrientation: 'maxMin', valAxisHidden: true, valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, showLegend: false,
        showTitle: true, title: 'Recommended treatment, net plantable ha', titleFontSize: 14, titleColor: HEX.forest, catAxisLabelFontFace: '+mn-lt', dataLabelFontFace: '+mn-lt', titleFontFace: '+mn-lt', barGapWidthPct: 45 });
    s.addNotes('Before ranking, dense forest is set aside for protection and land that cannot be planted is excluded. For every remaining block, an eleven-rule engine picks one treatment. Two treatments cover 79 % of the plantable land: blank-area plantation where canopy is below 10 %, and SMC with drought-hardy species where moisture limits survival.');
  }
  // ---- 14. reliability
  {
    const s = newSlide('CONTENT', 'Are the priorities robust? 500 test runs say yes', 'Reliability');
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 1.45, w: 2.9, h: 5.3, rectRadius: 0.1, fill: { color: 'F4F6F2' }, line: { color: HEX.rule, width: 1 } });
    img(s, IMG + 'L_G5.jpg', 0.68, 1.5, 2.74, 5.2, { alt: 'Reliability map' });
    text(s, 'Weights carry judgement, so we tested them. The model redrew all weights 500 times at random around their set values, re-ran the whole classification each time, and counted how often each block stayed in Phase 1-2.', 3.9, 1.5, 8.8, 1.3, { fontSize: 16 });
    stat(s, 3.9, 3.0, 2.8, '87 %', 'of Phase 1-2 blocks stay there in more than 80 % of runs', false, 44);
    stat(s, 6.9, 3.0, 2.8, '1,368', 'robust first-priority blocks out of 1,570', false, 44);
    stat(s, 9.9, 3.0, 2.8, '500', 'random weight draws (Dirichlet, seed 2026)', false, 44);
    card(s, 3.9, 4.9, 8.8, 1.85, HEX.forest);
    text(s, [{ text: 'What it means for the officer: ', options: { bold: true, color: HEX.goldL } }, { text: 'the order of work does not depend on one expert\'s choice of numbers. The few marginal blocks are shown in the portal so that the ACF can ask for a field check before they enter an estimate.', options: { color: 'FFFFFF' } }], 4.2, 5.1, 8.2, 1.5, { fontSize: 16, valign: 'middle' });
    s.addNotes('This answers the obvious question: what if the weights were different? We changed them at random 500 times. 87 % of the first-priority blocks kept their priority in more than 80 % of the runs. The map on the left shows dark green for robust blocks.');
  }
  // ============================================================ SECTION: RESULTS
  section('What we found');
  divider('02', 'What we found', 'Need, feasibility and priority for all 5,089 blocks, range by range, and a check against real sites.', 'Section two presents the results.');
  // ---- 16. three maps
  {
    const s = newSlide('CONTENT', 'Three maps for Sub-division 2', 'Results');
    const maps = [['mo_M1.jpg', 'Map 1 · Restoration need', 'How degraded each block is'], ['mo_M2.jpg', 'Map 2 · Feasibility', 'How likely restoration is to succeed'], ['mo_M3.jpg', 'Map 3 · Priority phase', 'The order of work: Phase 1 first']];
    maps.forEach((m, i) => { const x = 0.6 + i * 4.1;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.45, w: 3.8, h: 4.75, rectRadius: 0.1, fill: { color: 'F4F6F2' }, line: { color: HEX.rule, width: 1 } });
      img(s, IMG + m[0], x + 0.05, 1.5, 3.7, 4.65, { alt: m[1] });
      text(s, m[1], x, 6.28, 3.8, 0.32, { fontSize: 15, bold: true, color: HEX.forest, align: 'center' });
      text(s, m[2], x, 6.6, 3.8, 0.3, { fontSize: 12, color: HEX.muted, align: 'center' }); });
    s.addNotes('Here are the three decision maps. Need is highest where canopy is low and soil bare. Feasibility is highest where moisture and soil allow survival. Combining them gives Map 3, the priority map that orders the annual plan of operations. Every block on Map 3 can be traced back to the two maps on the left.');
  }
  // ---- 17. headline numbers
  {
    const s = newSlide('CONTENT', '11,917 ha is first-priority land', 'Results');
    s.addChart(pres.charts.DOUGHNUT, [{ name: 'Net plantable ha', labels: ['Phase 1', 'Phase 2', 'Phase 3', 'Phase 4', 'Phase 5'], values: [4024, 7894, 5574, 5306, 5135] }],
      { x: 0.5, y: 1.4, w: 5.6, h: 5.4, holeSize: 58, chartColors: [HEX.p1, HEX.p2, HEX.p3, HEX.p4, 'F2E6A0'], showPercent: true, showValue: false, dataLabelColor: HEX.ink, dataLabelFontSize: 12, dataLabelFontFace: '+mn-lt',
        showLegend: true, legendPos: 'b', legendFontSize: 12, legendFontFace: '+mn-lt', legendColor: HEX.ink, showTitle: false });
    text(s, [{ text: '27,931', options: { bold: true, fontSize: 30, color: HEX.forest, breakLine: true } }, { text: 'ha net plantable', options: { fontSize: 13, color: HEX.muted } }], 2.1, 3.25, 2.4, 1.0, { align: 'center', fontFace: 'Arial' });
    stat(s, 6.6, 1.5, 3.0, '11,917 ha', 'in Phase 1-2: 43 % of the plantable land', false, 40);
    stat(s, 9.8, 1.5, 3.0, '8-12 yrs', 'of work at 1,000-1,500 ha a year, on first-priority land alone', false, 40);
    stat(s, 6.6, 3.15, 3.0, '79 %', 'of plantable land needs blank planting or SMC + hardy species', false, 40);
    stat(s, 9.8, 3.15, 3.0, '63 %', 'of all blocks need soil-moisture conservation (3,207)', false, 40);
    card(s, 6.6, 4.95, 6.1, 1.8, HEX.forest);
    text(s, [{ text: 'Takeaway: ', options: { bold: true, color: HEX.goldL } }, { text: 'there is far more first-priority land than any annual target. The question is no longer whether land is available, but which of it to take first: the RPS ranking answers that block by block.', options: { color: 'FFFFFF' } }], 6.9, 5.1, 5.6, 1.5, { fontSize: 15, valign: 'middle' });
    s.addNotes('Of 27,931 hectares that can be planted, 11,917 are in Phase 1 or 2. At an illustrative target of 1,000 to 1,500 hectares a year, that is eight to twelve years of work on the best land alone. Most of it needs either blank planting or SMC with drought-hardy species.');
  }
  // ---- 18. by range chart
  {
    const s = newSlide('CONTENT', 'Where the priority land lies, range by range', 'Results by range');
    const R = ['Poshina', 'RDF Poshina', 'RDF Khedbrahma', 'Vadali'];
    const ser = [['Phase 1', [993, 682, 2101, 247]], ['Phase 2', [3413, 1739, 2063, 679]], ['Phase 3', [1812, 1766, 1546, 450]], ['Phase 4', [1685, 1758, 1172, 691]], ['Phase 5', [1536, 1029, 732, 1838]], ['Protected', [1305, 0, 1734, 937]], ['Excluded', [2097, 720, 859, 1415]]];
    s.addChart(pres.charts.BAR, ser.map((x) => ({ name: x[0], labels: R, values: x[1] })), { x: 0.5, y: 1.4, w: 8.2, h: 5.4, barDir: 'bar', barGrouping: 'stacked', chartColors: [HEX.p1, HEX.p2, HEX.p3, HEX.p4, 'F2E6A0', HEX.prot, HEX.excl],
      catAxisOrientation: 'maxMin', catAxisLabelFontSize: 14, catAxisLabelColor: HEX.ink, catAxisLabelFontFace: '+mn-lt', valAxisLabelFontSize: 11, valAxisLabelColor: HEX.muted, valAxisLabelFontFace: '+mn-lt', valAxisLabelFormatCode: '#,##0',
      valGridLine: { color: 'E3E8E4', size: 0.75 }, catGridLine: { style: 'none' }, showLegend: true, legendPos: 'b', legendFontSize: 12, legendFontFace: '+mn-lt', legendColor: HEX.ink, barGapWidthPct: 40,
      showTitle: true, title: 'Hectares by priority class (Phase 1-5 net; Protected and Excluded gross)', titleFontSize: 13, titleColor: HEX.forest, titleFontFace: '+mn-lt' });
    const tk = [['RDF Khedbrahma', '4,164 ha in Phase 1-2 (55 % of its plantable land) and the most robust priorities: 89 %. Digthali, Kheroj, Matoda and Dharoi beats lead.'],
      ['Poshina', '4,406 ha in Phase 1-2, mostly Phase 2. Poshina, Bedi and Padapat beats lead.'],
      ['Vadali', 'Mostly Phase 5 (47 %): forest in better condition; protection and ANR suit it better than planting.']];
    tk.forEach((t, i) => { const y = 1.45 + i * 1.8; card(s, 9.0, y, 3.7, 1.62, i === 0 ? HEX.forest : HEX.soft);
      text(s, t[0], 9.25, y + 0.13, 3.3, 0.38, { fontSize: 16, bold: true, color: i === 0 ? HEX.goldL : HEX.forest, fontFace: 'Arial' });
      text(s, t[1], 9.25, y + 0.52, 3.3, 1.05, { fontSize: 13, color: i === 0 ? 'FFFFFF' : HEX.ink }); });
    s.addNotes('Range by range: RDF Khedbrahma has the largest and most robust first-priority area; Poshina is close behind; RDF Poshina spreads over Phases 2 to 4; Vadali is mostly Phase 5, which tells us its forests need protection more than planting.');
  }
  // ---- 19. range maps
  {
    const s = newSlide('CONTENT', 'Each range gets its own priority map', 'Results by range');
    const rr = [['r_pos_p.jpg', 'Poshina', '4,406 ha'], ['r_rpo_p.jpg', 'RDF Poshina', '2,421 ha'], ['r_rkb_p.jpg', 'RDF Khedbrahma', '4,164 ha'], ['r_vad_p.jpg', 'Vadali', '926 ha']];
    rr.forEach((r, i) => { const x = 0.6 + i * 3.07;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.45, w: 2.87, h: 4.65, rectRadius: 0.1, fill: { color: 'F4F6F2' }, line: { color: HEX.rule, width: 1 } });
      img(s, IMG + r[0], x + 0.05, 1.5, 2.77, 4.55, { alt: r[1] + ' priority map' });
      text(s, r[1], x, 6.2, 2.87, 0.34, { fontSize: 16, bold: true, color: HEX.forest, align: 'center' });
      text(s, r[2] + ' in Phase 1-2', x, 6.55, 2.87, 0.3, { fontSize: 12, color: HEX.muted, align: 'center' }); });
    s.addNotes('Each RFO receives the priority map of his range, with neighbouring ranges dimmed. The atlas also gives need and feasibility for each range and lists the beats with the most first-priority land.');
  }
  // ---- 20. treatments maps
  {
    const s = newSlide('CONTENT', 'What each block needs, mapped', 'Treatment, species and SMC');
    const mm = [['L_G6.jpg', 'Recommended treatment'], ['L_G7.jpg', 'Species group'], ['L_G8.jpg', 'SMC required'], ['L_A1.jpg', 'Tree canopy cover today']];
    mm.forEach((m, i) => { const x = 0.6 + i * 3.07;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.45, w: 2.87, h: 4.85, rectRadius: 0.1, fill: { color: 'F4F6F2' }, line: { color: HEX.rule, width: 1 } });
      img(s, IMG + m[0], x + 0.05, 1.5, 2.77, 4.75, { alt: m[1] });
      text(s, m[1], x, 6.4, 2.87, 0.34, { fontSize: 15, bold: true, color: HEX.forest, align: 'center' }); });
    s.addNotes('Beyond priority, the model tells the RFO what to do on each block: the treatment, the species group from drought-hardy to moist-site species, and whether soil-moisture conservation is needed. The last map is today\'s canopy cover, the strongest single driver of need.');
  }
  // ---- 21. validation real sites
  {
    const s = newSlide('CONTENT', 'Checked against real 2027-28 sites: 81 % in Phase 1-2', 'Validation');
    const W8 = [['Bavalkathiya Ha. 20', 83.8], ['Bharmiya Ha. 25', 99.1], ['Bodiyan Talav Ha. 30', 57.2], ['Dharoi Ha. 15', 40.9], ['Dharoi Ha. 30', 97.7], ['Digthali Ha. 20', 96.0], ['Digthali Ha. 05', 98.8], ['Ambaigadha Ha. 8', 95.4]];
    s.addChart(pres.charts.BAR, [{ name: 'Share of site area in Phase 1-2 (%)', labels: W8.map((w) => w[0]), values: W8.map((w) => w[1]) }],
      { x: 0.5, y: 1.4, w: 7.6, h: 5.4, barDir: 'bar', chartColors: W8.map((w) => (w[1] >= 50 ? HEX.prot : HEX.amber)), invertedColors: W8.map((w) => (w[1] >= 50 ? HEX.prot : HEX.amber)), catAxisOrientation: 'maxMin', valAxisMinVal: 0, valAxisMaxVal: 100,
        showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0.0"%"', dataLabelFontSize: 12, dataLabelColor: HEX.ink, dataLabelFontFace: '+mn-lt', catAxisLabelFontSize: 13, catAxisLabelColor: HEX.ink, catAxisLabelFontFace: '+mn-lt',
        valAxisHidden: true, valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, showLegend: false, barGapWidthPct: 40,
        showTitle: true, title: 'RDF Khedbrahma 2027-28 advance-work sites: % of area in Phase 1-2', titleFontSize: 13, titleColor: HEX.forest, titleFontFace: '+mn-lt' });
    stat(s, 8.5, 1.5, 2.0, '81.4 %', 'of 187.8 ha in Phase 1-2', false, 36);
    stat(s, 10.7, 1.5, 2.0, '43 %', 'plantable land overall', false, 36);
    card(s, 8.5, 3.0, 4.2, 1.35, HEX.soft);
    text(s, [{ text: '7 Green  ·  1 Amber  ·  0 Red', options: { bold: true, color: HEX.forest, fontSize: 17, breakLine: true } }, { text: 'Five sites have 95-99 % of their area in Phase 1-2.', options: { fontSize: 13 } }], 8.75, 3.13, 3.8, 1.1, {});
    card(s, 8.5, 4.55, 4.2, 2.2, HEX.forest);
    text(s, [{ text: 'Meaning: ', options: { bold: true, color: HEX.goldL } }, { text: 'the land the range selected and the land the model ranks highest agree almost twice as often as a random choice would. All eight sites lie in the four beats the model ranks highest.', options: { color: 'FFFFFF' } }], 8.75, 4.7, 3.8, 1.95, { fontSize: 14, valign: 'middle' });
    s.addNotes('A practical test. RDF Khedbrahma range prepared eight sites for the 2027-28 season in the usual way. We checked their boundaries in VanDrishti. 81 % of their area is in Phase 1-2, against 43 % for plantable land overall. Seven are Green, one Amber, none Red. The one Amber site, Dharoi Ha. 15, has 46 % in Phase 4-5 and is a candidate for boundary revision. VanDrishti also showed that all eight KMLs are larger than the area in their file names, by 5 to 41 %.');
  }
  // ---- 22. field accuracy design
  {
    const s = newSlide('CONTENT', 'Field accuracy assessment: designed and under way', 'Validation');
    const rows = [['Stratum', 'Blocks', 'Plots'], ['Phase 1', '96', '6'], ['Phase 2', '185', '6'], ['Phase 3', '149', '6'], ['Phase 4', '131', '6'], ['Phase 5', '129', '6'], ['Protected', '54', '4'], ['Excluded', '85', '4'], ['Total', '829', '38']];
    s.addTable(rows.map((r, i) => r.map((c, j) => ({ text: c, options: { bold: i === 0 || i === 8, color: i === 0 ? 'FFFFFF' : HEX.ink, fill: { color: i === 0 ? HEX.forest : i === 8 ? 'DFEBE2' : i % 2 ? 'FFFFFF' : 'F6F9F6' }, align: j ? 'right' : 'left' } }))),
      { x: 0.6, y: 1.5, w: 4.2, colW: [2.0, 1.1, 1.1], fontSize: 13, rowH: 0.5, border: { type: 'none' }, margin: [0.03, 0.1, 0.03, 0.1] });
    const pts = [['FaRandom', 'Stratified random sample', '38 plots and 14 reserves drawn by a seeded script within each Map 3 class (Olofsson et al. 2014).'],
      ['FaBullseye', '30 m radius plot', 'Canopy by 20-point intercept, ground cover, erosion, fire, grazing, soil depth at 5 points, slope, constraints, photos.'],
      ['FaEyeSlash', 'Blind visits', 'Teams get only coordinates and plot numbers; the model classes stay in the office file.'],
      ['FaChartLine', 'Reported with confidence intervals', 'Overall and Phase 1-2 accuracy, rank correlation of indices with field indices. Results will be added when visits are complete.']];
    for (let i = 0; i < 4; i++) { const y = 1.5 + i * 1.3;
      await iconCircle(s, 5.3, y, 0.6, pts[i][0], HEX.canopy);
      text(s, pts[i][1], 6.1, y - 0.02, 6.6, 0.36, { fontSize: 16, bold: true, color: HEX.forest, fontFace: 'Arial' });
      text(s, pts[i][2], 6.1, y + 0.36, 6.6, 0.85, { fontSize: 13.5 }); }
    s.addNotes('Map accuracy needs an independent field check. We designed one to international good practice: a stratified random sample of 38 plots in Khedbrahma range, visited blind, with fixed field measurements. The field kit is ready; the accuracy figures will be reported with their confidence intervals once the visits are complete.');
  }
  // ============================================================ SECTION: OUTPUTS
  section('The outputs');
  divider('03', 'The outputs', 'A printed atlas of every map, a project report, and the VanDrishti portal: the launch set of this work.', 'Section three shows what has been produced.');
  // ---- 24. atlas covers
  {
    const s = newSlide('CONTENT', 'Van Punarjeevan Restoration Atlas: 74 A3 pages', 'Output 1');
    const parts = ['Results and range maps', 'Vegetation, degradation, moisture', 'Terrain, soil and pressure', 'Model outputs and methods'];
    for (let k = 1; k <= 4; k++) { const x = 0.6 + (k - 1) * 3.07;
      const f = fit(D + 'atlas' + k + '.png', x, 1.45, 2.87, 4.1);
      s.addImage(Object.assign(f, { shadow: shadow(), altText: 'Atlas part ' + k + ' cover' }));
      text(s, 'Part ' + k, x, 5.7, 2.87, 0.34, { fontSize: 16, bold: true, color: HEX.forest, align: 'center' });
      text(s, parts[k - 1], x, 6.05, 2.87, 0.6, { fontSize: 13, color: HEX.muted, align: 'center' }); }
    s.addNotes('The atlas is the first output: 74 A3 pages in four parts. Part 1 has the decision maps for the sub-division and each range; parts 2 to 4 show every layer behind them, with a legend, hectares by class and a range comparison on every page. The covers show the sub-division in 3D, coloured by the theme of each part.');
  }
  // ---- 25. atlas pages
  {
    const s = newSlide('CONTENT', 'Every layer behind every decision is mapped', 'Inside the atlas');
    const L = ['L_A1', 'L_B1', 'L_B3', 'L_C1', 'L_D1', 'L_F2', 'L_E1', 'L_B7'];
    const T = ['Canopy cover', 'Bare soil', 'NDVI trend', 'Wetness', 'Slope', 'Population', 'Soil clay', 'Fire 2015-25'];
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 1.45, w: 3.85, h: 5.3, rectRadius: 0.1, fill: { color: 'F4F6F2' }, line: { color: HEX.rule, width: 1 } });
    img(s, IMG + 'map3.jpg', 0.65, 1.5, 3.75, 5.2, { alt: 'Atlas page: Map 3' });
    L.forEach((l, i) => { const x = 4.75 + (i % 4) * 2.0, y = 1.45 + Math.floor(i / 4) * 2.7;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 1.85, h: 2.3, rectRadius: 0.08, fill: { color: 'F4F6F2' }, line: { color: HEX.rule, width: 0.75 } });
      img(s, IMG + l + '.jpg', x + 0.03, y + 0.03, 1.79, 2.24, { alt: T[i] });
      text(s, T[i], x, y + 2.32, 1.85, 0.3, { fontSize: 11.5, bold: true, color: HEX.forest, align: 'center' }); });
    s.addNotes('Inside the atlas: on the left a full page for Map 3, with legend, hectares, a chart by class and a range comparison. On the right, eight of the 47 layers: canopy, bare soil, NDVI trend, wetness, slope, population, soil clay and fire.');
  }
  // ---- 26. report
  {
    const s = newSlide('CONTENT', 'Project report: the full method and evidence', 'Output 2');
    const f = fit(D + 'report_cover.png', 0.6, 1.4, 3.9, 5.4);
    s.addImage(Object.assign(f, { shadow: shadow(), altText: 'Project report cover' }));
    const parts = [['Volume I · 40 A4 pages', 'Title, abstract, introduction, literature review, methodology, results, discussion, conclusion, references and appendices.'],
      ['A block calculation by hand', 'Every number of one real block, from indicator to phase, so the method can be audited.'],
      ['About 60 maps', 'Maps 1-3, range portfolios, 24 extra layers, treatment and reliability maps.'],
      ['Volume II · the atlas', 'Submitted with the report; each figure points to its full-size atlas page.']];
    for (let i = 0; i < 4; i++) { const y = 1.45 + i * 1.32;
      await iconCircle(s, 5.0, y, 0.6, ['FaBook', 'FaCalculator', 'FaMap', 'FaLayerGroup'][i], HEX.canopy);
      text(s, parts[i][0], 5.8, y - 0.02, 6.9, 0.38, { fontSize: 17, bold: true, color: HEX.forest, fontFace: 'Arial' });
      text(s, parts[i][1], 5.8, y + 0.38, 6.9, 0.85, { fontSize: 14 }); }
    s.addNotes('The second output is the project report, written in the prescribed format, with the full method and evidence. It includes a hand calculation of one real block so any reader can audit the method, and it is submitted together with the atlas as Volume II.');
  }
  // ---- 27. behind the work
  {
    const s = newSlide('CONTENT_DARK', 'Behind the work: fifteen days, end to end', 'The effort');
    const st = [['22', 'satellite indicators engineered'], ['47', 'layers mapped per block'], ['5,089', 'blocks scored, 4 ranges'], ['500', 'Monte Carlo runs per block'],
      ['74', 'atlas pages (A3)'], ['40', 'report pages (A4)'], ['8', 'real field KMLs checked'], ['6', 'portal roles: 4 RFOs, ACF, DCF']];
    st.forEach((v, i) => { const x = 0.6 + (i % 4) * 3.07, y = 1.55 + Math.floor(i / 4) * 2.05;
      card(s, x, y, 2.87, 1.8, '0B2E20', { line: '1F5A40' });
      text(s, v[0], x + 0.25, y + 0.2, 2.4, 0.8, { fontSize: 40, bold: true, color: HEX.goldL, fontFace: 'Arial' });
      text(s, v[1], x + 0.25, y + 1.05, 2.4, 0.6, { fontSize: 14, color: HEX.light }); });
    text(s, 'Scripts in Google Earth Engine and Python, a line-by-line Python port of the scoring verified against Earth Engine with zero differences on 829 blocks, and a browser portal. Open data, free cloud computing, no software licences.', 0.6, 5.85, 12.1, 0.9, { fontSize: 15, color: HEX.light });
    s.addNotes('A note on the effort. Over fifteen days the full chain was built and tested: the indicators, the scoring, the safeguards, the reliability test, every map, the atlas, the report and the portal. All of it runs on open data and free computing.');
  }
  // ============================================================ SECTION: VANDRISHTI
  section('VanDrishti portal');
  divider('04', 'VanDrishti: maps into decisions', 'A decision-support layer for every proposed work: the RFO proposes, the ACF scrutinises, the DCF decides.', 'Section four shows the portal, using a real 2027-28 KML of RDF Khedbrahma.');
  // ---- 29. what it is
  {
    const s = newSlide('CONTENT_DARK', 'VanDrishti puts the maps into every approval', 'The portal');
    s.addImage(Object.assign(fit(SH + '01_login.jpg', 0.6, 1.45, 7.9, 5.3), { shadow: shadow(), altText: 'VanDrishti sign-in with the 3D field' }));
    const pts = [['FaMobileAlt', 'Phone or computer', 'Any browser; KML or KMZ straight from Google Earth or GPS.'], ['FaCheckCircle', 'Instant FRPIM check', 'Green, Amber or Red on the three maps in seconds.'],
      ['FaRoute', 'RFO → ACF → DCF', 'One file moves through three offices with every action time-stamped.'], ['FaCubes', '3D and 2D maps', 'All 5,089 blocks; works float above their land, coloured by stage.']];
    for (let i = 0; i < 4; i++) { const y = 1.5 + i * 1.3;
      await iconCircle(s, 8.85, y, 0.6, pts[i][0], HEX.gold);
      text(s, pts[i][1], 9.6, y - 0.02, 3.1, 0.36, { fontSize: 16, bold: true, color: 'FFFFFF', fontFace: 'Arial' });
      text(s, pts[i][2], 9.6, y + 0.36, 3.1, 0.85, { fontSize: 13.5, color: HEX.light }); }
    s.addNotes('VanDrishti, meaning forest vision, is where the maps meet daily work. The sign-in page shows the sub-division in 3D. An RFO chooses his range; the camera flies to it.');
  }
  // ---- 30. workflow
  {
    const s = newSlide('CONTENT', 'Three officers, one file, every step on record', 'How the portal works');
    const roles = [['RFO', '2F9A66', 'Range Forest Officer', ['Uploads the treatment KML', 'Sees the FRPIM check', 'Certifies site and SMC', 'Justifies if not Green']],
      ['ACF', '3F7FD6', 'Assistant Conservator', ['Sees all four ranges', 'Reviews and may inspect', 'Justifies any deviation', 'Sends to DCF or returns']],
      ['DCF', 'D2861A', 'Deputy Conservator', ['Approve', 'Approve with deviation', 'Return to ACF', 'Not approve']]];
    roles.forEach((r, i) => { const x = 0.6 + i * 3.0;
      card(s, x, 1.5, 2.7, 3.55, 'FFFFFF', { line: r[1], shadow: true });
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.5, w: 2.7, h: 0.95, rectRadius: 0.12, fill: { color: r[1] }, line: { type: 'none' } });
      text(s, r[0], x, 1.55, 2.7, 0.5, { fontSize: 22, bold: true, color: 'FFFFFF', align: 'center', fontFace: 'Arial' });
      text(s, r[2], x, 2.02, 2.7, 0.35, { fontSize: 12, color: 'FFFFFF', align: 'center' });
      text(s, r[3].map((t, j) => ({ text: t, options: { bullet: true, breakLine: j < 3 } })), x + 0.2, 2.62, 2.35, 2.3, { fontSize: 13.5, paraSpaceAfter: 5 });
      if (i < 2) s.addShape(pres.shapes.LINE, { x: x + 2.72, y: 3.25, w: 0.26, h: 0, line: { color: HEX.muted, width: 2.5, endArrowType: 'triangle' } }); });
    text(s, 'The FRPIM check of a KML', 9.6, 1.5, 3.1, 0.4, { fontSize: 17, bold: true, color: HEX.forest, fontFace: 'Arial' });
    const v = [['Green', HEX.prot, '≥ 50 % of area in Phase 1-2 and ≤ 10 % on Protected or Excluded land'], ['Amber', HEX.amber, 'In between: allowed with written justification by RFO and ACF'],
      ['Red', HEX.red, '> 40 % Protected/Excluded, > 50 % in Phase 4-5, or mostly outside the range']];
    v.forEach((r, i) => { const y = 2.05 + i * 1.02; pill(s, 9.6, y, 1.0, r[0], r[1]); text(s, r[2], 10.75, y - 0.05, 1.95, 0.95, { fontSize: 12 }); });
    card(s, 0.6, 5.35, 12.1, 1.4, HEX.forest);
    text(s, [{ text: 'Decision support, not decision making. ', options: { bold: true, color: HEX.goldL } }, { text: 'The model never approves or rejects. It shows the evidence; the officers decide, and the record shows when and why the model was overridden.', options: { color: 'FFFFFF' } }], 0.95, 5.45, 11.5, 1.2, { fontSize: 16, valign: 'middle' });
    s.addNotes('The workflow follows existing administrative practice. The RFO proposes and certifies; the ACF scrutinises all four ranges; the DCF decides. The portal adds a check against the maps and keeps a complete record. Amber and Red works can still be approved, but only with written reasons from the RFO and ACF, and the DCF\'s decision is recorded as a deviation.');
  }
  // ---- 31-35. walkthrough screens
  const walk = [
    ['Step 1 · RFO uploads a real KML: Digthali Ha. 20', 'Real example', '05_new_check.jpg', [['24.59 ha', 'drawn in the KML'], ['96 %', 'in Phase 1-2'], ['Green', 'FRPIM check']],
      'The RFO of RDF Khedbrahma uploads the real 2027-28 boundary for Digthali Ha. 20. Within seconds the portal shows the boundary on all three maps and the verdict: Green, 96 % in Phase 1-2. The beat is filled in automatically from where the KML falls.'],
    ['The FRPIM findings for the same KML', 'Real example', '06_new_findings.jpg', [['Phase 1-2', 'area by phase, need and feasibility'], ['SMC', 'needed on the plantable area'], ['Species', 'recommended group']],
      'Below the maps, the findings: hectares by phase, need and feasibility class, what FRPIM recommends on this land, the SMC requirement and the species group. The RFO sees the evidence before filling the estimate.'],
    ['Where exactly the work falls', 'Real example', '07_panel.jpg', [['Click', 'any small map to open it large'], ['Range', 'context with neighbouring works'], ['Tap', 'a block for its values']],
      'Clicking any of the three small maps opens this large map: the work in white on its range, with neighbouring works by stage. The ACF and DCF can see exactly where the work falls.'],
    ['Step 1 · RFO certifies the site and SMC', 'Real example', '08_rfo_certify.jpg', [['5', 'field certifications'], ['SMC', 'suitability, works and water'], ['Notes', 'for the ACF']],
      'The RFO certifies five field conditions: boundary walked, area matching, no encroachment or FRA claim, protected land kept out, and species suited. He records SMC suitability, the SMC works and the water source, then submits to the ACF.'],
    ['Step 2 · ACF sees all four ranges in one view', 'Real example', '10_acf_command.jpg', [['4', 'range cards with pending works'], ['League', 'of ranges by area and alignment'], ['Inbox', 'works waiting for scrutiny']],
      'The ACF signs in to a command centre for the whole sub-division: the 3D field, four range cards, the approval pipeline and the inbox.'],
    ['Step 2 · ACF scrutinises and recommends', 'Real example', '12_acf_scrutiny.jpg', [['Checks', 'optional, with inspection date'], ['Remarks', 'required only for Amber/Red'], ['Send', 'to DCF or return to RFO']],
      'On the work file the ACF reviews the RFO certification and the FRPIM findings, records checks and inspection, and sends the work to the DCF.'],
    ['Step 3 · DCF decides with all the evidence on one page', 'Real example', '14_dcf_decision.jpg', [['4', 'decision options'], ['Maps', 'and findings on the same page'], ['Record', 'of every officer\'s action']],
      'The DCF sees the decision tiles, the three maps, the findings, the RFO certification and the ACF scrutiny on one page, and decides.'],
    ['Approved: every step is on record', 'Real example', '16_file_movement.jpg', [['Time', 'and officer ID for every action'], ['Report', 'downloadable for the file'], ['Register', 'with CSV export']],
      'After approval, the file movement shows who did what and when. A complete report can be downloaded for the physical file.']];
  for (const w of walk) {
    const s = newSlide('CONTENT_DARK', w[0], w[1]);
    s.addImage(Object.assign(fit(SH + w[2], 0.6, 1.45, 9.3, 5.3), { shadow: shadow(), altText: w[0] }));
    w[3].forEach((c, i) => { const y = 1.45 + i * 1.82;
      card(s, 10.2, y, 2.5, 1.6, '0B2E20', { line: '1F5A40' });
      text(s, c[0], 10.4, y + 0.15, 2.15, 0.6, { fontSize: 24, bold: true, color: HEX.goldL, fontFace: 'Arial' });
      text(s, c[1], 10.4, y + 0.8, 2.15, 0.7, { fontSize: 13, color: HEX.light }); });
    s.addNotes(w[4] + ' (Screens from a walkthrough of the real KML in a demonstration copy of the portal.)');
  }
  // ---- register
  {
    const s = newSlide('CONTENT', 'The register: real works of RDF Khedbrahma, 2027-28', 'Real data');
    const rows = [['Work ID', 'Site', 'Beat', 'KML ha', 'Phase 1-2', 'Check'], ['RKB/2027-28/001', 'Bavalkathiya Ha. 20 (JICA)', 'Kheroj', '21.80', '83.8 %', 'Green'], ['RKB/2027-28/002', 'Bharmiya Ha. 25 (NPV)', 'Digthali', '30.20', '99.1 %', 'Green'],
      ['RKB/2027-28/003', 'Bodiyan Talav Ha. 30', 'Matoda', '38.29', '57.2 %', 'Green'], ['RKB/2027-28/004', 'Dharoi Ha. 15 (PERG)', 'Dharoi', '21.08', '40.9 %', 'Amber'], ['RKB/2027-28/005', 'Dharoi Ha. 30', 'Dharoi', '37.24', '97.7 %', 'Green'],
      ['RKB/2027-28/006', 'Digthali Ha. 20', 'Digthali', '24.59', '96.0 %', 'Green'], ['RKB/2027-28/007', 'Digthali Ha. 05', 'Digthali', '6.19', '98.8 %', 'Green'], ['RKB/2027-28/008', 'Ambaigadha Ha. 8 (CAMPA)', 'Matoda', '8.43', '95.4 %', 'Green'],
      ['Total', '8 sites', '5 beats', '187.82', '81.4 %', '7 G · 1 A']];
    s.addTable(rows.map((r, i) => r.map((c, j) => ({ text: c, options: { bold: i === 0 || i === 9 || j === 5, color: i === 0 ? 'FFFFFF' : j === 5 && i > 0 && i < 9 ? (c === 'Green' ? '17803A' : 'A65C00') : HEX.ink,
      fill: { color: i === 0 ? HEX.forest : i === 9 ? 'DFEBE2' : i % 2 ? 'FFFFFF' : 'F6F9F6' }, align: j >= 3 ? 'right' : 'left' } }))),
      { x: 0.6, y: 1.5, w: 8.4, colW: [1.75, 2.75, 1.05, 0.95, 1.05, 0.85], fontSize: 13, rowH: 0.47, border: { type: 'none' }, margin: [0.03, 0.08, 0.03, 0.08] });
    s.addImage(Object.assign(fit(SH + '04_register.jpg', 9.3, 1.5, 3.4, 2.4), { shadow: shadow(), altText: 'Register screen' }));
    card(s, 9.3, 4.15, 3.4, 2.6, HEX.soft);
    text(s, [{ text: 'Found by the portal', options: { bold: true, color: HEX.forest, breakLine: true } }, { text: 'Every KML is 5-41 % larger than the area in its file name; the portal flags any difference over 10 % before the estimate.', options: { breakLine: true } },
      { text: 'A duplicate upload of Bavalkathiya was detected: 100 % overlap with 001.', options: {} }], 9.5, 4.3, 3.05, 2.35, { fontSize: 13, paraSpaceAfter: 4 });
    s.addNotes('These are the real works held in the register for RDF Khedbrahma. 001 has been approved; the others are drafts with the RFO for certification. Two practical findings came out immediately: every boundary is larger than its named area, and a duplicate upload was caught by overlap.');
  }
  // ============================================================ SECTION: CLOSE
  section('Benefits and way forward');
  {
    const s = newSlide('CONTENT', 'What it changes for each office', 'Benefits');
    const b = [['FaUserTie', '2F9A66', 'RFO', ['Knows which beats to propose first', 'Checks a boundary on the phone before the estimate', 'Gets treatment, species and SMC per block']],
      ['FaUserCheck', '3F7FD6', 'ACF', ['Sees four ranges in one view', 'Scrutiny focused on Amber and Red works', 'Field checks targeted at marginal blocks']],
      ['FaGavel', 'D2861A', 'DCF', ['Decides with maps and evidence on one page', 'Every deviation justified and recorded', 'Range league of alignment and pendency']],
      ['FaLandmark', HEX.forest, 'Department', ['Money directed to the most degraded, most restorable land', 'Transparent, auditable record of every approval', 'Open data, free computing, ready to scale']]];
    for (let i = 0; i < 4; i++) { const x = 0.6 + i * 3.07;
      card(s, x, 1.5, 2.87, 5.2, HEX.soft);
      await iconCircle(s, x + 0.3, 1.8, 0.85, b[i][0], b[i][1]);
      text(s, b[i][2], x + 0.3, 2.85, 2.4, 0.5, { fontSize: 22, bold: true, color: HEX.forest, fontFace: 'Arial' });
      text(s, b[i][3].map((t, j) => ({ text: t, options: { bullet: true, breakLine: j < 2 } })), x + 0.3, 3.45, 2.4, 3.1, { fontSize: 14, paraSpaceAfter: 8 }); }
    s.addNotes('The benefits, office by office. For the RFO: clear priorities and a way to check a site before the estimate. For the ACF: one view of four ranges and scrutiny where it matters. For the DCF: evidence on one page and a record of every deviation. For the department: money on the right land, and a transparent record.');
  }
  {
    const s = newSlide('CONTENT', 'Way forward', 'Recommendations');
    const t = [['Now', 'Use Map 3 for the 2027-28 APO', 'Draw targets from robust Phase 1-2 blocks, ordered by RPS.'], ['Next season', 'Route every estimate through VanDrishti', 'FRPIM check attached to each file; Amber and Red with reasons.'],
      ['3 months', 'Complete field accuracy', '38 blind plots in Khedbrahma; publish accuracy with confidence intervals.'], ['6 months', 'Whole Sabarkantha Division', 'Seven ranges; scripts ready; portal on a departmental server.'],
      ['Every 2 years', 'Re-run and monitor', 'Same indicators measure survival and canopy gain on approved works.']];
    s.addShape(pres.shapes.LINE, { x: 0.9, y: 2.25, w: 11.5, h: 0, line: { color: HEX.rule, width: 3 } });
    t.forEach((r, i) => { const x = 0.6 + i * 2.45;
      s.addShape(pres.shapes.OVAL, { x: x + 0.15, y: 2.0, w: 0.5, h: 0.5, fill: { color: i === 0 ? HEX.gold : HEX.forest }, line: { color: 'FFFFFF', width: 3 } });
      text(s, r[0], x, 1.45, 2.3, 0.4, { fontSize: 15, bold: true, color: HEX.gold });
      card(s, x, 2.8, 2.3, 3.9, HEX.soft);
      text(s, r[1], x + 0.2, 2.95, 1.95, 1.0, { fontSize: 16, bold: true, color: HEX.forest, fontFace: 'Arial' });
      text(s, r[2], x + 0.2, 4.0, 1.95, 2.5, { fontSize: 14 }); });
    s.addNotes('The way forward: use the priority map for the 2027-28 plan of operations now; route every restoration estimate through VanDrishti from the next season; complete the field accuracy assessment; extend to all seven ranges of the division, with the portal hosted by the IT cell; and re-run the model every two years to monitor results.');
  }
  {
    const s = pres.addSlide({ masterName: 'DARK', sectionTitle: SEC });
    s.addImage(Object.assign(fit(IMG + 'hero.png', 5.9, 1.0, 7.4, 5.8), { altText: '3D priority field' }));
    s.addShape(pres.shapes.OVAL, { x: 0.7, y: 0.7, w: 1.4, h: 1.4, fill: { color: 'FFFFFF' }, line: { color: HEX.goldL, width: 2.5 } });
    s.addImage({ path: IMG + 'logo.png', x: 0.84, y: 0.84, w: 1.12, h: 1.12, altText: 'VanDrishti logo' });
    text(s, 'Right land.\nRight treatment.\nRight order.', 0.7, 2.5, 6.2, 2.4, { fontSize: 44, bold: true, color: 'FFFFFF', fontFace: 'Arial' });
    text(s, 'FRPIM model  ·  Van Punarjeevan Atlas  ·  VanDrishti portal', 0.7, 5.0, 6.2, 0.4, { fontSize: 16, color: HEX.mint });
    text(s, [{ text: 'Thank you', options: { bold: true, color: HEX.goldL, fontSize: 22, breakLine: true } }, { text: 'Kathan H. Patel  ·  ACF (Trainee), CASFOS Coimbatore', options: { color: HEX.light, fontSize: 14 } }], 0.7, 5.75, 6.5, 0.9, {});
    s.addNotes('To close: right land, right treatment, right order. The model gives the evidence, the atlas makes it readable, and VanDrishti puts it into every decision, with the final word always with the officers. Thank you.');
  }

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log('written', OUT);
})();
