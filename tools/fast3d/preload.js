// Loaded with `node --require`: adds page.js to every page that Playwright opens, so a cartoon's own render
// scripts stay as they are. FAST3D=0 switches it off. FAST3D_LOG=file writes the time of every frame.
const fs = require('fs'), path = require('path'), Module = require('module');
const OFF = process.env.FAST3D === '0', LOG = process.env.FAST3D_LOG, page = path.join(__dirname, 'page.js');

function patch(type) {
  if (type.fast3d) return;
  type.fast3d = true;
  const launch = type.launch;
  type.launch = async function (...o) {
    const b = await launch.apply(this, o), newPage = b.newPage, newContext = b.newContext;
    b.newPage = async function (...a) { const p = await newPage.apply(b, a); if (!OFF) await p.addInitScript({ path: page }); watch(p); return p; };
    b.newContext = async function (...a) { const c = await newContext.apply(b, a); if (!OFF) await c.addInitScript({ path: page }); return c; };
    return b;
  };
}
// Says once which speed-ups found their shader, so a cartoon with a different shader does not pass unnoticed.
function watch(p) {
  const evaluate = p.evaluate;
  let frames = 0;
  p.evaluate = async function (...a) {
    const t = Date.now(), v = await evaluate.apply(p, a);
    if (typeof a[1] !== 'number') return v;
    if (LOG) fs.appendFileSync(LOG, JSON.stringify({ pid: process.pid, n: a[1], t, ms: Date.now() - t }) + '\n');
    if (!OFF && ++frames === 3) {
      const on = Object.keys(await evaluate.call(p, () => window.FAST ? window.FAST.on : {}));
      process.stderr.write('[fast3d] ' + (on.length ? 'on: ' + on.join(', ') : 'nothing matched, this cartoon renders at its usual speed') + '\n');
    }
    return v;
  };
}
const load = Module._load;
Module._load = function (id, ...a) {
  const m = load.call(this, id, ...a);
  if (/^(playwright|playwright-core|@playwright\/test)$/.test(id) && m.chromium) patch(m.chromium);
  return m;
};
