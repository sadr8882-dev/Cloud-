/* Генераторы заданий по математике для 5–11 классов.
   Каждое задание — простой объект:
     { type: 'choice', q, options: [...], correct: <индекс>, explain }
     { type: 'input',  q, answer: '12.5', explain, hint? }
   Формулы в тексте — между $...$ (см. fmt.js). Числа подбираются так, чтобы ответы были «красивыми». */
(function (root) {
  'use strict';
  const MS = root.MS = root.MS || {};
  const T = String.raw;
  const M = s => '$' + s + '$';

  /* ---------- случайные числа (с зерном — чтобы вариант можно было повторить) ---------- */
  function rng(seed) {
    let a = (seed >>> 0) || 1;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  const newSeed = () => (Math.floor(Math.random() * 4294967295) >>> 0) || 7;
  const int = (r, a, b) => a + Math.floor(r() * (b - a + 1));
  const pick = (r, arr) => arr[Math.floor(r() * arr.length)];
  function shuffle(r, arr) {
    const x = arr.slice();
    for (let i = x.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); const t = x[i]; x[i] = x[j]; x[j] = t; }
    return x;
  }
  const nz = (r, a, b) => { let v; do v = int(r, a, b); while (v === 0); return v; };
  const sgn = r => (r() < 0.5 ? -1 : 1);

  /* ---------- числа и запись ---------- */
  function gcd(a, b) { a = Math.abs(a); b = Math.abs(b); while (b) { const t = a % b; a = b; b = t; } return a; }
  const lcm = (a, b) => (a / gcd(a, b)) * b;
  const clean = x => +(+x).toFixed(10);
  function num(x) {
    x = clean(x);
    const neg = x < 0;
    let [ip, fp] = String(Math.abs(x)).split('.');
    if (ip.length > 4) ip = ip.replace(/\B(?=(\d{3})+(?!\d))/g, '\\,');
    return (neg ? '-' : '') + ip + (fp ? ',' + fp : '');
  }
  const tnum = x => num(x).replace(/\\,/g, '\u00a0');   // число для обычного текста (вне формул)
  const ans = x => String(clean(x));
  const par = x => (x < 0 ? '(' + num(x) + ')' : num(x));
  function plural(n, one, few, many) {
    n = Math.abs(n) % 100;
    const d = n % 10;
    if (n > 10 && n < 20) return many;
    if (d > 1 && d < 5) return few;
    if (d === 1) return one;
    return many;
  }
  const pw = (v, e) => (e === 0 ? '1' : e === 1 ? v : `${v}^{${e}}`);
  const sum = a => a.reduce((s, v) => s + v, 0);

  // дроби
  function F(n, d) { if (d < 0) { n = -n; d = -d; } const g = gcd(n, d) || 1; return { n: n / g, d: d / g }; }
  function texF(f, mixed) {
    if (f.d === 1) return num(f.n);
    const neg = f.n < 0, a = Math.abs(f.n);
    if (mixed && a > f.d) return (neg ? '-' : '') + Math.floor(a / f.d) + T`\frac{` + (a % f.d) + '}{' + f.d + '}';
    return (neg ? '-' : '') + T`\frac{` + a + '}{' + f.d + '}';
  }
  const fracTail = (n, d) => { const t = texF(F(n, d), true); return t === T`\frac{${n}}{${d}}` ? '' : ' = ' + t; };

  // многочлен по коэффициентам (от старшей степени к свободному члену)
  function poly(cs, v) {
    v = v || 'x';
    const deg = cs.length - 1;
    let out = '';
    cs.forEach((c, i) => {
      if (!c) return;
      const p = deg - i, a = Math.abs(c);
      const t = p === 0 ? num(a) : (a === 1 ? '' : num(a)) + pw(v, p);
      out += out ? (c < 0 ? ' - ' : ' + ') + t : (c < 0 ? '-' : '') + t;
    });
    return out || '0';
  }
  // подстановка числа в многочлен: «3 · (-2)^{2} - 4 · (-2) + 5»
  function subst(cs, x) {
    const deg = cs.length - 1, parts = [];
    cs.forEach((c, i) => {
      if (!c) return;
      const p = deg - i, a = Math.abs(c);
      const body = p === 0 ? '' : p === 1 ? par(x) : `${par(x)}^{${p}}`;
      const t = body ? (a === 1 ? body : `${num(a)} \\cdot ${body}`) : num(a);
      parts.push((parts.length ? (c < 0 ? ' - ' : ' + ') : (c < 0 ? '-' : '')) + t);
    });
    return parts.join('') || '0';
  }

  /* ---------- сборка вопросов ---------- */
  function choice(r, correct, cands, show, o) {
    o = o || {};
    const total = o.n || 4, key = o.key || show;
    const seen = new Set([key(correct)]), out = [];
    const add = c => {
      if (out.length >= total - 1 || c === undefined || c === null) return;
      if (typeof c === 'number' && !isFinite(c)) return;
      const k = key(c);
      if (seen.has(k)) return;
      seen.add(k);
      out.push(c);
    };
    cands.forEach(add);
    for (let g = 0; out.length < total - 1 && o.fill && g < 300; g++) add(o.fill(r));
    const all = shuffle(r, [correct].concat(out));
    return { options: all.map(show), correct: all.indexOf(correct) };
  }
  const inp = (q, answer, explain, extra) => Object.assign({ type: 'input', q, answer: ans(answer), explain }, extra || {});
  function mc(r, q, correct, cands, show, explain, o) {
    o = o || {};
    const c = choice(r, correct, cands, show, o);
    return Object.assign({ type: 'choice', q, options: c.options, correct: c.correct, explain }, o.extra || {});
  }
  const fixed = (q, options, correct, explain, extra) => Object.assign({ type: 'choice', q, options, correct, explain }, extra || {});
  const showNum = x => M(num(x));
  const keyNum = x => String(clean(x));
  function numFill(v, steps) {
    steps = steps || [-3, -2, -1, 1, 2, 3, 5, -5, 10, -10];
    return r => {
      const d = pick(r, steps);
      const step = Number.isInteger(v) ? d : d / 10;
      let x = clean(v + step);
      if (v >= 0 && x < 0) x = clean(v - step);
      return x;
    };
  }
  const mcNum = (r, q, v, cands, explain, extra) => mc(r, q, v, cands, showNum, explain, { key: keyNum, fill: numFill(v), extra });
  const showF = mixed => f => M(texF(f, mixed));
  const keyF = f => String(clean(f.n / f.d));
  const showPt = p => M(`(${num(p[0])};\\; ${num(p[1])})`);
  const keyPt = p => p[0] + ',' + p[1];

  /* ---------- рисунки (SVG, цвет — от текста) ---------- */
  const SV = (w, h, body) => `<svg class="fig" viewBox="0 0 ${w} ${h}" aria-hidden="true">${body}</svg>`;
  const tx = (x, y, s, a) => `<text x="${x}" y="${y}" text-anchor="${a || 'middle'}">${String(s).replace(/[&<>"]/g, '')}</text>`;
  const figRect = (a, b) => SV(260, 150, `<rect class="sh" x="40" y="22" width="150" height="90" rx="2"/>${tx(115, 136, a)}${tx(198, 72, b, 'start')}`);
  const figTri = (A, B, C) => SV(260, 160,
    '<polygon class="sh" points="30,130 230,130 100,25"/>' +
    '<path class="ac" d="M56,130 A26,26 0 0 0 44.4,108.4"/><path class="ac" d="M204,130 A26,26 0 0 1 209.8,113.7"/>' +
    '<path class="ac" d="M87.8,43.3 A22,22 0 0 0 117.1,38.8"/>' +
    tx(18, 146, 'A') + tx(242, 146, 'B') + tx(100, 17, 'C') + tx(72, 116, A) + tx(183, 116, B) + tx(106, 68, C));
  const figRight = (a, b, c) => SV(260, 160,
    '<polygon class="sh" points="40,130 40,25 210,130"/><path d="M40,116 H54 V130"/>' +
    tx(32, 82, a, 'end') + tx(125, 151, b) + tx(138, 68, c, 'start'));
  const figCircle = (label, diam) => SV(240, 170,
    '<circle class="sh" cx="120" cy="85" r="66"/><circle class="dot" cx="120" cy="85" r="3.5"/>' +
    (diam ? '<line x1="54" y1="85" x2="186" y2="85"/>' : '<line x1="120" y1="85" x2="186" y2="85"/>') +
    tx(diam ? 120 : 153, 76, label));
  const figTriH = (base, h) => SV(260, 160,
    '<polygon class="sh" points="30,130 225,130 90,28"/><line class="dash" x1="90" y1="28" x2="90" y2="130"/><path d="M90,118 H102 V130"/>' +
    tx(128, 151, base) + tx(97, 88, h, 'start'));
  const figTrap = (a, b, h) => SV(260, 165,
    '<polygon class="sh" points="30,130 230,130 180,40 80,40"/><line class="dash" x1="80" y1="40" x2="80" y2="130"/><path d="M80,118 H92 V130"/>' +
    tx(130, 31, a) + tx(130, 152, b) + tx(87, 92, h, 'start'));
  const figPar = (a, h) => SV(260, 160,
    '<polygon class="sh" points="30,130 190,130 230,40 70,40"/><line class="dash" x1="70" y1="40" x2="70" y2="130"/><path d="M70,118 H82 V130"/>' +
    tx(110, 151, a) + tx(77, 92, h, 'start'));

  /* =================== ГЕНЕРАТОРЫ =================== */
  const G = {};
  const def = (id, title, topic, grades, make) => { G[id] = { id, title, topic, grades, make }; };

  /* ----- Арифметика ----- */
  def('arith.addsub', 'Сложение и вычитание многозначных чисел', 'Арифметика', [5, 5], r => {
    let a = int(r, 1200, 9900), b = int(r, 150, 4900);
    const plus = r() < 0.5;
    if (!plus && a < b) { const t = a; a = b; b = t; }
    const res = plus ? a + b : a - b, e = `${num(a)} ${plus ? '+' : '-'} ${num(b)}`;
    return inp(`Вычислите: ${M(e)}`, res, `${plus ? 'Складываем' : 'Вычитаем'} столбиком, начиная с единиц: ${M(e + ' = ' + num(res))}.`);
  });

  def('arith.muldiv', 'Умножение и деление', 'Арифметика', [5, 5], r => {
    if (r() < 0.5) {
      const a = int(r, 12, 99), b = r() < 0.6 ? int(r, 3, 9) : int(r, 11, 29), res = a * b;
      return inp(`Вычислите: ${M(T`${a} \cdot ${b}`)}`, res, M(T`${a} \cdot ${b} = ${num(res)}`) + '.');
    }
    const b = int(r, 3, 19), q = int(r, 12, 99), a = b * q;
    return inp(`Вычислите: ${M(`${num(a)} : ${b}`)}`, q, `${M(`${num(a)} : ${b} = ${q}`)}, так как ${M(T`${q} \cdot ${b} = ${num(a)}`)}.`);
  });

  def('arith.order', 'Порядок действий', 'Арифметика', [5, 6], r => {
    const t = int(r, 1, 5);
    let e, v, wrong = [], steps;
    if (t === 1) {
      const a = int(r, 2, 30), b = int(r, 2, 9), c = int(r, 2, 9);
      e = T`${a} + ${b} \cdot ${c}`; v = a + b * c; wrong = [(a + b) * c];
      steps = `Сначала умножение: ${M(T`${b} \cdot ${c} = ${b * c}`)}. Затем сложение: ${M(`${a} + ${b * c} = ${v}`)}.`;
    } else if (t === 2) {
      const b = int(r, 2, 9), c = int(r, 2, 9), a = int(r, b * c + 1, b * c + 40);
      e = T`${a} - ${b} \cdot ${c}`; v = a - b * c; wrong = [(a - b) * c];
      steps = `Сначала умножение: ${M(T`${b} \cdot ${c} = ${b * c}`)}. Затем вычитание: ${M(`${a} - ${b * c} = ${v}`)}.`;
    } else if (t === 3) {
      const a = int(r, 2, 15), b = int(r, 2, 15), c = int(r, 2, 6), d = int(r, 1, 20);
      e = T`(${a} + ${b}) \cdot ${c} - ${d}`; v = (a + b) * c - d; wrong = [a + b * c - d, (a + b) * c + d];
      steps = `Сначала действие в скобках: ${M(`${a} + ${b} = ${a + b}`)}. Затем умножение: ${M(T`${a + b} \cdot ${c} = ${(a + b) * c}`)}. Затем вычитание: ${M(`${(a + b) * c} - ${d} = ${v}`)}.`;
    } else if (t === 4) {
      const a = int(r, 3, 12), b = int(r, 3, 9), d = int(r, 2, 9), q = int(r, 2, 9), c = d * q;
      e = T`${a} \cdot ${b} - ${c} : ${d}`; v = a * b - q;
      const lr = (a * b - c) / d;
      if (Number.isInteger(lr) && lr >= 0) wrong.push(lr);
      steps = `Умножение и деление выполняются раньше вычитания: ${M(T`${a} \cdot ${b} = ${a * b}`)}, ${M(`${c} : ${d} = ${q}`)}. Затем ${M(`${a * b} - ${q} = ${v}`)}.`;
    } else {
      const c = int(r, 2, 9), q = int(r, 2, 9), b = int(r, 2, 30), a = b + c * q, d = int(r, 2, 20);
      e = `(${a} - ${b}) : ${c} + ${d}`; v = q + d;
      const w = (a - b) / (c + d);
      if (Number.isInteger(w)) wrong.push(w);
      steps = `Сначала скобки: ${M(`${a} - ${b} = ${a - b}`)}. Затем деление: ${M(`${a - b} : ${c} = ${q}`)}. Затем сложение: ${M(`${q} + ${d} = ${v}`)}.`;
    }
    return mcNum(r, `Найдите значение выражения: ${M(e)}`, v, wrong, steps);
  });

  def('arith.divis', 'Признаки делимости', 'Арифметика', [5, 6], r => {
    const k = pick(r, [2, 3, 4, 5, 6, 9, 10]);
    const n = k * int(r, Math.ceil(100 / k), Math.floor(999 / k));
    const cands = [];
    for (let g = 0; cands.length < 12 && g < 500; g++) { const x = int(r, 100, 999); if (x % k) cands.push(x); }
    const ds = String(n).split('').map(Number), s = sum(ds);
    const why = {
      2: `Число делится на 2, если его последняя цифра чётная. У числа ${M(n)} последняя цифра ${M(n % 10)}.`,
      5: `Число делится на 5, если оно оканчивается на 0 или 5. Число ${M(n)} оканчивается на ${M(n % 10)}.`,
      10: `Число делится на 10, если оно оканчивается нулём: ${M(n)}.`,
      3: `Сумма цифр числа ${M(n)}: ${M(ds.join(' + ') + ' = ' + s)} — делится на 3.`,
      9: `Сумма цифр числа ${M(n)}: ${M(ds.join(' + ') + ' = ' + s)} — делится на 9.`,
      4: `Число делится на 4, если число из двух его последних цифр делится на 4: у ${M(n)} это ${M(n % 100)}.`,
      6: `Число делится на 6, если оно чётное и сумма его цифр делится на 3: ${M(ds.join(' + ') + ' = ' + s)}.`
    }[k];
    return mc(r, `Какое из чисел делится на ${M(k)} без остатка?`, n, cands, x => M(x), why, { key: String });
  });

  def('arith.gcd', 'НОД и НОК', 'Арифметика', [5, 6], r => {
    if (r() < 0.5) {
      const g = int(r, 2, 15);
      let x, y;
      do { x = int(r, 2, 12); y = int(r, 2, 12); } while (x === y || gcd(x, y) !== 1);
      const a = g * x, b = g * y;
      return inp(`Найдите наибольший общий делитель (НОД) чисел ${M(a)} и ${M(b)}.`, g,
        `${M(T`${a} = ${g} \cdot ${x}`)}, ${M(T`${b} = ${g} \cdot ${y}`)}. Числа ${M(x)} и ${M(y)} взаимно простые, поэтому НОД равен ${M(g)}.`);
    }
    let a, b, L;
    do { a = int(r, 4, 30); b = int(r, 4, 30); L = lcm(a, b); } while (a === b || L > 360 || (L === Math.max(a, b) && r() < 0.7));
    const g = gcd(a, b);
    return inp(`Найдите наименьшее общее кратное (НОК) чисел ${M(a)} и ${M(b)}.`, L,
      `НОК ${M(T`= \frac{${a} \cdot ${b}}{\text{НОД}} = \frac{${a * b}}{${g}} = ${L}`)}.`);
  });

  def('arith.eq', 'Простые уравнения', 'Уравнения', [5, 5], r => {
    const t = int(r, 1, 6);
    let e, x, why;
    if (t === 1) { const a = int(r, 5, 90); x = int(r, 2, 60); e = `x + ${a} = ${x + a}`; why = `Неизвестное слагаемое: из суммы вычитаем известное слагаемое. ${M(`x = ${x + a} - ${a} = ${x}`)}.`; }
    else if (t === 2) { const a = int(r, 3, 50), b = int(r, 2, 60); x = a + b; e = `x - ${a} = ${b}`; why = `Неизвестное уменьшаемое: к разности прибавляем вычитаемое. ${M(`x = ${b} + ${a} = ${x}`)}.`; }
    else if (t === 3) { x = int(r, 2, 40); const b = int(r, 2, 40), a = x + b; e = `${a} - x = ${b}`; why = `Неизвестное вычитаемое: из уменьшаемого вычитаем разность. ${M(`x = ${a} - ${b} = ${x}`)}.`; }
    else if (t === 4) { const a = int(r, 2, 12); x = int(r, 2, 20); e = T`${a} \cdot x = ${a * x}`; why = `Неизвестный множитель: произведение делим на известный множитель. ${M(`x = ${a * x} : ${a} = ${x}`)}.`; }
    else if (t === 5) { const a = int(r, 2, 9), b = int(r, 2, 15); x = a * b; e = `x : ${a} = ${b}`; why = `Неизвестное делимое: частное умножаем на делитель. ${M(T`x = ${b} \cdot ${a} = ${x}`)}.`; }
    else { x = int(r, 2, 9); const b = int(r, 2, 12), a = x * b; e = `${a} : x = ${b}`; why = `Неизвестный делитель: делимое делим на частное. ${M(`x = ${a} : ${b} = ${x}`)}.`; }
    return inp(`Решите уравнение: ${M(e)}`, x, why);
  });

  def('arith.round', 'Округление чисел', 'Арифметика', [5, 5], r => {
    const n = int(r, 1001, 99999);
    const p = pick(r, [[10, 'десятков'], [100, 'сотен'], [1000, 'тысяч']]);
    const res = Math.round(n / p[0]) * p[0], d = Math.floor(n / (p[0] / 10)) % 10;
    return inp(`Округлите число ${M(num(n))} до ${p[1]}.`, res,
      `Смотрим на цифру следующего (младшего) разряда — это ${M(d)}. ${d >= 5 ? 'Она не меньше 5, поэтому округляем с избытком' : 'Она меньше 5, поэтому округляем с недостатком'}: ${M(T`${num(n)} \approx ${num(res)}`)}.`);
  });

  /* ----- Обыкновенные дроби ----- */
  def('frac.simplify', 'Сокращение дробей', 'Дроби', [5, 6], r => {
    let x, y;
    do { x = int(r, 1, 9); y = int(r, 2, 12); } while (x >= y || gcd(x, y) !== 1);
    const k = int(r, 2, 12), n = x * k, d = y * k;
    return mc(r, `Сократите дробь ${M(T`\frac{${n}}{${d}}`)}.`, F(x, y), [F(y, x), F(x + 1, y), F(x, y + 1), F(x, y - 1 || 1), F(x + 1, y + 1)], showF(false),
      `НОД ${M(`(${n}; ${d}) = ${k}`)}. Делим числитель и знаменатель на ${M(k)}: ${M(T`\frac{${n}}{${d}} = \frac{${x}}{${y}}`)}.`, { key: keyF });
  });

  def('frac.addsub', 'Сложение и вычитание дробей', 'Дроби', [5, 6], r => {
    let a, b, c, d;
    do { b = int(r, 2, 12); d = int(r, 2, 12); a = int(r, 1, b - 1); c = int(r, 1, d - 1); }
    while (b === d || lcm(b, d) > 60 || gcd(a, b) !== 1 || gcd(c, d) !== 1);
    const plus = r() < 0.55;
    if (!plus && a * d < c * b) { [a, b, c, d] = [c, d, a, b]; }
    const L = lcm(b, d), ka = L / b, kc = L / d, top = plus ? a * ka + c * kc : a * ka - c * kc, op = plus ? '+' : '-';
    const cands = [F(plus ? a + c : Math.abs(a - c), plus ? b + d : Math.abs(b - d)), F(plus ? a * ka - c * kc : a * ka + c * kc, L), F(top + 1, L), F(Math.max(1, top - 1), L), F(a * c, b * d)];
    return mc(r, `Вычислите: ${M(T`\frac{${a}}{${b}} ${op} \frac{${c}}{${d}}`)}`, F(top, L), cands, showF(true),
      `Общий знаменатель — НОК ${M(`(${b}; ${d}) = ${L}`)}: ${M(T`\frac{${a}}{${b}} ${op} \frac{${c}}{${d}} = \frac{${a * ka}}{${L}} ${op} \frac{${c * kc}}{${L}} = \frac{${top}}{${L}}${fracTail(top, L)}`)}.`, { key: keyF });
  });

  def('frac.muldiv', 'Умножение и деление дробей', 'Дроби', [6, 6], r => {
    let a, b, c, d;
    do { a = int(r, 1, 9); b = int(r, 2, 10); c = int(r, 1, 9); d = int(r, 2, 10); } while (a >= b || c >= d || gcd(a, b) !== 1 || gcd(c, d) !== 1);
    if (r() < 0.5) {
      return mc(r, `Вычислите: ${M(T`\frac{${a}}{${b}} \cdot \frac{${c}}{${d}}`)}`, F(a * c, b * d), [F(a * d, b * c), F(a + c, b + d), F(a * c, b + d), F(a * c + 1, b * d)], showF(true),
        `Числитель умножаем на числитель, знаменатель — на знаменатель: ${M(T`\frac{${a} \cdot ${c}}{${b} \cdot ${d}} = \frac{${a * c}}{${b * d}}${fracTail(a * c, b * d)}`)}.`, { key: keyF });
    }
    return mc(r, `Вычислите: ${M(T`\frac{${a}}{${b}} : \frac{${c}}{${d}}`)}`, F(a * d, b * c), [F(a * c, b * d), F(b * c, a * d), F(a + d, b + c), F(a * d + 1, b * c)], showF(true),
      `Деление на дробь заменяем умножением на обратную дробь: ${M(T`\frac{${a}}{${b}} \cdot \frac{${d}}{${c}} = \frac{${a * d}}{${b * c}}${fracTail(a * d, b * c)}`)}.`, { key: keyF });
  });

  def('frac.compare', 'Сравнение дробей', 'Дроби', [5, 6], r => {
    let a, b, c, d;
    if (r() < 0.12) {
      do { a = int(r, 1, 8); b = int(r, 2, 9); } while (a >= b || gcd(a, b) !== 1);
      const k = int(r, 2, 5); c = a * k; d = b * k;
    } else {
      do { a = int(r, 1, 11); b = int(r, 2, 12); c = int(r, 1, 11); d = int(r, 2, 12); } while (a >= b || c >= d || b === d || a * d === c * b);
    }
    const s = a * d > c * b ? '>' : a * d < c * b ? '<' : '=', opts = ['>', '<', '='];
    return fixed(`Сравните дроби ${M(T`\frac{${a}}{${b}}`)} и ${M(T`\frac{${c}}{${d}}`)}. Какой знак нужно поставить между ними?`, opts.map(M), opts.indexOf(s),
      `Приведём дроби к общему знаменателю ${M(b * d)}: ${M(T`\frac{${a}}{${b}} = \frac{${a * d}}{${b * d}}`)}, ${M(T`\frac{${c}}{${d}} = \frac{${c * b}}{${b * d}}`)}. Сравниваем числители: ${M(`${a * d} ${s} ${c * b}`)}.`);
  });

  def('frac.mixed', 'Смешанные числа', 'Дроби', [5, 6], r => {
    const w = int(r, 1, 9);
    let n, d;
    do { d = int(r, 2, 12); n = int(r, 1, d - 1); } while (gcd(n, d) !== 1);
    const top = w * d + n;
    const showMx = o => M(T`${o.w}\frac{${o.n}}{${o.d}}`), showIm = o => M(T`\frac{${o.n}}{${o.d}}`);
    if (r() < 0.5) {
      return mc(r, `Запишите смешанное число ${M(T`${w}\frac{${n}}{${d}}`)} в виде неправильной дроби.`, { n: top, d },
        [{ n: w + n, d }, { n: w * n + d, d }, { n: top + d, d }, { n: w * d - n, d }, { n: top, d: d + 1 }], showIm,
        `${M(T`${w}\frac{${n}}{${d}} = \frac{${w} \cdot ${d} + ${n}}{${d}} = \frac{${top}}{${d}}`)}.`, { key: o => String(clean(o.n / o.d)) });
    }
    const cands = [{ w, n: d - n, d }, { w: w + 1, n, d }, { w: Math.max(1, w - 1), n, d }];
    if (w < d && w !== n) cands.push({ w: n, n: w, d });
    return mc(r, `Выделите целую часть из дроби ${M(T`\frac{${top}}{${d}}`)}.`, { w, n, d }, cands, showMx,
      `${M(`${top} : ${d} = ${w}`)} (остаток ${M(n)}), поэтому ${M(T`\frac{${top}}{${d}} = ${w}\frac{${n}}{${d}}`)}.`, { key: o => String(clean(o.w + o.n / o.d)) });
  });

  def('frac.ofnum', 'Дробь от числа и число по его дроби', 'Дроби', [5, 6], r => {
    let a, b;
    do { a = int(r, 1, 9); b = int(r, 2, 12); } while (a >= b || gcd(a, b) !== 1);
    const k = int(r, 2, 15);
    if (r() < 0.5) {
      const N = b * k, res = a * k;
      return inp(`Найдите ${M(T`\frac{${a}}{${b}}`)} от числа ${M(N)}.`, res, `Делим на знаменатель и умножаем на числитель: ${M(T`${N} : ${b} \cdot ${a} = ${k} \cdot ${a} = ${res}`)}.`);
    }
    const P = a * k, N = b * k;
    return inp(`Найдите число, ${M(T`\frac{${a}}{${b}}`)} которого равны ${M(P)}.`, N, `Делим на числитель и умножаем на знаменатель: ${M(T`${P} : ${a} \cdot ${b} = ${k} \cdot ${b} = ${N}`)}.`);
  });

  /* ----- Десятичные дроби ----- */
  def('dec.addsub', 'Сложение и вычитание десятичных дробей', 'Десятичные дроби', [5, 6], r => {
    const mk = () => { const s = pick(r, [10, 100]); return int(r, 11, s === 10 ? 999 : 9999) * (100 / s); };
    let a = mk(), b = mk();
    const plus = r() < 0.5;
    if (!plus && a < b) { const t = a; a = b; b = t; }
    const res = plus ? a + b : a - b, e = `${num(a / 100)} ${plus ? '+' : '-'} ${num(b / 100)}`;
    return inp(`Вычислите: ${M(e)}`, res / 100, `Записываем числа так, чтобы запятая стояла под запятой, и действуем поразрядно: ${M(e + ' = ' + num(res / 100))}.`);
  });

  def('dec.mul', 'Умножение десятичных дробей', 'Десятичные дроби', [5, 6], r => {
    const t = int(r, 1, 3);
    let x, y, sx, sy;
    if (t === 1) { x = int(r, 11, 99); sx = 10; y = int(r, 2, 9); sy = 1; }
    else if (t === 2) { x = int(r, 11, 99); sx = 10; y = int(r, 2, 9); sy = 10; }
    else { x = int(r, 101, 999); sx = 100; y = int(r, 2, 9); sy = 1; }
    if (x % 10 === 0) x += 1;
    const p = x * y, S = sx * sy, k = Math.round(Math.log10(S)), a = x / sx, b = y / sy, res = p / S;
    return inp(`Вычислите: ${M(T`${num(a)} \cdot ${num(b)}`)}`, res,
      `Умножаем, не обращая внимания на запятые: ${M(T`${x} \cdot ${y} = ${p}`)}. В множителях вместе ${k} ${plural(k, 'знак', 'знака', 'знаков')} после запятой — отделяем столько же: ${M(T`${num(a)} \cdot ${num(b)} = ${num(res)}`)}.`);
  });

  def('dec.div', 'Деление десятичных дробей', 'Десятичные дроби', [5, 6], r => {
    if (r() < 0.5) {
      let bS;
      do { bS = int(r, 2, 95); } while (bS % 10 === 0);
      const q = int(r, 2, 40), aS = q * bS;
      return inp(`Вычислите: ${M(`${num(aS / 10)} : ${num(bS / 10)}`)}`, q,
        `Перенесём запятую в делимом и делителе на один знак вправо (умножим оба числа на 10): ${M(`${num(aS)} : ${num(bS)} = ${q}`)}.`);
    }
    const b = int(r, 2, 9);
    let qS;
    do { qS = int(r, 11, 99); } while (qS % 10 === 0);
    const aS = qS * b;
    return inp(`Вычислите: ${M(`${num(aS / 10)} : ${b}`)}`, qS / 10,
      `Делим, как натуральные числа (${M(`${aS} : ${b} = ${qS}`)}), и ставим запятую в частном, когда закончится деление целой части: ${M(`${num(aS / 10)} : ${b} = ${num(qS / 10)}`)}.`);
  });

  def('dec.frac', 'Обыкновенная дробь → десятичная', 'Десятичные дроби', [5, 6], r => {
    const d = pick(r, [2, 4, 5, 8, 20, 25, 50]);
    let n;
    do { n = int(r, 1, d - 1); } while (gcd(n, d) !== 1);
    let p = 10;
    while (p % d) p *= 10;
    const k = p / d, top = n * k, v = top / p;
    return mcNum(r, `Запишите дробь ${M(T`\frac{${n}}{${d}}`)} в виде десятичной дроби.`, v,
      [parseFloat(n + '.' + d), clean(v * 10), clean(v / 10), clean(v + 0.1)],
      `Домножим числитель и знаменатель на ${M(k)}: ${M(T`\frac{${n}}{${d}} = \frac{${top}}{${p}} = ${num(v)}`)}.`);
  });

  def('dec.round', 'Округление десятичных дробей', 'Десятичные дроби', [5, 6], r => {
    const pl = pick(r, [[0, 'единиц'], [1, 'десятых'], [2, 'сотых']]);
    let X;
    do { X = int(r, 1001, 99999); } while (X % 10 === 0);
    const unit = 10 ** (3 - pl[0]), res = Math.round(X / unit) * unit / 1000, d = Math.floor(X / (unit / 10)) % 10;
    return inp(`Округлите число ${M(num(X / 1000))} до ${pl[1]}.`, res,
      `Смотрим на следующую цифру после разряда ${pl[1]} — это ${M(d)}. ${d >= 5 ? 'Округляем с избытком' : 'Округляем с недостатком'}: ${M(T`${num(X / 1000)} \approx ${num(res)}`)}.`);
  });

  /* ----- Проценты ----- */
  const PCT = [5, 10, 15, 20, 25, 30, 40, 50, 60, 75, 80];
  const pctBase = (r, p, lo, hi) => { const step = 100 / gcd(p, 100); return step * int(r, Math.ceil(lo / step), Math.floor(hi / step)); };

  def('pct.of', 'Процент от числа', 'Проценты', [6, 7], r => {
    const p = pick(r, PCT.concat([120, 150]));
    const ctx = p > 100 ? 0 : int(r, 0, 3);
    const rng0 = [[20, 2000], [200, 1500], [20, 900], [100, 900]][ctx];
    const N = pctBase(r, p, rng0[0], rng0[1]), res = (p * N) / 100;
    const q = [
      `Найдите ${M(p + '%')} от числа ${M(num(N))}.`,
      `В школе ${tnum(N)} ${plural(N, 'ученик', 'ученика', 'учеников')}, ${p}% из них занимаются в спортивных секциях. Сколько учеников занимаются спортом?`,
      `Площадь поля ${tnum(N)} га. Пшеницей засеяли ${p}% поля. Сколько гектаров засеяли пшеницей?`,
      `В книге ${N} ${plural(N, 'страница', 'страницы', 'страниц')}. Ученик прочитал ${p}% книги. Сколько страниц он прочитал?`
    ][ctx];
    return inp(q, res, `${M(`${p}% = ${num(p / 100)}`)}, поэтому ${M(T`${num(N)} \cdot ${num(p / 100)} = ${num(res)}`)}.`);
  });

  def('pct.whole', 'Число по его проценту', 'Проценты', [6, 7], r => {
    const p = pick(r, PCT), N = pctBase(r, p, 20, 2000), A = (p * N) / 100;
    return inp(`${p}% некоторого числа равны ${M(num(A))}. Найдите это число.`, N,
      `${M(T`${num(A)} : ${p} \cdot 100 = ${num(N)}`)} (или ${M(`${num(A)} : ${num(p / 100)} = ${num(N)}`)}).`);
  });

  def('pct.change', 'Увеличение и уменьшение на процент', 'Проценты', [6, 7], r => {
    const up = r() < 0.5, p = pick(r, [5, 10, 15, 20, 25, 30, 40, 50]), ctx = int(r, 0, 2);
    const N = pctBase(r, p, [200, 2000, 500][ctx], [2000, 60000, 9000][ctx]), k = (100 + (up ? p : -p)) / 100, res = N * k;
    const q = [
      `В январе магазин продал ${tnum(N)} ${plural(N, 'телефон', 'телефона', 'телефонов')}, а в феврале — на ${p}% ${up ? 'больше' : 'меньше'}. Сколько телефонов магазин продал в феврале?`,
      `В городе жили ${tnum(N)} ${plural(N, 'человек', 'человека', 'человек')}. За год население ${up ? 'увеличилось' : 'уменьшилось'} на ${p}%. Сколько человек стало жить в городе?`,
      `В библиотеке было ${tnum(N)} ${plural(N, 'книга', 'книги', 'книг')}. За год число книг ${up ? 'увеличилось' : 'уменьшилось'} на ${p}%. Сколько книг стало в библиотеке?`
    ][ctx];
    return inp(q, res, `${up ? 'Увеличить' : 'Уменьшить'} на ${p}% — значит умножить на ${M(num(k))}: ${M(T`${num(N)} \cdot ${num(k)} = ${num(res)}`)}.`);
  });

  def('pct.ratio', 'Сколько процентов составляет число', 'Проценты', [6, 7], r => {
    const B = pick(r, [20, 25, 40, 50, 80, 120, 200, 250, 400, 500, 800]), step = 100 / gcd(B, 100), ps = [];
    for (let p = step; p < 100; p += step) ps.push(p);
    const p = pick(r, ps), A = (p * B) / 100;
    return inp(`Сколько процентов составляет число ${M(A)} от числа ${M(B)}?`, p, `${M(T`\frac{${A}}{${B}} \cdot 100% = ${p}%`)}.`, { hint: 'Знак % писать не обязательно' });
  });

  /* ----- Отношения и пропорции ----- */
  def('prop.solve', 'Решение пропорций', 'Пропорции', [6, 6], r => {
    let a, b, c, x;
    do { a = int(r, 2, 30); b = int(r, 2, 30); c = int(r, 2, 30); x = (a * b) / c; } while (!Number.isInteger(x) || c === b || c === a || x > 200);
    if (r() < 0.5) {
      return inp(`Решите пропорцию: ${M(T`\frac{x}{${a}} = \frac{${b}}{${c}}`)}`, x,
        `По основному свойству пропорции: ${M(T`x \cdot ${c} = ${a} \cdot ${b}`)}, откуда ${M(T`x = \frac{${a * b}}{${c}} = ${x}`)}.`);
    }
    return inp(`Решите пропорцию: ${M(T`\frac{${a}}{x} = \frac{${c}}{${b}}`)}`, x,
      `По основному свойству пропорции: ${M(T`${c} \cdot x = ${a} \cdot ${b}`)}, откуда ${M(T`x = \frac{${a * b}}{${c}} = ${x}`)}.`);
  });

  def('prop.word', 'Задачи на пропорциональность', 'Пропорции', [6, 6], r => {
    const t = int(r, 1, 3);
    if (t === 1) {
      const v = int(r, 8, 18) * 5, t1 = int(r, 2, 6);
      let t2;
      do { t2 = int(r, 2, 9); } while (t2 === t1);
      return inp(`За ${t1} ч автомобиль проехал ${v * t1} км. Сколько километров он проедет за ${t2} ч, если будет ехать с той же скоростью?`, v * t2,
        `Скорость: ${M(`${v * t1} : ${t1} = ${v}`)} км/ч. За ${t2} ч: ${M(T`${v} \cdot ${t2} = ${v * t2}`)} км.`);
    }
    if (t === 2) {
      const per = int(r, 3, 30) * 10, n1 = int(r, 2, 5);
      let n2;
      do { n2 = int(r, 2, 9); } while (n2 === n1);
      return inp(`Для ${n1} порций компота нужно ${per * n1} г ягод. Сколько граммов ягод нужно для ${n2} порций?`, per * n2,
        `На одну порцию: ${M(`${per * n1} : ${n1} = ${per}`)} г. На ${n2} порций: ${M(T`${per} \cdot ${n2} = ${per * n2}`)} г.`);
    }
    let w1, d1, w2, total;
    do { w1 = int(r, 2, 8); d1 = int(r, 3, 24); w2 = int(r, 2, 12); total = w1 * d1; } while (w2 === w1 || total % w2 !== 0);
    const d2 = total / w2;
    return inp(`${w1} ${plural(w1, 'рабочий выполняет', 'рабочих выполняют', 'рабочих выполняют')} работу за ${d1} ${plural(d1, 'день', 'дня', 'дней')}. За сколько дней выполнят эту же работу ${w2} ${plural(w2, 'рабочий', 'рабочих', 'рабочих')}, если все работают одинаково?`, d2,
      `Это обратная пропорциональность: во сколько раз больше рабочих, во столько раз меньше дней. Вся работа — ${M(T`${w1} \cdot ${d1} = ${total}`)} «человеко-дней», поэтому ${M(`${total} : ${w2} = ${d2}`)}.`);
  });

  def('prop.scale', 'Масштаб', 'Пропорции', [6, 6], r => {
    const m = pick(r, [100000, 200000, 250000, 500000, 1000000, 2000000, 5000000]), d = int(r, 2, 15), k = m / 100000, km = d * k;
    return inp(`Масштаб карты ${M(`1 : ${num(m)}`)}. Расстояние между городами на карте ${d} см. Каково расстояние между ними на местности (в километрах)?`, km,
      `1 см на карте — это ${M(num(m))} см ${'='} ${num(k)} км на местности. Значит, ${M(T`${d} \cdot ${num(k)} = ${num(km)}`)} км.`);
  });

  /* ----- Отрицательные числа ----- */
  def('neg.ops', 'Действия с отрицательными числами', 'Отрицательные числа', [6, 6], r => {
    const op = pick(r, ['+', '-', '*', ':']);
    let a = nz(r, -20, 20), b = nz(r, -20, 20), res, e, rule;
    if (a > 0 && b > 0) a = -a;
    if (op === '+') {
      res = a + b; e = `${num(a)} + ${par(b)}`;
      rule = (a < 0) === (b < 0) ? 'Знаки одинаковые: складываем модули и ставим общий знак.' : 'Знаки разные: из большего модуля вычитаем меньший и ставим знак числа с большим модулем.';
    } else if (op === '-') {
      res = a - b; e = `${num(a)} - ${par(b)}`;
      rule = `Вычитание заменяем сложением с противоположным числом: ${M(`${num(a)} - ${par(b)} = ${num(a)} + ${par(-b)}`)}.`;
    } else if (op === '*') {
      a = nz(r, -12, 12); b = nz(r, -12, 12);
      if (a > 0 && b > 0) b = -b;
      res = a * b; e = T`${num(a)} \cdot ${par(b)}`;
      rule = res > 0 ? 'Произведение двух отрицательных чисел положительно.' : 'Произведение чисел с разными знаками отрицательно.';
    } else {
      b = nz(r, -12, 12);
      const q = nz(r, -12, 12);
      a = b * q;
      if (a > 0 && b > 0) a = -a;
      res = a / b; e = `${num(a)} : ${par(b)}`;
      rule = res > 0 ? 'Частное чисел с одинаковыми знаками положительно.' : 'Частное чисел с разными знаками отрицательно.';
    }
    return inp(`Вычислите: ${M(e)}`, res, `${rule} ${M(`${e} = ${num(res)}`)}.`);
  });

  def('neg.expr', 'Выражения с модулем и отрицательными числами', 'Отрицательные числа', [6, 6], r => {
    const t = int(r, 1, 3);
    if (t === 1) {
      const a = -int(r, 2, 20), b = nz(r, -20, 20), plus = r() < 0.5, res = plus ? Math.abs(a) + Math.abs(b) : Math.abs(a) - Math.abs(b);
      const e = `|${num(a)}| ${plus ? '+' : '-'} |${num(b)}|`;
      return inp(`Вычислите: ${M(e)}`, res, `Модуль числа — расстояние от нуля, он не бывает отрицательным: ${M(`|${num(a)}| = ${Math.abs(a)}`)}, ${M(`|${num(b)}| = ${Math.abs(b)}`)}. ${M(`${Math.abs(a)} ${plus ? '+' : '-'} ${Math.abs(b)} = ${num(res)}`)}.`);
    }
    if (t === 2) {
      const a = -int(r, 2, 12), b = nz(r, -9, 9), res = Math.abs(a) * b;
      return inp(`Вычислите: ${M(T`|${num(a)}| \cdot ${par(b)}`)}`, res, `${M(`|${num(a)}| = ${Math.abs(a)}`)}, затем ${M(T`${Math.abs(a)} \cdot ${par(b)} = ${num(res)}`)}.`);
    }
    const a = -int(r, 2, 25), b = int(r, 2, 25), c = -int(r, 2, 25), res = a - b - c;
    return inp(`Вычислите: ${M(`${num(a)} - ${b} - ${par(c)}`)}`, res,
      `Вычитание отрицательного числа — это сложение: ${M(`${num(a)} - ${b} - ${par(c)} = ${num(a)} - ${b} + ${-c}`)}. Считаем слева направо: ${M(`${num(a)} - ${b} = ${a - b}`)}, ${M(`${a - b} + ${-c} = ${num(res)}`)}.`);
  });

  /* ----- Уравнения ----- */
  def('lin.basic', 'Линейные уравнения ax + b = c', 'Уравнения', [6, 7], r => {
    let a;
    do { a = nz(r, -9, 9); } while (Math.abs(a) < 2);
    const x = int(r, -10, 10), b = nz(r, -20, 20), c = a * x + b;
    return inp(`Решите уравнение: ${M(`${poly([a, b])} = ${num(c)}`)}`, x,
      `Переносим ${M(num(b))} в правую часть с противоположным знаком: ${M(`${poly([a, 0])} = ${num(c)} ${b < 0 ? '+' : '-'} ${Math.abs(b)}`)}, то есть ${M(`${poly([a, 0])} = ${num(c - b)}`)}. Делим обе части на ${M(num(a))}: ${M(`x = ${x}`)}.`);
  });

  def('lin.both', 'Уравнения с переменной в обеих частях', 'Уравнения', [6, 7], r => {
    let a, c;
    do { a = nz(r, -9, 9); c = nz(r, -9, 9); } while (a === c);
    const x = int(r, -10, 10), b = nz(r, -20, 20), d = (a - c) * x + b;
    return inp(`Решите уравнение: ${M(`${poly([a, b])} = ${poly([c, d])}`)}`, x,
      `Слагаемые с ${M('x')} переносим влево, числа — вправо (меняя знак): ${M(`${poly([a, 0])} ${c < 0 ? '+' : '-'} ${poly([Math.abs(c), 0])} = ${num(d)} ${b < 0 ? '+' : '-'} ${Math.abs(b)}`)}. Получаем ${M(`${poly([a - c, 0])} = ${num(d - b)}`)}, откуда ${M(`x = ${x}`)}.`);
  });

  def('lin.brackets', 'Уравнения со скобками', 'Уравнения', [6, 7], r => {
    const a = pick(r, [2, 3, 4, 5, 6, -2, -3, -4]), x = int(r, -9, 9), b = nz(r, -9, 9), c = a * (x + b);
    const inside = `x ${b < 0 ? '-' : '+'} ${Math.abs(b)}`;
    return inp(`Решите уравнение: ${M(`${a}(${inside}) = ${num(c)}`)}`, x,
      `Разделим обе части на ${M(num(a))}: ${M(`${inside} = ${num(c / a)}`)}, откуда ${M(`x = ${num(c / a)} ${b < 0 ? '+' : '-'} ${Math.abs(b)} = ${x}`)}.`);
  });

  def('lin.word', 'Текстовые задачи на уравнения', 'Уравнения', [6, 7], r => {
    const t = int(r, 1, 4);
    if (t === 1) {
      const x = int(r, 2, 30), a = int(r, 2, 9), b = int(r, 1, 50), c = a * x + b;
      return inp(`Задумали число, умножили его на ${a} и прибавили ${b} — получилось ${c}. Какое число задумали?`, x,
        `Пусть задумали ${M('x')}. Тогда ${M(`${a}x + ${b} = ${c}`)}, ${M(`${a}x = ${c - b}`)}, ${M(`x = ${x}`)}.`);
    }
    if (t === 2) {
      const n = int(r, 5, 100), S = 3 * n + 3;
      return inp(`Сумма трёх последовательных натуральных чисел равна ${S}. Найдите наименьшее из них.`, n,
        `${M(`n + (n + 1) + (n + 2) = ${S}`)}, ${M(`3n + 3 = ${S}`)}, ${M(`3n = ${S - 3}`)}, ${M(`n = ${n}`)}.`);
    }
    if (t === 3) {
      const s = int(r, 20, 30), k = int(r, 1, 5), N = 2 * s + k;
      return inp(`В двух классах вместе ${N} ${plural(N, 'ученик', 'ученика', 'учеников')}, причём в одном на ${k} ${plural(k, 'ученик', 'ученика', 'учеников')} больше, чем в другом. Сколько учеников в меньшем классе?`, s,
        `Пусть в меньшем классе ${M('x')} учеников. Тогда ${M(`x + (x + ${k}) = ${N}`)}, ${M(`2x = ${N - k}`)}, ${M(`x = ${s}`)}.`);
    }
    const w = int(r, 3, 20), k = int(r, 1, 10), P = 2 * (2 * w + k);
    return inp(`Периметр прямоугольника ${P} см, а длина на ${k} см больше ширины. Найдите ширину прямоугольника (в см).`, w,
      `Пусть ширина ${M('x')} см, тогда длина ${M(`x + ${k}`)}. ${M(`2(x + x + ${k}) = ${P}`)}, ${M(`2x + ${k} = ${P / 2}`)}, ${M(`x = ${w}`)}.`);
  });

  def('sys.solve', 'Системы линейных уравнений', 'Уравнения', [7, 8], r => {
    let x, y;
    do { x = int(r, -6, 6); y = int(r, -6, 6); } while (x === y && r() < 0.85);
    let a1, b1, a2, b2;
    const simple = r() < 0.4;
    if (simple) { a1 = 1; b1 = 1; a2 = 1; b2 = -1; }
    else { do { a1 = nz(r, -5, 5); b1 = nz(r, -5, 5); a2 = nz(r, -5, 5); b2 = nz(r, -5, 5); } while (a1 * b2 - a2 * b1 === 0); }
    const c1 = a1 * x + b1 * y, c2 = a2 * x + b2 * y;
    const eq = (a, b, c) => `${poly([a, 0], 'x')} ${b < 0 ? '-' : '+'} ${poly([Math.abs(b), 0], 'y')} = ${num(c)}`;
    const why = simple
      ? `Сложим уравнения: ${M(`2x = ${c1 + c2}`)}, ${M(`x = ${x}`)}. Тогда ${M(`y = ${c1} - ${par(x)} = ${y}`)}.`
      : `Умножим первое уравнение на ${M(par(a2))}, второе — на ${M(par(a1))} и вычтем: ${M(`${poly([b1 * a2 - b2 * a1, 0], 'y')} = ${num(c1 * a2 - c2 * a1)}`)}, ${M(`y = ${y}`)}. Из первого уравнения: ${M(`${poly([a1, 0])} = ${num(c1)} - ${par(b1 * y)} = ${num(c1 - b1 * y)}`)}, ${M(`x = ${x}`)}.`;
    return mc(r, `Решите систему уравнений: ${M(T`\sys{${eq(a1, b1, c1)}}{${eq(a2, b2, c2)}}`)}`, [x, y],
      [[y, x], [-x, -y], [x, -y], [-x, y], [x + 1, y - 1], [x, y + 2]], showPt, why, { key: keyPt });
  });

  /* ----- Выражения ----- */
  def('pow.value', 'Вычисление степеней', 'Выражения', [7, 7], r => {
    const t = int(r, 1, 3);
    if (t === 1) {
      const a = pick(r, [2, 3, 4, 5, -2, -3]), n = Math.abs(a) === 2 ? int(r, 2, 7) : int(r, 2, 4), res = a ** n;
      return inp(`Вычислите: ${M(`${par(a)}^{${n}}`)}`, res,
        M(`${par(a)}^{${n}} = ${Array(n).fill(par(a)).join(' \\cdot ')} = ${num(res)}`) + '.' + (a < 0 ? ` Отрицательное число в ${n % 2 ? 'нечётной' : 'чётной'} степени ${n % 2 ? 'отрицательно' : 'положительно'}.` : ''));
    }
    if (t === 2) {
      const a = pick(r, [2, 3, 5, 10]), maxE = { 2: 8, 3: 4, 5: 3, 10: 3 }[a];
      let m, n, k, e;
      do { m = int(r, 2, 9); n = int(r, 2, 9); k = int(r, 2, 12); e = m + n - k; } while (e < 0 || e > maxE);
      const res = a ** e;
      return inp(`Вычислите: ${M(T`\frac{${a}^{${m}} \cdot ${a}^{${n}}}{${a}^{${k}}}`)}`, res,
        `При умножении степеней с одинаковым основанием показатели складываются, при делении — вычитаются: ${M(`${a}^{${m} + ${n} - ${k}} = ${a}^{${e}} = ${num(res)}`)}.`);
    }
    const a = pick(r, [2, 3]);
    let m, n, k, e;
    do { m = int(r, 2, 4); n = int(r, 2, 3); k = int(r, 1, 12); e = m * n - k; } while (e < 0 || e > (a === 2 ? 7 : 4));
    const res = a ** e;
    return inp(`Вычислите: ${M(`(${a}^{${m}})^{${n}} : ${a}^{${k}}`)}`, res,
      `При возведении степени в степень показатели перемножаются: ${M(T`(${a}^{${m}})^{${n}} = ${a}^{${m * n}}`)}. Затем ${M(`${a}^{${m * n}} : ${a}^{${k}} = ${a}^{${e}} = ${num(res)}`)}.`);
  });

  def('pow.rules', 'Свойства степеней', 'Выражения', [7, 7], r => {
    const v = pick(r, ['a', 'b', 'x', 'y', 'm']), t = int(r, 1, 3);
    let m = int(r, 2, 9), n = int(r, 2, 9), e, cands, rule, expr;
    if (t === 1) {
      expr = T`${v}^{${m}} \cdot ${v}^{${n}}`; e = m + n; cands = [m * n, Math.abs(m - n), m + n + 1];
      rule = 'При умножении степеней с одинаковыми основаниями показатели складываются';
    } else if (t === 2) {
      if (m === n) m++;
      if (m < n) { const tt = m; m = n; n = tt; }
      expr = `${v}^{${m}} : ${v}^{${n}}`; e = m - n; cands = [m + n, m * n, e + 1];
      rule = 'При делении степеней с одинаковыми основаниями показатели вычитаются';
    } else {
      m = int(r, 2, 6); n = int(r, 2, 5);
      expr = `(${v}^{${m}})^{${n}}`; e = m * n; cands = [m + n, m * n + m, Math.abs(m - n) || m + 2];
      rule = 'При возведении степени в степень показатели перемножаются';
    }
    return mc(r, `Упростите выражение: ${M(expr)}`, e, cands.filter(k => k >= 2), k => M(pw(v, k)), `${rule}: ${M(`${expr} = ${pw(v, e)}`)}.`,
      { key: String, fill: rr => { const v2 = e + pick(rr, [-2, -1, 1, 2, 3]); return v2 >= 1 ? v2 : e + 4; } });
  });

  def('alg.square', 'Квадрат суммы и разности', 'Выражения', [7, 7], r => {
    const k = pick(r, [1, 1, 2, 3]), a = int(r, 1, 9), s = sgn(r), v = pick(r, ['x', 'y', 'm', 'n']);
    const correct = poly([k * k, 2 * k * a * s, a * a], v), kv = (k === 1 ? '' : k) + v;
    const cands = [poly([k * k, 0, a * a], v), poly([k * k, k * a * s, a * a], v), poly([k * k, -2 * k * a * s, a * a], v), poly([k, 2 * k * a * s, a * a], v), poly([k * k, 2 * k * a * s, 2 * a], v)];
    const expr = `(${kv} ${s < 0 ? '-' : '+'} ${a})^{2}`, sg = s > 0 ? '+' : '-';
    return mc(r, `Раскройте скобки: ${M(expr)}`, correct, cands, M,
      `${s > 0 ? 'Квадрат суммы' : 'Квадрат разности'}: ${M(`(p ${sg} q)^{2} = p^{2} ${sg} 2pq + q^{2}`)}. Здесь ${M(`p = ${kv}`)}, ${M(`q = ${a}`)}, поэтому ${M(`${expr} = ${correct}`)}.`, { key: String });
  });

  def('alg.factor', 'Разложение на множители', 'Выражения', [7, 8], r => {
    const a = int(r, 1, 9), v = pick(r, ['x', 'y', 'm', 'n']), t = int(r, 1, 3), P = (s, b) => `(${v} ${s} ${b})`;
    let expr, correct, cands, why;
    if (t === 1) {
      expr = `${v}^{2} - ${a * a}`; correct = P('-', a) + P('+', a);
      cands = [P('-', a) + '^{2}', P('+', a) + '^{2}', `(${a} - ${v})(${a} + ${v})`, P('-', a * a) + P('+', 1)];
      why = `Разность квадратов: ${M('p^{2} - q^{2} = (p - q)(p + q)')}`;
    } else if (t === 2) {
      expr = poly([1, 2 * a, a * a], v); correct = P('+', a) + '^{2}';
      cands = [P('-', a) + '^{2}', P('+', 2 * a) + '^{2}', P('-', a) + P('+', a), P('+', a * a) + '^{2}'];
      why = `Квадрат суммы: ${M('p^{2} + 2pq + q^{2} = (p + q)^{2}')}`;
    } else {
      expr = poly([1, -2 * a, a * a], v); correct = P('-', a) + '^{2}';
      cands = [P('+', a) + '^{2}', P('-', a) + P('+', a), P('-', 2 * a) + '^{2}', P('-', a * a) + '^{2}'];
      why = `Квадрат разности: ${M('p^{2} - 2pq + q^{2} = (p - q)^{2}')}`;
    }
    return mc(r, `Разложите на множители: ${M(expr)}`, correct, cands, M, `${why}. Значит, ${M(`${expr} = ${correct}`)}.`, { key: String });
  });

  def('alg.value', 'Значение выражения с переменной', 'Выражения', [7, 7], r => {
    const a = nz(r, -4, 4), b = int(r, -9, 9), c = int(r, -9, 9), x = nz(r, -5, 5), val = a * x * x + b * x + c;
    return inp(`Найдите значение выражения ${M(poly([a, b, c]))} при ${M(`x = ${x}`)}.`, val,
      `Подставляем ${M(`x = ${x}`)}: ${M(`${subst([a, b, c], x)} = ${num(val)}`)}.`);
  });

  /* ----- Функции ----- */
  def('fn.linear', 'Линейная функция', 'Функции', [7, 8], r => {
    const t = int(r, 1, 4), k = nz(r, -6, 6);
    if (t === 1) {
      const b = int(r, -10, 10), x = int(r, -8, 8), y = k * x + b;
      return inp(`Функция задана формулой ${M(`y = ${poly([k, b])}`)}. Найдите значение ${M('y')} при ${M(`x = ${x}`)}.`, y,
        `${M(`y = ${subst([k, b], x)} = ${num(y)}`)}.`);
    }
    if (t === 2) {
      const x0 = nz(r, -9, 9), b = -k * x0;
      return inp(`Найдите абсциссу точки пересечения графика функции ${M(`y = ${poly([k, b])}`)} с осью ${M('Ox')}.`, x0,
        `На оси ${M('Ox')} ${M('y = 0')}: ${M(`${poly([k, b])} = 0`)}, ${M(`${poly([k, 0])} = ${num(-b)}`)}, ${M(`x = ${x0}`)}.`);
    }
    if (t === 3) {
      const b = nz(r, -15, 15);
      return inp(`Найдите ординату точки пересечения графика функции ${M(`y = ${poly([k, b])}`)} с осью ${M('Oy')}.`, b,
        `На оси ${M('Oy')} ${M('x = 0')}: ${M(T`y = ${num(k)} \cdot 0 ${b < 0 ? '-' : '+'} ${Math.abs(b)} = ${num(b)}`)}.`);
    }
    const b = int(r, -8, 8), x1 = int(r, -5, 3), x2 = x1 + int(r, 1, 4), y1 = k * x1 + b, y2 = k * x2 + b;
    return inp(`Прямая ${M('y = kx + b')} проходит через точки ${M(`A(${num(x1)};\\; ${num(y1)})`)} и ${M(`B(${num(x2)};\\; ${num(y2)})`)}. Найдите ${M('k')}.`, k,
      `${M(T`k = \frac{y_2 - y_1}{x_2 - x_1} = \frac{${num(y2)} - ${par(y1)}}{${num(x2)} - ${par(x1)}} = \frac{${y2 - y1}}{${x2 - x1}} = ${k}`)}.`);
  });

  def('fn.point', 'Принадлежит ли точка графику', 'Функции', [7, 9], r => {
    const quad = r() < 0.5, k = nz(r, -4, 4), b = int(r, -6, 6), cs = quad ? [k, 0, b] : [k, b];
    const f = x => (quad ? k * x * x + b : k * x + b), x0 = nz(r, -4, 4), y0 = f(x0);
    const cands = [[x0, y0 + pick(r, [1, 2, -1, -2])], [x0 + 1, y0], [y0, x0], [-x0, -y0], [x0, -y0], [x0 - 1, y0 + 1]].filter(p => f(p[0]) !== p[1]);
    return mc(r, `Какая из точек принадлежит графику функции ${M(`y = ${poly(cs)}`)}?`, [x0, y0], cands, showPt,
      `Подставим координаты точки в формулу: ${M(`${subst(cs, x0)} = ${num(y0)}`)} — верно. Для остальных точек равенство не выполняется.`,
      { key: keyPt, fill: rr => { const xx = int(rr, -5, 5), yy = f(xx) + nz(rr, -3, 3); return [xx, yy]; } });
  });

  def('fn.vertex', 'Вершина параболы', 'Функции', [8, 9], r => {
    const p = 2 * nz(r, -5, 5), q = int(r, -10, 10), x0 = -p / 2, y0 = q - (p * p) / 4;
    return mc(r, `Найдите координаты вершины параболы ${M(`y = ${poly([1, p, q])}`)}.`, [x0, y0],
      [[-x0, y0], [x0, -y0], [p, q], [x0, q], [-x0, -y0]], showPt,
      `Для ${M('y = x^{2} + bx + c')} абсцисса вершины ${M(T`x_0 = -\frac{b}{2}`)}. Здесь ${M(`b = ${p}`)}, значит ${M(`x_0 = ${x0}`)}. Ордината: ${M(`y_0 = ${subst([1, p, q], x0)} = ${num(y0)}`)}.`, { key: keyPt });
  });

  def('fn.cross', 'Точка пересечения прямых', 'Функции', [7, 8], r => {
    let k1, k2;
    do { k1 = nz(r, -5, 5); k2 = nz(r, -5, 5); } while (k1 === k2);
    const x0 = int(r, -5, 5), y0 = int(r, -8, 8), b1 = y0 - k1 * x0, b2 = y0 - k2 * x0;
    return mc(r, `Найдите координаты точки пересечения прямых ${M(`y = ${poly([k1, b1])}`)} и ${M(`y = ${poly([k2, b2])}`)}.`, [x0, y0],
      [[y0, x0], [-x0, y0], [x0, -y0], [x0 + 1, y0 + k1]], showPt,
      `Приравняем правые части: ${M(`${poly([k1, b1])} = ${poly([k2, b2])}`)}, ${M(`${poly([k1 - k2, 0])} = ${num(b2 - b1)}`)}, ${M(`x = ${x0}`)}. Тогда ${M(`y = ${subst([k1, b1], x0)} = ${num(y0)}`)}.`, { key: keyPt });
  });

  /* ----- Корни и квадратные уравнения ----- */
  def('root.calc', 'Квадратные корни', 'Корни и квадратные уравнения', [8, 8], r => {
    const t = int(r, 1, 4);
    if (t === 1) { const k = int(r, 11, 30); return inp(`Вычислите: ${M(T`\sqrt{${k * k}}`)}`, k, `${M(`${k}^{2} = ${k * k}`)}, поэтому ${M(T`\sqrt{${k * k}} = ${k}`)}.`); }
    if (t === 2) {
      const s = pick(r, [2, 3, 5, 6, 7]), u = int(r, 1, 5), v = int(r, 1, 5), A = s * u * u, B = s * v * v;
      return inp(`Вычислите: ${M(T`\sqrt{${A}} \cdot \sqrt{${B}}`)}`, s * u * v, `${M(T`\sqrt{${A}} \cdot \sqrt{${B}} = \sqrt{${A * B}} = ${s * u * v}`)}.`);
    }
    if (t === 3) {
      const B = pick(r, [2, 3, 5, 6, 7, 10]), k = int(r, 2, 9), A = B * k * k;
      return inp(`Вычислите: ${M(T`\frac{\sqrt{${A}}}{\sqrt{${B}}}`)}`, k, `${M(T`\frac{\sqrt{${A}}}{\sqrt{${B}}} = \sqrt{\frac{${A}}{${B}}} = \sqrt{${k * k}} = ${k}`)}.`);
    }
    const k = int(r, 1, 9), v = k / 10;
    return inp(`Вычислите: ${M(T`\sqrt{${num(v * v)}}`)}`, v, `${M(`${num(v)}^{2} = ${num(v * v)}`)}, поэтому ${M(T`\sqrt{${num(v * v)}} = ${num(v)}`)}.`);
  });

  def('root.simplify', 'Вынесение множителя из-под корня', 'Корни и квадратные уравнения', [8, 8], r => {
    const SF = [2, 3, 5, 6, 7, 10, 11], m = pick(r, SF), k = int(r, 2, 9), N = k * k * m;
    const cands = [[k * k, m], [k + 1, m], [k, pick(r, SF.filter(x => x !== m))]];
    if (k > 2) cands.push([k - 1, m]);
    if (SF.includes(k)) cands.push([m, k]);
    return mc(r, `Вынесите множитель из-под знака корня: ${M(T`\sqrt{${N}}`)}`, [k, m], cands, p => M(T`${p[0]}\sqrt{${p[1]}}`),
      `${M(T`\sqrt{${N}} = \sqrt{${k * k} \cdot ${m}} = \sqrt{${k * k}} \cdot \sqrt{${m}} = ${k}\sqrt{${m}}`)}.`, { key: p => (p[0] * Math.sqrt(p[1])).toFixed(9) });
  });

  def('quad.solve', 'Квадратные уравнения', 'Корни и квадратные уравнения', [8, 8], r => {
    let r1, r2;
    do { r1 = int(r, -9, 9); r2 = int(r, -9, 9); } while (r1 === r2 || (r1 === -r2 && r() < 0.6));
    const a = pick(r, [1, 1, 1, 2, -1]), b = -a * (r1 + r2), c = a * r1 * r2, lo = Math.min(r1, r2), hi = Math.max(r1, r2);
    const D = b * b - 4 * a * c, sD = Math.abs(a) * (hi - lo);
    const sort = p => p.slice().sort((u, v) => u - v);
    const cands = [[-hi, -lo], [lo, -hi], [-lo, hi], [lo + 1, hi + 1], [lo - 1, hi], [lo, hi * 2]].map(sort).filter(p => p[0] !== p[1]);
    return mc(r, `Решите уравнение: ${M(`${poly([a, b, c])} = 0`)}`, [lo, hi], cands, p => `${M(num(p[0]))} и ${M(num(p[1]))}`,
      `${M(T`D = b^{2} - 4ac = ${par(b)}^{2} - 4 \cdot ${par(a)} \cdot ${par(c)} = ${D}`)}, ${M(T`\sqrt{D} = ${sD}`)}. ${M(T`x_{1,2} = \frac{${num(-b)} \pm ${sD}}{${2 * a}}`)}, откуда ${M(`x_1 = ${lo}`)}, ${M(`x_2 = ${hi}`)}.`,
      { key: p => p.join(',') });
  });

  def('quad.disc', 'Дискриминант', 'Корни и квадратные уравнения', [8, 8], r => {
    const a = nz(r, -5, 5), b = int(r, -12, 12), c = int(r, -12, 12), D = b * b - 4 * a * c;
    return inp(`Найдите дискриминант квадратного уравнения ${M(`${poly([a, b, c])} = 0`)}.`, D,
      `${M(T`D = b^{2} - 4ac = ${par(b)}^{2} - 4 \cdot ${par(a)} \cdot ${par(c)} = ${b * b} ${4 * a * c > 0 ? '-' : '+'} ${Math.abs(4 * a * c)} = ${D}`)}.`);
  });

  def('quad.vieta', 'Теорема Виета', 'Корни и квадратные уравнения', [8, 8], r => {
    let r1, r2;
    do { r1 = int(r, -9, 9); r2 = int(r, -9, 9); } while (r1 === r2);
    const p = -(r1 + r2), q = r1 * r2, isSum = r() < 0.5;
    return inp(`Не решая уравнения ${M(`${poly([1, p, q])} = 0`)}, найдите ${isSum ? 'сумму' : 'произведение'} его корней.`, isSum ? -p : q,
      `По теореме Виета для ${M('x^{2} + px + q = 0')}: ${M('x_1 + x_2 = -p')}, ${M(T`x_1 \cdot x_2 = q`)}. Здесь ${M(`p = ${p}`)}, ${M(`q = ${q}`)}, поэтому ${isSum ? M(`x_1 + x_2 = ${-p}`) : M(T`x_1 \cdot x_2 = ${q}`)}.`);
  });

  def('quad.count', 'Число корней квадратного уравнения', 'Корни и квадратные уравнения', [8, 8], r => {
    const want = int(r, 0, 2);
    let a, b, c, D;
    if (want === 1) { a = nz(r, -3, 3); const m = nz(r, -5, 5); b = -2 * a * m; c = a * m * m; D = 0; }
    else { do { a = nz(r, -4, 4); b = int(r, -10, 10); c = int(r, -10, 10); D = b * b - 4 * a * c; } while (want === 0 ? D >= 0 : D <= 0); }
    const idx = D > 0 ? 0 : D === 0 ? 1 : 2;
    return fixed(`Сколько корней имеет уравнение ${M(`${poly([a, b, c])} = 0`)}?`, ['Два корня', 'Один корень', 'Нет корней'], idx,
      `${M(T`D = ${par(b)}^{2} - 4 \cdot ${par(a)} \cdot ${par(c)} = ${D}`)}. ${['Дискриминант больше нуля — два корня.', 'Дискриминант равен нулю — один корень.', 'Дискриминант меньше нуля — корней нет.'][idx]}`);
  });

  /* ----- Неравенства ----- */
  def('ineq.linear', 'Линейные неравенства', 'Неравенства', [8, 9], r => {
    let a;
    do { a = nz(r, -7, 7); } while (Math.abs(a) < 2);
    const k = int(r, -8, 8), b = nz(r, -15, 15), s = pick(r, ['>', '<', T`\ge`, T`\le`]), c = a * k + b;
    const flip = { '>': '<', '<': '>', [T`\ge`]: T`\le`, [T`\le`]: T`\ge` }, res = a > 0 ? s : flip[s], opts = ['>', '<', T`\ge`, T`\le`];
    return fixed(`Решите неравенство: ${M(`${poly([a, b])} ${s} ${num(c)}`)}`, opts.map(o => M(`x ${o} ${k}`)), opts.indexOf(res),
      `${M(`${poly([a, 0])} ${s} ${num(c)} ${b < 0 ? '+' : '-'} ${Math.abs(b)}`)}, ${M(`${poly([a, 0])} ${s} ${num(c - b)}`)}. ${a < 0 ? `Делим на отрицательное число ${M(num(a))} — знак неравенства меняется на противоположный` : `Делим на положительное число ${M(num(a))} — знак сохраняется`}: ${M(`x ${res} ${k}`)}.`);
  });

  def('ineq.count', 'Целые решения двойного неравенства', 'Неравенства', [8, 9], r => {
    const m = int(r, -10, 5), n = m + int(r, 2, 12), s1 = r() < 0.5, s2 = r() < 0.5;
    const lo = s1 ? m + 1 : m, hi = s2 ? n - 1 : n, cnt = hi - lo + 1, list = [];
    for (let i = lo; i <= hi; i++) list.push(num(i));
    const L1 = s1 ? '<' : T`\le`, L2 = s2 ? '<' : T`\le`;
    let q, pre = '';
    if (r() < 0.5) {
      q = `${num(m)} ${L1} x ${L2} ${num(n)}`;
    } else {
      const a = pick(r, [2, 3]), b = nz(r, -5, 5);
      q = `${num(a * m + b)} ${L1} ${poly([a, b])} ${L2} ${num(a * n + b)}`;
      pre = `${b < 0 ? `Прибавим ${M(-b)} ко всем частям` : `Вычтем ${M(b)} из всех частей`} и разделим на ${M(a)}: ${M(`${num(m)} ${L1} x ${L2} ${num(n)}`)}. `;
    }
    return inp(`Сколько целых чисел являются решениями неравенства ${M(q)}?`, cnt, `${pre}Подходят числа ${M(list.join(';\\; '))} — всего ${cnt}.`);
  });

  /* ----- Геометрия ----- */
  def('geo.rect', 'Периметр и площадь прямоугольника', 'Геометрия', [5, 6], r => {
    const a = int(r, 3, 25), b = int(r, 2, 20), t = int(r, 1, 3);
    if (t === 1) return inp(`Найдите площадь прямоугольника со сторонами ${a} см и ${b} см (в см²).`, a * b, `${M(T`S = a \cdot b = ${a} \cdot ${b} = ${a * b}`)} см².`, { fig: figRect(a + ' см', b + ' см') });
    if (t === 2) return inp(`Найдите периметр прямоугольника со сторонами ${a} см и ${b} см (в см).`, 2 * (a + b), `${M(T`P = 2(a + b) = 2 \cdot (${a} + ${b}) = ${2 * (a + b)}`)} см.`, { fig: figRect(a + ' см', b + ' см') });
    return inp(`Площадь прямоугольника ${a * b} см², одна из его сторон ${a} см. Найдите периметр прямоугольника (в см).`, 2 * (a + b),
      `Вторая сторона: ${M(`${a * b} : ${a} = ${b}`)} см. Периметр: ${M(T`2 \cdot (${a} + ${b}) = ${2 * (a + b)}`)} см.`, { fig: figRect(a + ' см', '?') });
  });

  def('geo.angles', 'Углы треугольника', 'Геометрия', [7, 7], r => {
    if (r() < 0.6) {
      let A, B;
      do { A = int(r, 20, 110); B = int(r, 20, 110); } while (A + B >= 165);
      const C = 180 - A - B;
      return inp(`В треугольнике ${M('ABC')} ${M(T`\angle A = ${A}^{\circ}`)}, ${M(T`\angle B = ${B}^{\circ}`)}. Найдите ${M(T`\angle C`)} (в градусах).`, C,
        `Сумма углов треугольника равна ${M(T`180^{\circ}`)}: ${M(T`\angle C = 180^{\circ} - ${A}^{\circ} - ${B}^{\circ} = ${C}^{\circ}`)}.`, { fig: figTri(A + '°', B + '°', '?') });
    }
    const top = 2 * int(r, 10, 75), base = (180 - top) / 2;
    return inp(`В равнобедренном треугольнике угол при вершине, противолежащей основанию, равен ${M(T`${top}^{\circ}`)}. Найдите угол при основании (в градусах).`, base,
      `Углы при основании равнобедренного треугольника равны: ${M(T`\frac{180^{\circ} - ${top}^{\circ}}{2} = ${base}^{\circ}`)}.`);
  });

  const TRIPLES = [[3, 4, 5], [5, 12, 13], [8, 15, 17], [7, 24, 25], [20, 21, 29], [9, 40, 41]];
  def('geo.pyth', 'Теорема Пифагора', 'Геометрия', [8, 8], r => {
    let [a, b, c] = pick(r, TRIPLES);
    const k = c <= 13 ? int(r, 1, 4) : 1;
    a *= k; b *= k; c *= k;
    if (r() < 0.5) { const t = a; a = b; b = t; }
    if (r() < 0.55) {
      return inp(`Катеты прямоугольного треугольника равны ${a} и ${b}. Найдите гипотенузу.`, c,
        `По теореме Пифагора ${M('c^{2} = a^{2} + b^{2}')}: ${M(`c^{2} = ${a}^{2} + ${b}^{2} = ${a * a} + ${b * b} = ${c * c}`)}, ${M(T`c = \sqrt{${c * c}} = ${c}`)}.`, { fig: figRight(a, b, '?') });
    }
    return inp(`Гипотенуза прямоугольного треугольника равна ${c}, а один из катетов — ${a}. Найдите другой катет.`, b,
      `По теореме Пифагора ${M('b^{2} = c^{2} - a^{2}')}: ${M(`b^{2} = ${c}^{2} - ${a}^{2} = ${c * c} - ${a * a} = ${b * b}`)}, ${M(T`b = \sqrt{${b * b}} = ${b}`)}.`, { fig: figRight(a, '?', c) });
  });

  def('geo.circle', 'Длина окружности и площадь круга', 'Геометрия', [6, 9], r => {
    const R = int(r, 2, 15), useD = r() < 0.3, area = r() < 0.5, word = useD ? 'диаметр' : 'радиус', val = useD ? 2 * R : R;
    const fig = figCircle(String(val), useD), pre = useD ? `Радиус ${M(`R = ${2 * R} : 2 = ${R}`)}. ` : '';
    if (area) {
      return inp(`Найдите площадь круга, ${word} которого равен ${val}. В ответ запишите ${M(T`\frac{S}{\pi}`)}.`, R * R,
        `${pre}${M(T`S = \pi R^{2} = ${R * R}\pi`)}, значит ${M(T`\frac{S}{\pi} = ${R * R}`)}.`, { fig });
    }
    return inp(`Найдите длину окружности, ${word} которой равен ${val}. В ответ запишите ${M(T`\frac{C}{\pi}`)}.`, 2 * R,
      `${pre}${M(T`C = 2\pi R = ${2 * R}\pi`)}, значит ${M(T`\frac{C}{\pi} = ${2 * R}`)}.`, { fig });
  });

  def('geo.area', 'Площади треугольника, параллелограмма, трапеции', 'Геометрия', [8, 9], r => {
    const t = int(r, 1, 3);
    if (t === 1) {
      let a, h;
      do { a = int(r, 3, 20); h = int(r, 2, 16); } while ((a * h) % 2);
      return inp(`Основание треугольника равно ${a}, а высота, проведённая к нему, — ${h}. Найдите площадь треугольника.`, (a * h) / 2,
        `${M(T`S = \frac{1}{2} a h = \frac{1}{2} \cdot ${a} \cdot ${h} = ${(a * h) / 2}`)}.`, { fig: figTriH(a, h) });
    }
    if (t === 2) {
      const a = int(r, 3, 20), h = int(r, 2, 15);
      return inp(`Сторона параллелограмма равна ${a}, а высота, проведённая к ней, — ${h}. Найдите площадь параллелограмма.`, a * h,
        `${M(T`S = a h = ${a} \cdot ${h} = ${a * h}`)}.`, { fig: figPar(a, h) });
    }
    let a, b, h;
    do { a = int(r, 2, 14); b = a + int(r, 2, 12); h = int(r, 2, 12); } while (((a + b) * h) % 2);
    return inp(`Основания трапеции равны ${a} и ${b}, а высота — ${h}. Найдите площадь трапеции.`, ((a + b) * h) / 2,
      `${M(T`S = \frac{a + b}{2} \cdot h = \frac{${a} + ${b}}{2} \cdot ${h} = ${((a + b) * h) / 2}`)}.`, { fig: figTrap(a, b, h) });
  });

  def('geo.polygon', 'Углы многоугольника', 'Геометрия', [8, 9], r => {
    if (r() < 0.5) {
      const n = int(r, 4, 12);
      return inp(`Найдите сумму углов выпуклого ${n}-угольника (в градусах).`, 180 * (n - 2), `Сумма углов выпуклого ${M('n')}-угольника равна ${M(T`180^{\circ} \cdot (n - 2)`)}: ${M(T`180^{\circ} \cdot ${n - 2} = ${180 * (n - 2)}^{\circ}`)}.`);
    }
    const n = pick(r, [5, 6, 8, 9, 10, 12, 15, 18, 20]), ang = (180 * (n - 2)) / n;
    return inp(`Найдите угол правильного ${n}-угольника (в градусах).`, ang, `${M(T`\frac{180^{\circ} \cdot (${n} - 2)}{${n}} = \frac{${180 * (n - 2)}^{\circ}}{${n}} = ${ang}^{\circ}`)}.`);
  });

  def('geo.solid', 'Объём и площадь поверхности', 'Геометрия', [5, 6], r => {
    const t = int(r, 1, 3);
    if (t === 1) { const a = int(r, 2, 12); return inp(`Найдите объём куба с ребром ${a} см (в см³).`, a ** 3, `${M(T`V = a^{3} = ${a}^{3} = ${a ** 3}`)} см³.`); }
    if (t === 2) {
      const a = int(r, 2, 15), b = int(r, 2, 12), c = int(r, 2, 10);
      return inp(`Длина прямоугольного параллелепипеда ${a} см, ширина ${b} см, высота ${c} см. Найдите его объём (в см³).`, a * b * c, `${M(T`V = a \cdot b \cdot c = ${a} \cdot ${b} \cdot ${c} = ${a * b * c}`)} см³.`);
    }
    const a = int(r, 2, 12);
    return inp(`Найдите площадь поверхности куба с ребром ${a} см (в см²).`, 6 * a * a, `У куба 6 одинаковых граней-квадратов: ${M(T`S = 6a^{2} = 6 \cdot ${a * a} = ${6 * a * a}`)} см².`);
  });

  /* ----- Прогрессии ----- */
  def('prog.arith', 'Арифметическая прогрессия', 'Прогрессии', [9, 9], r => {
    const a1 = int(r, -20, 30), d = nz(r, -7, 9), t = int(r, 1, 3);
    if (t === 1) {
      const n = int(r, 6, 40), an = a1 + (n - 1) * d;
      return inp(`В арифметической прогрессии ${M(`a_1 = ${a1}`)}, ${M(`d = ${d}`)}. Найдите ${M(`a_{${n}}`)}.`, an,
        `${M('a_n = a_1 + (n - 1)d')}: ${M(T`a_{${n}} = ${num(a1)} + ${n - 1} \cdot ${par(d)} = ${num(an)}`)}.`);
    }
    if (t === 2) {
      const n = int(r, 5, 20), S = ((2 * a1 + (n - 1) * d) * n) / 2;
      return inp(`Найдите сумму первых ${n} членов арифметической прогрессии, если ${M(`a_1 = ${a1}`)}, ${M(`d = ${d}`)}.`, S,
        `${M(T`S_n = \frac{2a_1 + (n - 1)d}{2} \cdot n`)}: ${M(T`S_{${n}} = \frac{2 \cdot ${par(a1)} + ${n - 1} \cdot ${par(d)}}{2} \cdot ${n} = ${num(S)}`)}.`);
    }
    const k = int(r, 2, 6), m = k + int(r, 2, 8), ak = a1 + (k - 1) * d, am = a1 + (m - 1) * d;
    return inp(`В арифметической прогрессии ${M(`a_{${k}} = ${num(ak)}`)}, ${M(`a_{${m}} = ${num(am)}`)}. Найдите разность прогрессии.`, d,
      `${M(T`d = \frac{a_{${m}} - a_{${k}}}{${m} - ${k}} = \frac{${num(am)} - ${par(ak)}}{${m - k}} = ${d}`)}.`);
  });

  def('prog.geom', 'Геометрическая прогрессия', 'Прогрессии', [9, 9], r => {
    const b1 = nz(r, -5, 5), q = pick(r, [2, 3, -2, -3, 2, 4]);
    if (r() < 0.6) {
      const n = int(r, 3, q === 4 || Math.abs(q) === 3 ? 5 : 7), bn = b1 * q ** (n - 1);
      return inp(`В геометрической прогрессии ${M(`b_1 = ${b1}`)}, ${M(`q = ${q}`)}. Найдите ${M(`b_{${n}}`)}.`, bn,
        `${M(T`b_n = b_1 \cdot q^{n - 1}`)}: ${M(T`b_{${n}} = ${num(b1)} \cdot ${par(q)}^{${n - 1}} = ${num(bn)}`)}.`);
    }
    const n = int(r, 3, 6), S = (b1 * (q ** n - 1)) / (q - 1);
    return inp(`Найдите сумму первых ${n} членов геометрической прогрессии, если ${M(`b_1 = ${b1}`)}, ${M(`q = ${q}`)}.`, S,
      `${M(T`S_n = \frac{b_1(q^{n} - 1)}{q - 1}`)}: ${M(T`S_{${n}} = \frac{${par(b1)} \cdot (${par(q)}^{${n}} - 1)}{${q} - 1} = ${num(S)}`)}.`);
  });

  /* ----- Тригонометрия ----- */
  const TV = {
    z: ['0', 0], h: [T`\frac{1}{2}`, 0.5], s2: [T`\frac{\sqrt{2}}{2}`, Math.SQRT1_2], s3: [T`\frac{\sqrt{3}}{2}`, Math.sqrt(3) / 2], o: ['1', 1],
    r3: [T`\sqrt{3}`, Math.sqrt(3)], r33: [T`\frac{\sqrt{3}}{3}`, Math.sqrt(3) / 3], mh: [T`-\frac{1}{2}`, -0.5], mo: ['-1', -1],
    ms2: [T`-\frac{\sqrt{2}}{2}`, -Math.SQRT1_2], ms3: [T`-\frac{\sqrt{3}}{2}`, -Math.sqrt(3) / 2], mr3: [T`-\sqrt{3}`, -Math.sqrt(3)], mr33: [T`-\frac{\sqrt{3}}{3}`, -Math.sqrt(3) / 3]
  };
  const ANG = [[0, 'z', 'o', 'z'], [30, 'h', 's3', 'r33'], [45, 's2', 's2', 'o'], [60, 's3', 'h', 'r3'], [90, 'o', 'z', null],
    [120, 's3', 'mh', 'mr3'], [135, 's2', 'ms2', 'mo'], [150, 'h', 'ms3', 'mr33'], [180, 'z', 'mo', 'z']];
  const RAD = { 0: '0', 30: T`\frac{\pi}{6}`, 45: T`\frac{\pi}{4}`, 60: T`\frac{\pi}{3}`, 90: T`\frac{\pi}{2}`, 120: T`\frac{2\pi}{3}`, 135: T`\frac{3\pi}{4}`, 150: T`\frac{5\pi}{6}`, 180: T`\pi` };

  def('trig.table', 'Значения тригонометрических функций', 'Тригонометрия', [9, 10], r => {
    const useRad = r() < 0.4;
    let row, fi;
    do { row = pick(r, ANG); fi = int(r, 0, 2); } while (row[1 + fi] === null);
    const fn = [T`\sin`, T`\cos`, T`\tg`][fi], key = row[1 + fi], ang = useRad ? RAD[row[0]] : T`${row[0]}^{\circ}`;
    return mc(r, `Найдите значение: ${M(`${fn} ${ang}`)}`, key, shuffle(r, Object.keys(TV)), k => M(TV[k][0]),
      `По таблице значений: ${M(`${fn} ${ang} = ${TV[key][0]}`)}.`, { key: k => TV[k][1].toFixed(6) });
  });

  def('trig.identity', 'Основное тригонометрическое тождество', 'Тригонометрия', [9, 10], r => {
    const [a, b, c] = pick(r, [[3, 4, 5], [5, 12, 13], [8, 15, 17], [7, 24, 25]]), q2 = r() < 0.5;
    const quarter = q2 ? T`\alpha \in (\frac{\pi}{2};\; \pi)` : T`\alpha \in (0;\; \frac{\pi}{2})`;
    const cosV = F(q2 ? -b : b, c), sinV = F(a, c), tgV = F(q2 ? -a : a, b), mode = int(r, 0, 2);
    const sq = T`\frac{${a * a}}{${c * c}}`, sqb = T`\frac{${b * b}}{${c * c}}`;
    if (mode === 0) {
      return mc(r, `Найдите ${M(T`\cos\alpha`)}, если ${M(T`\sin\alpha = \frac{${a}}{${c}}`)} и ${M(quarter)}.`, cosV, [F(-cosV.n, c), F(a, c), F(-a, c), F(b, a)], showF(false),
        `${M(T`\cos^{2}\alpha = 1 - \sin^{2}\alpha = 1 - ${sq} = ${sqb}`)}. ${q2 ? 'Во второй четверти косинус отрицателен' : 'В первой четверти косинус положителен'}, поэтому ${M(T`\cos\alpha = ${texF(cosV)}`)}.`, { key: keyF });
    }
    if (mode === 1) {
      return mc(r, `Найдите ${M(T`\sin\alpha`)}, если ${M(T`\cos\alpha = ${texF(cosV)}`)} и ${M(quarter)}.`, sinV, [F(-a, c), F(b, c), F(-b, c), F(a, b)], showF(false),
        `${M(T`\sin^{2}\alpha = 1 - \cos^{2}\alpha = 1 - ${sqb} = ${sq}`)}. В первой и второй четвертях синус положителен, поэтому ${M(T`\sin\alpha = \frac{${a}}{${c}}`)}.`, { key: keyF });
    }
    return mc(r, `Найдите ${M(T`\tg\alpha`)}, если ${M(T`\sin\alpha = \frac{${a}}{${c}}`)} и ${M(quarter)}.`, tgV, [F(-tgV.n, b), F(b, a), F(a, c), F(q2 ? b : -b, a)], showF(false),
      `${M(T`\cos\alpha = ${texF(cosV)}`)} (из основного тождества, с учётом четверти). ${M(T`\tg\alpha = \frac{\sin\alpha}{\cos\alpha} = ${texF(tgV)}`)}.`, { key: keyF });
  });

  def('trig.rad', 'Градусы и радианы', 'Тригонометрия', [10, 10], r => {
    const list = [[30, T`\frac{\pi}{6}`], [45, T`\frac{\pi}{4}`], [60, T`\frac{\pi}{3}`], [90, T`\frac{\pi}{2}`], [120, T`\frac{2\pi}{3}`], [135, T`\frac{3\pi}{4}`],
      [150, T`\frac{5\pi}{6}`], [180, T`\pi`], [210, T`\frac{7\pi}{6}`], [270, T`\frac{3\pi}{2}`], [300, T`\frac{5\pi}{3}`], [360, T`2\pi`]];
    const C = pick(r, list), others = shuffle(r, list.filter(x => x !== C));
    if (r() < 0.5) {
      return mc(r, `Выразите в радианах: ${M(T`${C[0]}^{\circ}`)}`, C, others, x => M(x[1]), `${M(T`${C[0]}^{\circ} = ${C[0]} \cdot \frac{\pi}{180} = ${C[1]}`)}.`, { key: x => String(x[0]) });
    }
    return mc(r, `Выразите в градусах: ${M(C[1])}`, C, others, x => M(T`${x[0]}^{\circ}`), `Так как ${M(T`\pi = 180^{\circ}`)}, то ${M(T`${C[1]} = ${C[0]}^{\circ}`)}.`, { key: x => String(x[0]) });
  });

  /* ----- Логарифмы и показательные уравнения ----- */
  const isPow = (x, a) => { while (x > 1 && x % a === 0) x /= a; return x === 1; };
  const logT = a => (a === 10 ? T`\lg ` : T`\log_{${a}} `);

  def('log.value', 'Вычисление логарифмов', 'Логарифмы и степени', [10, 11], r => {
    const a = pick(r, [2, 3, 4, 5, 10]), n = int(r, -3, a === 2 ? 7 : a === 3 ? 5 : 3);
    const arg = n >= 0 ? num(a ** n) : T`\frac{1}{${a ** -n}}`;
    return inp(`Вычислите: ${M(logT(a) + arg)}`, n, `${M(`${a}^{${n}} = ${arg}`)}, поэтому ${M(`${logT(a)}${arg} = ${n}`)}.`);
  });

  def('log.rules', 'Свойства логарифмов', 'Логарифмы и степени', [10, 11], r => {
    const a = pick(r, [2, 3, 5, 6, 10]), k = int(r, 2, a <= 3 ? 5 : 3), P = a ** k, L = logT(a);
    if (r() < 0.5) {
      const divs = [];
      for (let x = 2; x < P; x++) if (P % x === 0 && !isPow(x, a)) divs.push(x);
      if (divs.length) {
        const x = pick(r, divs), y = P / x;
        return inp(`Вычислите: ${M(`${L}${x} + ${L}${y}`)}`, k,
          `Сумма логарифмов с одинаковым основанием равна логарифму произведения: ${M(T`${L}${x} + ${L}${y} = ${L}(${x} \cdot ${y}) = ${L}${P} = ${k}`)}.`);
      }
    }
    const y = int(r, 2, 9), x = P * y;
    return inp(`Вычислите: ${M(`${L}${x} - ${L}${y}`)}`, k,
      `Разность логарифмов с одинаковым основанием равна логарифму частного: ${M(T`${L}${x} - ${L}${y} = ${L}\frac{${x}}{${y}} = ${L}${P} = ${k}`)}.`);
  });

  def('log.eq', 'Логарифмические уравнения', 'Логарифмы и степени', [10, 11], r => {
    const a = pick(r, [2, 3, 5]), n = int(r, 1, a === 2 ? 6 : 3), b = int(r, -9, 9), x = a ** n - b;
    const inside = b === 0 ? 'x' : `x ${b < 0 ? '-' : '+'} ${Math.abs(b)}`;
    return inp(`Решите уравнение: ${M(T`\log_{${a}}(${inside}) = ${n}`)}`, x,
      `По определению логарифма: ${M(`${inside} = ${a}^{${n}} = ${a ** n}`)}, откуда ${M(`x = ${x}`)}. Выражение под логарифмом положительно, корень подходит.`);
  });

  def('exp.eq', 'Показательные уравнения', 'Логарифмы и степени', [10, 11], r => {
    const a = pick(r, [2, 3, 5]), m = int(r, -2, a === 2 ? 7 : 4), b = nz(r, -4, 4);
    const rhs = m >= 0 ? num(a ** m) : T`\frac{1}{${a ** -m}}`, ex = `x ${b < 0 ? '-' : '+'} ${Math.abs(b)}`;
    return inp(`Решите уравнение: ${M(`${a}^{${ex}} = ${rhs}`)}`, m - b,
      `Представим правую часть как степень числа ${M(a)}: ${M(`${rhs} = ${a}^{${m}}`)}. Основания равны, значит равны и показатели: ${M(`${ex} = ${m}`)}, ${M(`x = ${m - b}`)}.`);
  });

  /* ----- Производная ----- */
  def('der.value', 'Значение производной', 'Производная', [10, 11], r => {
    let a, b;
    do { a = int(r, -3, 3); b = int(r, -5, 5); } while (!a && !b);
    const c = int(r, -9, 9), d = int(r, -9, 9), x0 = int(r, -3, 3), cs = [3 * a, 2 * b, c];
    const f = poly([a, b, c, d]), val = 3 * a * x0 * x0 + 2 * b * x0 + c, tangent = r() < 0.4;
    const q = tangent
      ? `Найдите угловой коэффициент касательной к графику функции ${M(`f(x) = ${f}`)} в точке с абсциссой ${M(`x_0 = ${x0}`)}.`
      : `Найдите ${M(`f'(${x0})`)}, если ${M(`f(x) = ${f}`)}.`;
    return inp(q, val, `${tangent ? `Угловой коэффициент касательной равен ${M(`f'(x_0)`)}. ` : ''}${M(`f'(x) = ${poly(cs)}`)}, ${M(`f'(${x0}) = ${subst(cs, x0)} = ${num(val)}`)}.`);
  });

  def('der.table', 'Производные элементарных функций', 'Производная', [10, 11], r => {
    const n = int(r, 2, 7), k = int(r, 2, 9), b = int(r, 1, 9);
    const items = [
      [pw('x', n), n + pw('x', n - 1), [pw('x', n - 1), n + pw('x', n), T`\frac{${pw('x', n + 1)}}{${n + 1}}`, (n - 1 === 1 ? '' : n - 1) + pw('x', n - 1)]],
      [T`\sin x`, T`\cos x`, [T`-\cos x`, T`-\sin x`, T`\frac{1}{\cos x}`]],
      [T`\cos x`, T`-\sin x`, [T`\sin x`, T`-\cos x`, T`\frac{1}{\sin x}`]],
      ['e^{x}', 'e^{x}', ['xe^{x - 1}', 'e^{x - 1}', T`\ln x`]],
      [T`\ln x`, T`\frac{1}{x}`, [T`\frac{1}{x^{2}}`, 'x', T`-\frac{1}{x}`]],
      [T`\sqrt{x}`, T`\frac{1}{2\sqrt{x}}`, [T`\frac{1}{\sqrt{x}}`, T`2\sqrt{x}`, T`\frac{\sqrt{x}}{2}`]],
      [T`\frac{1}{x}`, T`-\frac{1}{x^{2}}`, [T`\frac{1}{x^{2}}`, T`\ln x`, T`-\frac{1}{x}`]],
      [`${k}x + ${b}`, String(k), [`${k}x`, String(b), String(k + b)]],
      [T`\tg x`, T`\frac{1}{\cos^{2} x}`, [T`-\frac{1}{\cos^{2} x}`, T`\frac{1}{\sin^{2} x}`, T`\ctg x`]]
    ];
    const [f, c, w] = pick(r, items);
    return mc(r, `Найдите производную функции ${M(`f(x) = ${f}`)}.`, c, w, s => M(s), `Табличная производная: ${M(`(${f})' = ${c}`)}.`, { key: String });
  });

  def('der.extr', 'Точки экстремума', 'Производная', [10, 11], r => {
    const a = int(r, 1, 5), c = int(r, -10, 10), s = sgn(r), wantMin = r() < 0.5;
    const f = poly([s, 0, -3 * a * a * s, c]), mn = s > 0 ? a : -a, mx = -mn;
    return inp(`Найдите точку ${wantMin ? 'минимума' : 'максимума'} функции ${M(`f(x) = ${f}`)}.`, wantMin ? mn : mx,
      `${M(`f'(x) = ${poly([3 * s, 0, -3 * a * a * s])} = ${s < 0 ? '-' : ''}3(x - ${a})(x + ${a})`)}. Производная меняет знак с «−» на «+» в точке ${M(`x = ${mn}`)} (минимум) и с «+» на «−» в точке ${M(`x = ${mx}`)} (максимум). Ответ: ${M(`x = ${wantMin ? mn : mx}`)}.`);
  });

  /* ----- Статистика и вероятность ----- */
  def('stat.basic', 'Среднее, медиана, размах, мода', 'Вероятность и статистика', [7, 9], r => {
    const t = int(r, 1, 4), n = int(r, 5, 7), xs = Array.from({ length: n }, () => int(r, 1, 30));
    if (t === 1) {
      const rem = sum(xs) % n;
      if (rem) xs[n - 1] += n - rem;
      const s = sum(xs), mean = s / n;
      return inp(`Найдите среднее арифметическое чисел: ${xs.join('; ')}.`, mean, `Сумма чисел ${M(s)}, их количество ${M(n)}. Среднее: ${M(`${s} : ${n} = ${mean}`)}.`);
    }
    if (t === 2) {
      const sorted = xs.slice().sort((u, v) => u - v), odd = n % 2 === 1;
      const med = odd ? sorted[(n - 1) / 2] : (sorted[n / 2 - 1] + sorted[n / 2]) / 2;
      return inp(`Найдите медиану ряда чисел: ${xs.join('; ')}.`, med,
        `Упорядочим ряд: ${sorted.join('; ')}. ${odd ? `Медиана — число, стоящее посередине: ${M(med)}.` : `Чисел чётное количество, медиана — среднее двух средних: ${M(`(${sorted[n / 2 - 1]} + ${sorted[n / 2]}) : 2 = ${num(med)}`)}.`}`);
    }
    if (t === 3) {
      const mx = Math.max(...xs), mn = Math.min(...xs);
      return inp(`Найдите размах ряда чисел: ${xs.join('; ')}.`, mx - mn, `Размах — разность наибольшего и наименьшего чисел: ${M(`${mx} - ${mn} = ${mx - mn}`)}.`);
    }
    const pool = shuffle(r, Array.from({ length: 30 }, (_, i) => i + 1)).slice(0, n - 2), v = pool[0], arr = shuffle(r, pool.concat([v, v]));
    return inp(`Найдите моду ряда чисел: ${arr.join('; ')}.`, v, `Мода — число, которое встречается чаще других. Здесь это ${M(v)} (встречается 3 раза).`);
  });

  def('prob.simple', 'Классическая вероятность', 'Вероятность и статистика', [7, 9], r => {
    const ctx = int(r, 0, 2), total = ctx === 2 ? pick(r, [20, 25]) : pick(r, [4, 5, 8, 10, 20, 25, 40, 50]), fav = int(r, 1, total - 1), p = fav / total;
    const q = [
      `В коробке ${total} ${plural(total, 'шар', 'шара', 'шаров')}: ${fav} ${plural(fav, 'красный', 'красных', 'красных')}, остальные синие. Наугад достают один шар. Какова вероятность того, что он окажется красным?`,
      `В лотерее ${total} ${plural(total, 'билет', 'билета', 'билетов')}, из них ${fav} ${plural(fav, 'выигрышный', 'выигрышных', 'выигрышных')}. Какова вероятность того, что купленный билет окажется выигрышным?`,
      `В классе ${total} ${plural(total, 'ученик', 'ученика', 'учеников')}, из них ${fav} ${plural(fav, 'отличник', 'отличника', 'отличников')}. Учитель наугад вызывает одного ученика. Какова вероятность, что это отличник?`
    ][ctx];
    return inp(q, p, `Вероятность — отношение числа благоприятных исходов к числу всех исходов: ${M(T`P = \frac{${fav}}{${total}} = ${num(p)}`)}.`, { hint: 'Ответ можно записать десятичной дробью, например 0,25' });
  });

  def('prob.dice', 'Вероятность: кубик и монета', 'Вероятность и статистика', [8, 9], r => {
    const t = int(r, 1, 3);
    if (t === 1) {
      const evs = [['выпадет чётное число', [2, 4, 6]], ['выпадет число больше 4', [5, 6]], ['выпадет число меньше 3', [1, 2]], ['выпадет шестёрка', [6]],
        ['выпадет число, кратное 3', [3, 6]], ['выпадет нечётное число', [1, 3, 5]], ['выпадет число не меньше 2', [2, 3, 4, 5, 6]]];
      const [txt, set] = pick(r, evs), P = F(set.length, 6), k = set.length;
      return mc(r, `Игральный кубик бросают один раз. Какова вероятность того, что ${txt}?`, P, [F(k + 1, 6), F(Math.max(1, k - 1), 6), F(1, k + 1), F(6 - k, 6), F(k, 12)], showF(false),
        `Всего 6 равновозможных исходов, благоприятных — ${k} (${set.join(', ')}). ${M(T`P = \frac{${k}}{6}${k === P.n ? '' : ' = ' + texF(P)}`)}.`, { key: keyF });
    }
    if (t === 2) {
      const s = int(r, 2, 12), pairs = [];
      for (let i = 1; i <= 6; i++) for (let j = 1; j <= 6; j++) if (i + j === s) pairs.push(`(${i}; ${j})`);
      const c = pairs.length, P = F(c, 36);
      return mc(r, `Игральный кубик бросают дважды. Какова вероятность того, что в сумме выпадет ${s} ${plural(s, 'очко', 'очка', 'очков')}?`, P, [F(c + 1, 36), F(c, 12), F(1, s), F(c, 6), F(Math.max(1, c - 1), 36)], showF(false),
        `Всего ${M(T`6 \cdot 6 = 36`)} исходов. Сумму ${s} дают ${c} ${plural(c, 'исход', 'исхода', 'исходов')}: ${pairs.join(', ')}. ${M(T`P = \frac{${c}}{36}${c === P.n ? '' : ' = ' + texF(P)}`)}.`, { key: keyF });
    }
    const n = pick(r, [2, 3]), k = int(r, 0, n), C = n === 2 ? [1, 2, 1][k] : [1, 3, 3, 1][k], tot = 2 ** n, P = F(C, tot);
    const words = k === 0 ? 'ни разу' : `ровно ${['', 'один раз', 'два раза', 'три раза'][k]}`;
    const outs = n === 2 ? 'ОО, ОР, РО, РР' : 'ООО, ООР, ОРО, РОО, ОРР, РОР, РРО, РРР';
    return mc(r, `Монету бросают ${n === 2 ? 'два' : 'три'} раза. Какова вероятность того, что орёл выпадет ${words}?`, P, [F(C + 1, tot), F(1, n + 1), F(k + 1, tot + 1), F(1, 2), F(C, tot * 2)], showF(false),
      `Все исходы (О — орёл, Р — решка): ${outs} — всего ${tot}. Благоприятных — ${C}. ${M(T`P = \frac{${C}}{${tot}}${C === P.n ? '' : ' = ' + texF(P)}`)}.`, { key: keyF });
  });

  def('comb.basic', 'Комбинаторика', 'Вероятность и статистика', [9, 11], r => {
    const t = int(r, 1, 3);
    if (t === 1) {
      const n = int(r, 3, 7);
      let f = 1;
      const seq = [];
      for (let i = 1; i <= n; i++) { f *= i; seq.push(i); }
      return inp(`Сколькими способами можно расставить на полке ${n} ${plural(n, 'книгу', 'книги', 'книг')}, если все книги разные?`, f, `Число перестановок: ${M(T`${n}! = ${seq.join(' \\cdot ')} = ${num(f)}`)}.`);
    }
    if (t === 2) {
      const n = int(r, 5, 30);
      return inp(`В классе ${n} ${plural(n, 'ученик', 'ученика', 'учеников')}. Сколькими способами можно выбрать старосту и его заместителя?`, n * (n - 1),
        `Старосту можно выбрать ${n} способами, после этого заместителя — ${n - 1} способами: ${M(T`${n} \cdot ${n - 1} = ${n * (n - 1)}`)}.`);
    }
    const n = int(r, 4, 20);
    return inp(`${n} ${plural(n, 'друг', 'друга', 'друзей')} при встрече обменялись рукопожатиями — каждый с каждым по одному разу. Сколько всего было рукопожатий?`, (n * (n - 1)) / 2,
      `Каждый пожал руку ${n - 1} другим, а каждое рукопожатие посчитано дважды: ${M(T`\frac{${n} \cdot ${n - 1}}{2} = ${(n * (n - 1)) / 2}`)}.`);
  });

  /* ----- Текстовые задачи ----- */
  def('word.motion', 'Задачи на движение', 'Текстовые задачи', [5, 7], r => {
    const t = int(r, 1, 3);
    if (t === 1) {
      const v = int(r, 8, 18) * 5, tt = int(r, 2, 6);
      return inp(`Автобус ехал ${tt} ч со скоростью ${v} км/ч. Какое расстояние он проехал (в км)?`, v * tt, `${M(T`s = v \cdot t = ${v} \cdot ${tt} = ${v * tt}`)} км.`);
    }
    if (t === 2) {
      const v1 = int(r, 8, 18) * 5, v2 = int(r, 8, 18) * 5, tt = int(r, 1, 5), S = (v1 + v2) * tt;
      return inp(`Из двух городов, расстояние между которыми ${S} км, одновременно навстречу друг другу выехали два автомобиля. Скорость первого ${v1} км/ч, второго — ${v2} км/ч. Через сколько часов они встретятся?`, tt,
        `Скорость сближения: ${M(`${v1} + ${v2} = ${v1 + v2}`)} км/ч. Время до встречи: ${M(`${S} : ${v1 + v2} = ${tt}`)} ч.`);
    }
    const v2 = int(r, 8, 14) * 5, dv = int(r, 2, 6) * 5, v1 = v2 + dv, tt = int(r, 1, 6), S = dv * tt;
    return inp(`Из пункта A выехал грузовик со скоростью ${v2} км/ч. Одновременно с ним из пункта B, который находится в ${S} км позади пункта A, в том же направлении выехал легковой автомобиль со скоростью ${v1} км/ч. Через сколько часов автомобиль догонит грузовик?`, tt,
      `Скорость сближения: ${M(`${v1} - ${v2} = ${dv}`)} км/ч. Время: ${M(`${S} : ${dv} = ${tt}`)} ч.`);
  });

  def('word.work', 'Задачи на совместную работу', 'Текстовые задачи', [6, 8], r => {
    const [a, b] = pick(r, [[3, 6], [4, 12], [6, 12], [10, 15], [12, 24], [20, 30], [5, 20], [8, 24], [15, 30], [9, 18], [6, 30], [21, 28], [10, 40]]), t = (a * b) / (a + b);
    return inp(`Первая труба наполняет бассейн за ${a} ч, а вторая — за ${b} ч. За сколько часов наполнят бассейн обе трубы, работая вместе?`, t,
      `За 1 час первая труба наполняет ${M(T`\frac{1}{${a}}`)} бассейна, вторая — ${M(T`\frac{1}{${b}}`)}. Вместе: ${M(T`\frac{1}{${a}} + \frac{1}{${b}} = \frac{${a + b}}{${a * b}} = \frac{1}{${t}}`)} бассейна в час, значит, бассейн наполнится за ${t} ч.`);
  });

  /* =================== СЛУЖЕБНОЕ =================== */
  function make(id, r) {
    const g = G[id];
    if (!g) throw new Error('Нет генератора ' + id);
    const q = g.make(r || rng(newSeed()));
    q.gen = id;
    q.topic = g.topic;
    return q;
  }
  const list = () => Object.keys(G).map(k => ({ id: k, title: G[k].title, topic: G[k].topic, grades: G[k].grades }));

  function parseNum(s) {
    s = String(s == null ? '' : s).trim().toLowerCase()
      .replace(/[−–—]/g, '-').replace(/\s+/g, ' ')
      .replace(/^[a-zа-яё]\s*=\s*/, '')
      .replace(/\s*(%|°|[a-zа-яё][a-zа-яё.²³]*)\s*$/, '');
    let m = s.match(/^(-?)(\d+)\s+(\d+)\s*\/\s*(\d+)$/);
    if (m) { const v = +m[2] + +m[3] / +m[4]; return m[1] ? -v : v; }
    s = s.replace(/\s/g, '').replace(/,/g, '.');
    m = s.match(/^(-?\d+(?:\.\d+)?)\/(-?\d+(?:\.\d+)?)$/);
    if (m) { const d = parseFloat(m[2]); return d ? parseFloat(m[1]) / d : NaN; }
    if (/^[-+]?(\d+\.?\d*|\.\d+)$/.test(s)) return parseFloat(s);
    return NaN;
  }
  const norm = s => String(s).toLowerCase().replace(/ё/g, 'е').replace(/[−–—]/g, '-').replace(/\s+/g, '').replace(/,/g, '.');
  function check(q, given) {
    if (!q) return false;
    if (q.type === 'choice') return given !== null && given !== undefined && given !== '' && Number(given) === q.correct;
    if (given == null || String(given).trim() === '') return false;
    const g = parseNum(given);
    return [q.answer].concat(q.accept || []).some(a => {
      const v = parseNum(a);
      if (!isNaN(v) && !isNaN(g) && Math.abs(v - g) <= 1e-6 * Math.max(1, Math.abs(v))) return true;
      return norm(a) !== '' && norm(a) === norm(given);
    });
  }

  /* ----- быстрые примеры для игр: простой текст, ответ — целое число ≥ 0 ----- */
  function quick(mode, level, r) {
    r = r || Math.random;
    const L = Math.max(1, Math.min(10, level | 0));
    const lim = [10, 15, 20, 30, 40, 50, 70, 100, 100, 100][L - 1], tb = [5, 6, 7, 8, 9, 10, 10, 12, 12, 12][L - 1];
    let m = mode;
    if (m === 'mix') m = pick(r, L < 2 ? ['add', 'sub'] : ['add', 'sub', 'mul', 'div']);
    if (m === 'add') { const a = int(r, 1, lim), b = int(r, 1, lim); return { text: `${a} + ${b}`, answer: a + b }; }
    if (m === 'sub') { const a = int(r, 2, lim + Math.ceil(lim / 2)), b = int(r, 1, a); return { text: `${a} − ${b}`, answer: a - b }; }
    if (m === 'mul') { const a = int(r, 2, tb), b = int(r, 2, 10); return r() < 0.5 ? { text: `${a} × ${b}`, answer: a * b } : { text: `${b} × ${a}`, answer: a * b }; }
    if (m === 'div') { const b = int(r, 2, tb), q = int(r, 1, 10); return { text: `${b * q} : ${b}`, answer: q }; }
    if (m === 'eq') {
      const t = int(r, 1, L < 3 ? 2 : 4), x = int(r, 1, L < 3 ? 10 : 20);
      if (t === 1) { const a = int(r, 1, lim); return { text: `x + ${a} = ${x + a}`, answer: x }; }
      if (t === 2) { const a = int(r, 1, lim); return { text: `x − ${a} = ${x}`, answer: x + a }; }
      if (t === 3) { const a = int(r, 2, tb); return { text: `${a} · x = ${a * x}`, answer: x }; }
      const a = int(r, 2, 9);
      return { text: `x : ${a} = ${x}`, answer: x * a };
    }
    if (m === 'sq') { const k = int(r, 2, Math.min(15, 5 + L)); return r() < 0.5 ? { text: `${k}²`, answer: k * k } : { text: `√${k * k}`, answer: k }; }
    return quick('add', L, r);
  }
  function statement(mode, level, r) {
    r = r || Math.random;
    const p = quick(mode, level, r);
    let shown = p.answer;
    if (r() < 0.5) {
      const s = String(p.answer), rev = s.length > 1 ? +s.split('').reverse().join('') : -1;
      const c = [p.answer + 1, p.answer - 1, p.answer + 2, p.answer - 2, p.answer + 10, p.answer - 10, rev].filter(v => v >= 0 && v !== p.answer);
      shown = pick(r, c);
    }
    const text = p.text.includes('x') ? `${p.text},  x = ${shown}` : `${p.text} = ${shown}`;
    return { text, truth: shown === p.answer, correct: p.text.includes('x') ? `x = ${p.answer}` : `${p.text} = ${p.answer}` };
  }

  MS.gen = { rng, newSeed, int, pick, shuffle, plural, num, gens: G, list, make, check, parseNum, quick, statement };
  if (typeof module === 'object' && module.exports) module.exports = MS.gen;
})(typeof window !== 'undefined' ? window : globalThis);
