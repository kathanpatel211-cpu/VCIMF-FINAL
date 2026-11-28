const { chromium } = require('playwright');
const dir = process.argv[2];
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + dir + '/cover.html'); await p.waitForTimeout(800);
  await p.pdf({ path: dir + '/cover.pdf', format: 'A4', printBackground: true, margin: { top: 0, bottom: 0, left: 0, right: 0 } });
  await p.goto('file://' + dir + '/body.html'); await p.waitForTimeout(1500);
  const head = '<div style="width:100%;font-family:Arial,sans-serif;font-size:7px;color:#5b6b60;padding:0 18mm;display:flex;justify-content:space-between;"><span>Satellite-Guided Forest Restoration Planning · Sub-division 2, Sabarkantha Forest Division</span><span>FRPIM v2.2 · VanDrishti</span></div>';
  const foot = '<div style="width:100%;font-family:Arial,sans-serif;font-size:7.5px;color:#5b6b60;padding:0 18mm;display:flex;justify-content:space-between;border-top:0.5px solid #d5ddd6;padding-top:4px;margin:0 18mm"><span>Kathan H. Patel · ACF (Trainee), CASFOS Coimbatore</span><span><span class="pageNumber"></span></span></div>';
  await p.pdf({ path: dir + '/body.pdf', format: 'A4', printBackground: true, displayHeaderFooter: true, headerTemplate: head, footerTemplate: foot,
    margin: { top: '16mm', bottom: '17mm', left: '17mm', right: '17mm' } });
  await b.close();
})();
