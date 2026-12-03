// Usage: node render.js stills out_prefix 100,400  |  node render.js video out.mp4 [scale]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
(async () => {
  const [mode, out, arg] = process.argv.slice(2);
  const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('console', m => console.log('page:', m.text())); page.on('pageerror', e => console.log('ERR', e.message));
  await page.goto('file://' + path.resolve(__dirname, 'scene.html'));
  const grab = async (f, q) => {
    const b64 = await page.evaluate(([f, q]) => { drawFrame(f); return document.getElementById('cv').toDataURL('image/jpeg', q).split(',')[1]; }, [f, q]);
    return Buffer.from(b64, 'base64');
  };
  if (mode === 'stills') {
    const fs = require('fs');
    for (const f of arg.split(',').map(Number)) fs.writeFileSync(`${out}${String(f).padStart(4, '0')}.jpg`, await grab(f, .85));
  } else {
    const N = await page.evaluate(() => window.N);
    const scale = Number(arg || 1);
    const vf = scale !== 1 ? ['-vf', `scale=${Math.round(1080 * scale)}:${Math.round(1920 * scale)}:flags=lanczos`] : [];
    const ff = spawn('ffmpeg', ['-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', ...vf, '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'ignore', 'inherit'] });
    const t0 = Date.now();
    for (let f = 0; f < N; f++) {
      const buf = await grab(f, .96);
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 150 === 0) console.log(`frame ${f}/${N} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  await browser.close();
})();
