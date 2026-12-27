// Minimal subtitles: short phrases (≤ ~30 chars), timed by character share of the spoken line.
window.subChunks = function (text) {
  const words = text.split(' '), out = []; let cur = '';
  for (const w of words) {
    const t = cur ? cur + ' ' + w : w;
    if (t.length > 30 && cur) { out.push(cur); cur = w; } else cur = t;
    if (/[.,?!]$/.test(w) && cur.length > 14) { out.push(cur); cur = ''; }
  }
  if (cur) out.push(cur);
  return out;
};
window.subAt = function (scene, localT) {
  if (localT < 0 || localT > scene.dur + 0.25) return '';
  const ch = (scene._chunks ||= window.subChunks(scene.text));
  const total = ch.reduce((a, c) => a + c.length + 4, 0);
  let acc = 0;
  for (const c of ch) { acc += c.length + 4; if (localT <= (acc / total) * scene.dur) return c; }
  return ch[ch.length - 1];
};
window.drawSubs = function (ctx, scene, localT, o = {}) {
  const s = window.subAt(scene, localT); if (!s) return;
  ctx.save();
  ctx.font = `${o.weight || 500} ${o.size || 46}px ${o.font || 'Inter'}`;
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.shadowColor = 'rgba(0,0,0,0.65)'; ctx.shadowBlur = 18; ctx.shadowOffsetY = 2;
  ctx.fillStyle = o.color || '#f2efe9';
  ctx.fillText(s, 540, o.y || 1600);
  ctx.restore();
};
