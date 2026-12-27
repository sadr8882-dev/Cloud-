// node render.cjs                 -> full render: 60 fps x 3 subframes, tmix motion blur, muxed soundtrack -> out.mp4
// node render.cjs --beats         -> one still per beat (mid-beat) + contact sheet in preview/
// node render.cjs --at 1.2,3.4    -> specific stills
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const DIR = __dirname, FPS = 60, SUB = 3, WORKERS = 3;
const args = process.argv.slice(2);
const VERT = !!process.env.VERT, VW = VERT ? 1080 : 1920, VH = VERT ? 1920 : 1080;

async function openPage(browser) {
  const page = await browser.newPage({ viewport: { width: VW, height: VH }, deviceScaleFactor: 1 });
  page.on('pageerror', (e) => console.error('pageerror', e.message));
  await page.goto('file://' + path.join(DIR, 'index.html') + (VERT ? '?v' : ''));
  await page.evaluate(() => window.ready);
  return page;
}
async function shoot(page, t, file) { await page.evaluate((t) => window.seek(t), t); await page.screenshot({ path: file, type: 'png' }); }

(async () => {
  const browser = await chromium.launch();
  const pg = await openPage(browser); const TOTAL = await pg.evaluate(() => window.TOTAL); await pg.close();
  if (args[0] === '--beats' || args[0] === '--at') {
    const dir = path.join(DIR, 'preview'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir);
    const times = args[0] === '--beats' ? Array.from({ length: TOTAL * 2 }, (_, i) => i * 0.5 + 0.3) : args[1].split(',').map(Number);
    const page = await openPage(browser);
    for (const t of times) await shoot(page, t, path.join(dir, `t${t.toFixed(2).padStart(5, '0')}.png`));
    await browser.close(); console.log('preview in', dir); return;
  }
  const fdir = path.join(DIR, 'frames'); fs.rmSync(fdir, { recursive: true, force: true }); fs.mkdirSync(fdir);
  const page0 = await openPage(browser);
  const b64 = await page0.evaluate(() => window.renderAudio());
  fs.writeFileSync(path.join(DIR, 'music.wav'), Buffer.from(b64, 'base64'));
  await page0.close();
  const N = TOTAL * FPS * SUB;
  let next = 0, done = 0;
  await Promise.all(Array.from({ length: WORKERS }, async () => {
    const page = await openPage(browser);
    while (true) {
      const i = next++; if (i >= N) break;
      await shoot(page, (i - (SUB - 1) / 2) / (FPS * SUB), path.join(fdir, String(i).padStart(5, '0') + '.png'));
      if (++done % 300 === 0) console.log(done, '/', N);
    }
  }));
  await browser.close();
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS * SUB), '-i', path.join(fdir, '%05d.png'), '-i', path.join(DIR, 'music.wav'), '-i', path.join(DIR, 'voice.wav'),
    '-filter_complex', `[0:v]tmix=frames=${SUB},select='eq(mod(n\\,${SUB})\\,${SUB - 1})',setpts=N/(${FPS}*TB)[v];[2:a]volume=1.6,asplit[v1][v2];[1:a]volume=0.55[m];[m][v1]sidechaincompress=threshold=0.04:ratio=5:attack=8:release=300[mc];[mc][v2]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]`,
    '-map', '[v]', '-map', '[a]', '-r', String(FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-t', String(TOTAL), path.join(DIR, VERT ? 'out-vertical.mp4' : 'out.mp4')], { stdio: 'inherit' });
  console.log('done', path.join(DIR, VERT ? 'out-vertical.mp4' : 'out.mp4'));
})();
