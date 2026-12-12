/* Математическая разметка.
   Текст пишется обычными словами, формулы — между знаками $...$.
   Внутри формул понимаются: \frac{a}{b}, \sqrt{x}, \sqrt[3]{x}, x^{2}, a_{1}, \cdot, \times, \le, \ge,
   \ne, \pm, \pi, \alpha, \circ, \sin, \cos, \tg, \log, \text{...}, \sys{ур1}{ур2} и др.
   MS.fmt.html(text)  → безопасный HTML (всё экранируется),
   MS.fmt.plain(text) → простой текст (для копирования, печати, Telegram). */
(function (root) {
  'use strict';
  const MS = root.MS = root.MS || {};

  const ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ESC[c]);

  const SYM = {
    cdot: '·', times: '×', div: ':', pm: '±', mp: '∓', le: '≤', ge: '≥', leq: '≤', geq: '≥', ne: '≠', neq: '≠',
    approx: '≈', to: '→', Rightarrow: '⇒', infty: '∞', pi: 'π', alpha: 'α', beta: 'β', gamma: 'γ', varphi: 'φ',
    phi: 'φ', circ: '°', angle: '∠', triangle: '△', perp: '⊥', parallel: '∥', in: '∈', cup: '∪', cap: '∩',
    emptyset: '∅', ldots: '…', dots: '…', '%': '%', '{': '{', '}': '}', '|': '|', '$': '$',
    ',': ' ', ';': ' ', ' ': ' ', quad: ' '
  };
  const OPS = new Set(['cdot', 'times', 'div', 'pm', 'mp', 'le', 'ge', 'leq', 'geq', 'ne', 'neq', 'approx', 'to',
    'Rightarrow', 'in', 'cup', 'cap', 'perp', 'parallel']);
  const FN = new Set(['sin', 'cos', 'tg', 'ctg', 'log', 'lg', 'ln', 'arcsin', 'arccos', 'arctg', 'max', 'min', 'exp']);
  const SUP = { 0: '⁰', 1: '¹', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹', '-': '⁻', '−': '⁻', '+': '⁺', n: 'ⁿ', '°': '°' };
  const SUB = { 0: '₀', 1: '₁', 2: '₂', 3: '₃', 4: '₄', 5: '₅', 6: '₆', 7: '₇', 8: '₈', 9: '₉' };

  /* ---------- разбор формулы в дерево ---------- */
  function parse(src) {
    let i = 0;
    const n = src.length;
    const cmd = () => {
      i++;
      if (i >= n) return '';
      if (/[A-Za-z]/.test(src[i])) { let s = ''; while (i < n && /[A-Za-z]/.test(src[i])) s += src[i++]; return s; }
      return src[i++];
    };
    const raw = () => {
      while (src[i] === ' ') i++;
      if (src[i] !== '{') return '';
      i++;
      let d = 1, s = '';
      while (i < n) { const c = src[i++]; if (c === '{') d++; else if (c === '}' && --d === 0) break; s += c; }
      return s;
    };
    const group = () => {
      while (src[i] === ' ') i++;
      if (src[i] === '{') { i++; const s = seq(); if (src[i] === '}') i++; return s; }
      const a = atom();
      return a ? [a] : [];
    };
    const seq = () => { const out = []; while (i < n && src[i] !== '}') { const it = item(); if (it) out.push(it); } return out; };
    const item = () => {
      let a = atom();
      if (!a) return null;
      while (i < n && (src[i] === '^' || src[i] === '_')) {
        const op = src[i++];
        a = { t: op === '^' ? 'sup' : 'sub', b: a, s: group() };
      }
      return a;
    };
    function atom() {
      const c = src[i];
      if (c === undefined) return null;
      if (c === '\\') {
        const name = cmd();
        if (name === 'frac' || name === 'dfrac') return { t: 'frac', a: group(), b: group() };
        if (name === 'sqrt') {
          let idx = null;
          if (src[i] === '[') { i++; let s = ''; while (i < n && src[i] !== ']') s += src[i++]; i++; idx = s; }
          return { t: 'sqrt', idx, r: group() };
        }
        if (name === 'sys') return { t: 'sys', a: group(), b: group() };
        if (name === 'text') return { t: 'text', v: raw() };
        if (name === 'left' || name === 'right') { const a = atom(); return a && !(a.t === 'ch' && a.v === '.') ? a : { t: 'ch', v: '' }; }
        if (FN.has(name)) return { t: 'fn', v: name };
        if (Object.prototype.hasOwnProperty.call(SYM, name)) return { t: OPS.has(name) ? 'op' : 'ch', v: SYM[name] };
        return { t: 'ch', v: name };
      }
      i++;
      if (c === '{') { const s = seq(); if (src[i] === '}') i++; return { t: 'grp', c: s }; }
      if (c === ' ' || c === '\n' || c === '\t') return null;
      if (/[0-9]/.test(c)) {
        let s = c;
        while (i < n && (/[0-9]/.test(src[i]) || ((src[i] === ',' || src[i] === '.') && /[0-9]/.test(src[i + 1] || '')))) s += src[i++];
        return { t: 'num', v: s.replace('.', ',') };
      }
      if (/[A-Za-z]/.test(c)) return { t: 'var', v: c };
      if (c === '-' || c === '−') return { t: 'minus' };
      if (c === '+' || c === '=' || c === '<' || c === '>' || c === ':') return { t: 'op', v: c };
      if (c === '*') return { t: 'op', v: '·' };
      if (c === "'") return { t: 'ch', v: '′' };
      return { t: 'ch', v: c };
    }
    const top = [];
    while (i < n) {
      if (src[i] === '}') { i++; continue; }
      const it = item();
      if (it) top.push(it);
    }
    return top;
  }

  // минус унарный, если перед ним ничего нет, знак операции или открывающая скобка
  const unary = p => !p || p.t === 'op' || p.t === 'minus' || p.t === 'fn' || (p.t === 'ch' && ('([{;,'.includes(p.v) || (p.v === '|' && p.open)));
  // пробелы не считаем «предыдущим» знаком; у модуля |…| отличаем открывающую черту от закрывающей
  function walk(nodes, fn) {
    let out = '', prev = null;
    for (const nd of nodes) {
      if (nd.t === 'ch' && nd.v === '|') nd.open = unary(prev);
      out += fn(nd, prev);
      if (!(nd.t === 'ch' && nd.v.trim() === '')) prev = nd;
    }
    return out;
  }

  /* ---------- дерево → HTML ---------- */
  const html = nodes => walk(nodes, hnode);
  function hnode(nd, prev) {
    switch (nd.t) {
      case 'num': return esc(nd.v);
      case 'var': return '<i>' + esc(nd.v) + '</i>';
      case 'op': return '<span class="mo">' + esc(nd.v) + '</span><wbr>';
      case 'minus': return unary(prev) ? '−' : '<span class="mo">−</span><wbr>';
      case 'fn': return '<span class="mf">' + nd.v + '</span>';
      case 'ch': return esc(nd.v);
      case 'text': return '<span class="mt">' + esc(nd.v) + '</span>';
      case 'grp': return html(nd.c);
      case 'sup': return hnode(nd.b, prev) + '<sup>' + html(nd.s) + '</sup>';
      case 'sub': return hnode(nd.b, prev) + '<sub>' + html(nd.s) + '</sub>';
      case 'frac': return '<span class="mfr"><span>' + html(nd.a) + '</span><span>' + html(nd.b) + '</span></span>';
      case 'sqrt': return '<span class="msq">' + (nd.idx ? '<sup>' + esc(nd.idx) + '</sup>' : '') + '√<span>' + html(nd.r) + '</span></span>';
      case 'sys': return '<span class="msys"><span>' + html(nd.a) + '</span><span>' + html(nd.b) + '</span></span>';
    }
    return '';
  }

  /* ---------- дерево → простой текст ---------- */
  const needPar = s => /[\s+\-−·×:/]/.test(s);
  const supText = s => ([...s].every(ch => SUP[ch]) ? [...s].map(ch => SUP[ch]).join('') : '^(' + s + ')');
  const plain = nodes => walk(nodes, pnode);
  function pnode(nd, prev) {
    switch (nd.t) {
      case 'num': case 'ch': case 'var': case 'text': return nd.v;
      case 'op': return ' ' + nd.v + ' ';
      case 'minus': return unary(prev) ? '−' : ' − ';
      case 'fn': return nd.v + ' ';
      case 'grp': return plain(nd.c);
      case 'sup': return pnode(nd.b, prev).trimEnd() + supText(plain(nd.s).trim()) + (nd.b.t === 'fn' ? ' ' : '');
      case 'sub': {
        const s = plain(nd.s).trim();
        return pnode(nd.b, prev).trimEnd() + ([...s].every(ch => SUB[ch]) ? [...s].map(ch => SUB[ch]).join('') : '_' + s) + (nd.b.t === 'fn' ? ' ' : '');
      }
      case 'frac': {
        const a = plain(nd.a).trim(), b = plain(nd.b).trim();
        return (prev && prev.t === 'num' ? ' ' : '') + (needPar(a) ? '(' + a + ')' : a) + '/' + (needPar(b) ? '(' + b + ')' : b);
      }
      case 'sqrt': {
        const s = plain(nd.r).trim();
        return (nd.idx ? supText(nd.idx) : '') + '√' + (needPar(s) ? '(' + s + ')' : s);
      }
      case 'sys': return '{ ' + plain(nd.a).trim() + ';  ' + plain(nd.b).trim() + ' }';
    }
    return '';
  }

  /* ---------- текст с формулами ---------- */
  function split(text) {
    const parts = [];
    let buf = '', inM = false;
    for (let i = 0; i < text.length; i++) {
      const c = text[i];
      if (c === '\\' && text[i + 1] === '$') { buf += inM ? '\\$' : '$'; i++; continue; }
      if (c === '$') { parts.push({ m: inM, s: buf }); buf = ''; inM = !inM; continue; }
      buf += c;
    }
    parts.push({ m: inM, s: buf });
    return parts.filter(p => p.s !== '');
  }
  const toHTML = text => split(String(text == null ? '' : text))
    .map(p => (p.m ? '<span class="mm">' + html(parse(p.s)) + '</span>' : esc(p.s).replace(/\n/g, '<br>'))).join('');
  const toPlain = text => split(String(text == null ? '' : text))
    .map(p => (p.m ? plain(parse(p.s)).replace(/\s+/g, ' ').trim() : p.s)).join('');

  MS.fmt = { esc, html: toHTML, plain: toPlain };
  if (typeof module === 'object' && module.exports) module.exports = MS.fmt;
})(typeof window !== 'undefined' ? window : globalThis);
