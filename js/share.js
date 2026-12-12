/* Коды и ссылки.
   Тест учителя → код «T1…» (ссылка, QR). Результат ученика → код «R1…», который учитель вставляет в журнал.
   В кодах только латинские буквы, цифры и дефис — их удобно пересылать в мессенджерах. */
(function (root) {
  'use strict';
  const MS = root.MS = root.MS || {};

  function toB64(bytes) {
    let bin = '';
    for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
    return btoa(bin).replace(/=+$/, '').replace(/\+/g, '-0').replace(/\//g, '-1');
  }
  function fromB64(s) {
    s = s.replace(/-([01])/g, (m, d) => (d === '0' ? '+' : '/'));
    while (s.length % 4) s += '=';
    const bin = atob(s), out = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }
  async function pack(obj) {
    const data = new TextEncoder().encode(JSON.stringify(obj));
    if (typeof CompressionStream !== 'undefined') {
      try {
        const buf = await new Response(new Blob([data]).stream().pipeThrough(new CompressionStream('deflate-raw'))).arrayBuffer();
        return 'z' + toB64(new Uint8Array(buf));
      } catch (e) { /* сожмём без архиватора */ }
    }
    return 'p' + toB64(data);
  }
  async function unpack(s) {
    const kind = s[0], bytes = fromB64(s.slice(1));
    let text;
    if (kind === 'z') {
      if (typeof DecompressionStream === 'undefined') throw new Error('Этот браузер не умеет открывать сжатые коды — обновите его.');
      const buf = await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer();
      text = new TextDecoder().decode(buf);
    } else if (kind === 'p') {
      text = new TextDecoder().decode(bytes);
    } else throw new Error('Неизвестный формат кода');
    return JSON.parse(text);
  }
  const str = (v, max) => String(v == null ? '' : v).slice(0, max || 3000);
  function fnv(s) { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; } return h.toString(36); }

  /* ---------- тесты ---------- */
  function compactTest(t) {
    return {
      t: t.title, g: t.grade || '', d: t.desc || '', m: t.minutes || 0, s: t.shuffle ? 1 : 0, f: t.mode === 'exam' ? 'exam' : 'any',
      q: (t.questions || []).map(q => (q.type === 'gen' ? { k: 'g', g: q.gen }
        : q.type === 'choice' ? { k: 'c', q: q.q, o: q.options, c: q.correct, e: q.explain || undefined }
          : { k: 'i', q: q.q, a: q.answer, e: q.explain || undefined, h: q.hint || undefined }))
    };
  }
  function expandTest(o) {
    if (!o || !Array.isArray(o.q)) throw new Error('Код теста повреждён');
    const questions = o.q.slice(0, 200).map(x => {
      if (x && x.k === 'g') return { type: 'gen', gen: str(x.g, 40) };
      if (x && x.k === 'c') {
        const options = (Array.isArray(x.o) ? x.o : []).slice(0, 8).map(v => str(v, 600));
        return { type: 'choice', q: str(x.q), options, correct: Math.max(0, Math.min(options.length - 1, x.c | 0)), explain: str(x.e) };
      }
      return { type: 'input', q: str(x && x.q), answer: str(x && x.a, 120), explain: str(x && x.e), hint: str(x && x.h, 200) };
    }).filter(q => (q.type === 'gen' ? !!(MS.gen && MS.gen.gens[q.gen]) : q.q.trim() !== '' && (q.type !== 'choice' || q.options.length >= 2)));
    return {
      title: str(o.t, 120) || 'Тест', grade: str(o.g, 40), desc: str(o.d, 600), minutes: Math.max(0, Math.min(240, o.m | 0)),
      shuffle: !!o.s, mode: o.f === 'exam' ? 'exam' : 'any', questions
    };
  }
  const testCode = async t => 'T1' + (await pack(compactTest(t)));
  async function readTest(code) {
    code = String(code).trim().replace(/^.*#t-/, '');
    if (!/^T1[zp][A-Za-z0-9-]+$/.test(code)) throw new Error('Это не похоже на код теста');
    const t = expandTest(await unpack(code.slice(2)));
    t.key = 'c' + fnv(code);
    return t;
  }

  /* ---------- результаты ---------- */
  const sig = o => fnv([o.n, o.t, o.s, o.m, o.d, o.a, o.md || '', 'math-diyor'].join('|'));
  async function resultCode(r) {
    const o = { n: r.name, c: r.group || '', t: r.title, i: r.testKey || '', s: r.score, m: r.max, d: r.date, tm: r.time, a: r.marks, md: r.mode === 'train' ? 't' : 'e' };
    o.h = sig(o);
    return 'R1' + (await pack(o));
  }
  async function readResult(code) {
    const o = await unpack(code.slice(2));
    if (!o || typeof o !== 'object') throw new Error('Код повреждён');
    // поддельный код может содержать что угодно — держим числа в разумных пределах
    const max = Math.max(1, Math.min(500, o.m | 0));
    return {
      id: 'imp-' + fnv(code), name: str(o.n, 80) || 'Без имени', group: str(o.c, 40), title: str(o.t, 120), testKey: str(o.i, 40),
      score: Math.min(max, Math.max(0, o.s | 0)), max, date: +o.d || Date.now(), time: Math.max(0, o.tm | 0),
      marks: str(o.a, 500).replace(/[^01]/g, '').slice(0, max), mode: o.md === 't' ? 'train' : 'exam', verified: o.h === sig(o), source: 'code'
    };
  }
  const findCodes = (text, letter) => String(text || '').match(new RegExp(letter + '1[zp][A-Za-z0-9-]{8,}', 'g')) || [];

  /* ---------- ссылки, Telegram, QR ---------- */
  function framed() { try { return root.self !== root.top; } catch (e) { return true; } }
  function baseUrl() {
    const s = MS.store ? MS.store.settings() : {};
    if (s.siteUrl) return s.siteUrl.trim().replace(/#.*$/, '');
    if (/^https?:$/.test(root.location.protocol) && !framed()) return root.location.href.replace(/#.*$/, '');
    return '';
  }
  const link = hash => { const b = baseUrl(); return b ? b + '#' + hash : ''; };
  const telegram = (text, url) => 'https://t.me/share/url?url=' + encodeURIComponent(url || baseUrl() || ' ') + '&text=' + encodeURIComponent(text);
  function qrSvg(text) {
    if (typeof root.qrcode !== 'function' || !text || text.length > 1800) return '';
    let qr;
    try { qr = root.qrcode(0, text.length > 900 ? 'L' : 'M'); qr.addData(text); qr.make(); } catch (e) { return ''; }
    const n = qr.getModuleCount(), m = 3;
    let d = '';
    for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) if (qr.isDark(r, c)) d += 'M' + (c + m) + ',' + (r + m) + 'h1v1h-1z';
    return '<svg class="qr" viewBox="0 0 ' + (n + 2 * m) + ' ' + (n + 2 * m) + '" shape-rendering="crispEdges" role="img" aria-label="QR-код"><rect width="100%" height="100%" fill="#fff"/><path d="' + d + '" fill="#000"/></svg>';
  }

  MS.share = { pack, unpack, testCode, readTest, compactTest, expandTest, resultCode, readResult, findCodes, framed, baseUrl, link, telegram, qrSvg, fnv };
})(typeof window !== 'undefined' ? window : globalThis);
