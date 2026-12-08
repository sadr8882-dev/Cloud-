// Renders <dir>/index.html frame by frame into <dir>/out.mp4 with <dir>/voice.wav.
// The page must expose: window.setup(timeline) (async ok) and window.renderFrame(t) (async ok),
// and draw into a 1080x1920 element with id="stage".
// Usage: node render.cjs <dir> [fps=30] [workers=3] [--preview t1,t2,...]
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');

(async () => {
  const dir = path.resolve(process.argv[2]);
  const fps = +(process.argv[3] || 30);
  const workers = +(process.argv[4] || 3);
  const pi = process.argv.indexOf('--preview');
  const preview = pi > 0 ? process.argv[pi + 1].split(',').map(Number) : null;
  const timeline = JSON.parse(fs.readFileSync(path.join(dir, 'timeline.json'), 'utf8'));
  const frames = path.join(dir, preview ? 'preview' : 'frames');
  fs.rmSync(frames, { recursive: true, force: true });
  fs.mkdirSync(frames, { recursive: true });

  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const open = async () => {
    const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
    page.on('pageerror', (e) => console.error('pageerror', e.message));
    page.on('console', (m) => m.type() === 'error' && console.error('console', m.text()));
    await page.goto('file://' + path.join(dir, 'index.html'));
    await page.evaluate(async (tl) => { await document.fonts.ready; await window.setup(tl); }, timeline);
    return page;
  };

  const times = preview || Array.from({ length: Math.ceil(timeline.total * fps) }, (_, i) => i / fps);
  const t0 = Date.now();
  let done = 0;
  const chunk = Math.ceil(times.length / workers);
  await Promise.all(Array.from({ length: workers }, async (_, w) => {
    const page = await open();
    const stage = await page.$('#stage');
    for (let i = w * chunk; i < Math.min(times.length, (w + 1) * chunk); i++) {
      await page.evaluate((t) => window.renderFrame(t), times[i]);
      const name = preview ? `t${times[i].toFixed(2)}.png` : `f${String(i).padStart(5, '0')}.jpg`;
      await stage.screenshot({ path: path.join(frames, name), type: preview ? 'png' : 'jpeg', quality: preview ? undefined : 92 });
      if (++done % 150 === 0) console.log(`${done}/${times.length} frames, ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    await page.close();
  }));
  await browser.close();
  if (preview) { console.log('preview frames in', frames); return; }

  const out = path.join(dir, 'out.mp4');
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(fps), '-i', path.join(frames, 'f%05d.jpg'),
    '-i', path.join(dir, 'voice.wav'), '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]);
  fs.rmSync(frames, { recursive: true, force: true });
  console.log('done', out, ((Date.now() - t0) / 1000).toFixed(0) + 's');
})();
