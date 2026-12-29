// takes the small pictures for the list. run the dev server first, then: node scripts/pictures.mjs [ids]
import { mkdirSync, writeFileSync } from 'node:fs';
import { chromium } from 'playwright-core';

const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage({ viewport: { width: 900, height: 900 }, deviceScaleFactor: 1 });
mkdirSync('public/pictures', { recursive: true });
await page.goto('http://localhost:4402/?alone');
const all = await page.evaluate(async () => (await import('/src/catalog.ts')).ITEMS.map((i) => [i.id, i.kit ?? 'none']));
const wanted = process.argv.slice(2);
for (const [id, kit] of wanted.length ? all.filter(([id]) => wanted.includes(id)) : all) {
  await page.goto(`http://localhost:4402/?alone#item=${id}&extra=${kit}`);
  await page.reload();
  // only the model, on nothing
  await page.addStyleTag({ content: 'body, html { background: none !important } header, .callouts, .foot, .panel { opacity: 0 } .panel { left: 100% !important }' });
  await page.waitForFunction(() => !document.getElementById('loading') && !document.querySelector('.wait'), null, { timeout: 60000 });
  await page.evaluate(() => { dispatchEvent(new Event('resize')); });
  // a step back, so the ends aren't cut off
  await page.evaluate(() => document.querySelector('.stage').dispatchEvent(new KeyboardEvent('keydown', { key: '-', bubbles: true })));
  await page.waitForTimeout(2500);
  const shot = (await page.screenshot({ omitBackground: true })).toString('base64');
  // trims the empty space and shrinks it
  const small = await page.evaluate(async (data) => {
    const im = new Image();
    im.src = `data:image/png;base64,${data}`;
    await im.decode();
    const c = document.createElement('canvas');
    c.width = im.width; c.height = im.height;
    const g = c.getContext('2d');
    g.drawImage(im, 0, 0);
    const all = g.getImageData(0, 0, c.width, c.height), d = all.data;
    // the soft shadow on the floor goes away
    for (let i = 3; i < d.length; i += 4) if (d[i] < 95) d[i] = 0;
    g.putImageData(all, 0, 0);
    let [x0, y0, x1, y1] = [c.width, c.height, 0, 0];
    for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) if (d[(y * c.width + x) * 4 + 3] > 120) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    const w = x1 - x0 + 1, h = y1 - y0 + 1, k = Math.min(1, 420 / w, 300 / h);
    const o = document.createElement('canvas');
    o.width = Math.round(w * k); o.height = Math.round(h * k);
    const p = o.getContext('2d');
    p.imageSmoothingQuality = 'high';
    p.drawImage(c, x0, y0, w, h, 0, 0, o.width, o.height);
    return o.toDataURL('image/webp', 0.86).split(',')[1];
  }, shot);
  writeFileSync(`public/pictures/${id}.webp`, Buffer.from(small, 'base64'));
  console.log(id);
}
await browser.close();
