/* Проверка генераторов заданий: структура + независимый пересчёт ответов.
   Запуск:  node --test tests/                                                      */
'use strict';
const test = require('node:test');
const fmt = require('../js/fmt.js');
const gen = require('../js/gen.js');

const SEEDS = Number(process.env.SEEDS || 400);
const segs = s => (String(s).match(/\$[^$]*\$/g) || []).map(x => x.slice(1, -1));
const first = s => segs(s)[0];
const expect = (c, m) => { if (!c) throw new Error(m); };
const near = (a, b) => Math.abs(a - b) <= 1e-7 * Math.max(1, Math.abs(b));
const nums = s => (String(s).replace(/(\d)\s(?=\d{3}\b)/g, '$1').replace(/\\,/g, '').match(/-?\d+(?:[.,]\d+)?/g) || []).map(x => parseFloat(x.replace(',', '.')));

/* ---------- TeX → JS для независимого пересчёта ---------- */
function texToJs(t, vars) {
  let s = String(t);
  s = s.replace(/\\,|\\;|\\ |\\left|\\right/g, '').replace(/(\d),(\d)/g, '$1.$2').replace(/−/g, '-');
  s = s.replace(/(\d+)\\frac\{(\d+)\}\{(\d+)\}/g, '($1+$2/$3)');
  s = s.replace(/(\d|\))\s*\\(sqrt|pi)/g, '$1*\\$2');
  if (vars) {
    s = s.replace(/(\d|\))\s*([a-z])(?![a-z])/g, '$1*$2');
    s = s.replace(/(?<![\\a-z])([a-z])(?![a-z])/g, (m, v) => (v in vars ? '(' + vars[v] + ')' : m));
  }
  s = s.replace(/(\d|\))\s*\(/g, '$1*(');
  for (let k = 0; k < 8; k++) {
    s = s.replace(/\\frac\{([^{}]*)\}\{([^{}]*)\}/g, '(($1)/($2))');
    s = s.replace(/\\sqrt\{([^{}]*)\}/g, 'Math.sqrt($1)');
    s = s.replace(/\^\{([^{}]*)\}/g, '**($1)');
  }
  const ARG = '(\\(\\([^()]*\\)\\/\\([^()]*\\)\\)|\\([^()]*\\)|[\\d.]+)';
  s = s.replace(new RegExp('\\\\log_\\{(\\d+)\\}\\s*' + ARG, 'g'), '(Math.log($2)/Math.log($1))');
  s = s.replace(new RegExp('\\\\lg\\s*' + ARG, 'g'), '(Math.log10($1))');
  s = s.replace(/\\cdot|\\times/g, '*').replace(/:/g, '/').replace(/\\pi/g, 'Math.PI');
  s = s.replace(/(^|[(+\-*/=])\s*-/g, '$1(-1)*');
  s = s.replace(/\|([^|]*)\|/g, 'Math.abs($1)');
  const rest = s.replace(/Math\.(sqrt|log10|log|abs|PI)/g, '');
  if (/[\\a-zA-Z{}]/.test(rest)) throw new Error('не разобрано: ' + t + ' → ' + s);
  return s;
}
const ev = (t, vars) => Function('"use strict"; return (' + texToJs(t, vars) + ');')();
const optVal = (q, i) => ev(first(q.options[i]));
const corr = q => (q.type === 'input' ? gen.parseNum(q.answer) : optVal(q, q.correct));

function parsePoly(tex, v) {
  v = v || 'x';
  const s = tex.replace(/\s+/g, '').replace(/−/g, '-').replace(/\\,/g, '');
  const terms = s.match(/[+-]?[^+-]+/g) || [];
  const c = {};
  for (const t of terms) {
    const m = t.match(new RegExp('^([+-]?)(\\d*(?:[.,]\\d+)?)(' + v + '(?:\\^\\{(\\d+)\\})?)?$'));
    if (!m || (!m[3] && m[2] === '')) throw new Error('плохой член «' + t + '» в ' + tex);
    const k = (m[1] === '-' ? -1 : 1) * (m[2] === '' ? 1 : parseFloat(m[2].replace(',', '.')));
    const d = m[3] ? (m[4] ? +m[4] : 1) : 0;
    c[d] = (c[d] || 0) + k;
  }
  return c;
}
const pv = (c, x) => Object.keys(c).reduce((s, d) => s + c[d] * x ** d, 0);
const co = (c, d) => c[d] || 0;
const pair = s => segs(s).map(x => ev(x));
const ptOf = s => { const m = first(s).match(/\((-?[\d.,]+);\\;\s*(-?[\d.,]+)\)/); return [parseFloat(m[1].replace(',', '.')), parseFloat(m[2].replace(',', '.'))]; };

/* ---------- семантика по генераторам ---------- */
const expr = q => expect(near(ev(first(q.q)), corr(q)), `значение ${first(q.q)} = ${ev(first(q.q))}, а ответ ${corr(q)}`);
const eqn = q => {
  const e = first(q.q), [L, R] = e.split('='), x = corr(q);
  expect(near(ev(L, { x }), ev(R, { x })), `уравнение ${e} не выполняется при x = ${x}`);
};
const roundCheck = q => {
  const m = q.q.match(/\$([\d\\,]+(?:,\d+)?)\$ до (\S+)\./), X = parseFloat(m[1].replace(/\\,/g, '').replace(',', '.'));
  const unit = { 'десятков': 10, 'сотен': 100, 'тысяч': 1000, 'единиц': 1, 'десятых': 0.1, 'сотых': 0.01 }[m[2]];
  const exp = Math.round(Math.round(X * 1000) / (unit * 1000)) * unit;
  expect(near(corr(q), exp), `округление ${X} до ${m[2]}: ожидалось ${exp}, ответ ${corr(q)}`);
};

const SEM = {
  'arith.addsub': expr, 'arith.muldiv': expr, 'arith.order': expr, 'neg.ops': expr, 'neg.expr': expr,
  'dec.addsub': expr, 'dec.mul': expr, 'dec.div': expr, 'dec.frac': expr, 'frac.addsub': expr, 'frac.muldiv': expr,
  'frac.simplify': expr, 'frac.mixed': expr, 'pow.value': expr, 'root.calc': expr, 'log.value': expr, 'log.rules': expr,
  'root.simplify': expr,
  'arith.eq': eqn, 'lin.basic': eqn, 'lin.both': eqn, 'lin.brackets': eqn, 'prop.solve': eqn, 'exp.eq': eqn,
  'arith.round': roundCheck, 'dec.round': roundCheck,
  'arith.divis': q => {
    const k = +first(q.q);
    q.options.forEach((o, i) => expect((+first(o) % k === 0) === (i === q.correct), `делимость на ${k}: вариант ${o}`));
  },
  'arith.gcd': q => {
    const [a, b] = segs(q.q).map(Number), g = (x, y) => (y ? g(y, x % y) : x);
    const exp = q.q.includes('наибольший') ? g(a, b) : (a * b) / g(a, b);
    expect(corr(q) === exp, `НОД/НОК(${a}, ${b}) = ${exp}, ответ ${corr(q)}`);
  },
  'frac.compare': q => {
    const [a, b] = segs(q.q).slice(0, 2).map(x => ev(x)), s = a > b + 1e-12 ? '>' : a < b - 1e-12 ? '<' : '=';
    expect(first(q.options[q.correct]) === s, `сравнение ${a} и ${b}: верно «${s}»`);
  },
  'frac.ofnum': q => {
    const [f, N] = segs(q.q).map(x => ev(x));
    const exp = q.q.startsWith('Найдите число') ? N / f : f * N;
    expect(near(corr(q), exp), `дробь от числа: ожидалось ${exp}`);
  },
  'pct.of': q => {
    const n = nums(q.q.replace(/\$/g, ''));
    const [p, N] = q.q.startsWith('Найдите') ? [n[0], n[1]] : [n[1], n[0]];
    expect(near(corr(q), (p * N) / 100), `процент от числа: ${p}% от ${N}`);
  },
  'pct.whole': q => { const [p, A] = nums(q.q.replace(/\$/g, '')); expect(near(corr(q), (A * 100) / p), 'число по проценту'); },
  'pct.change': q => {
    const [N, p] = nums(q.q), up = /больше|увеличилось/.test(q.q);
    expect(near(corr(q), N * (1 + (up ? p : -p) / 100)), `изменение на процент: ${N}, ${p}%`);
  },
  'pct.ratio': q => { const [A, B] = segs(q.q).map(Number); expect(near(corr(q), (A / B) * 100), 'сколько процентов'); },
  'prop.word': q => {
    const n = nums(q.q);
    let exp;
    if (q.q.includes('автомобиль')) exp = (n[1] / n[0]) * n[2];
    else if (q.q.includes('компота')) exp = (n[1] / n[0]) * n[2];
    else exp = (n[0] * n[1]) / n[2];
    expect(near(corr(q), exp), `пропорция: ожидалось ${exp}`);
  },
  'prop.scale': q => { const m = +first(q.q).replace(/\\,/g, '').split(':')[1], d = nums(q.q.replace(/\$[^$]*\$/, ''))[0]; expect(near(corr(q), (d * m) / 100000), 'масштаб'); },
  'sys.solve': q => {
    const m = first(q.q).match(/\\sys\{(.*)\}\{(.*)\}/), eqs = [m[1], m[2]];
    const ok = p => eqs.every(e => { const [L, R] = e.split('='); return near(ev(L, { x: p[0], y: p[1] }), ev(R, {})); });
    q.options.forEach((o, i) => expect(ok(ptOf(o)) === (i === q.correct), `система: вариант ${o} ${i === q.correct ? 'должен' : 'не должен'} подходить`));
  },
  'pow.rules': q => {
    const e = first(q.q), ex = e.match(/\^\{(\d+)\}/g).map(x => +x.match(/\d+/)[0]);
    const exp = e.includes('\\cdot') ? ex[0] + ex[1] : e.includes(':') ? ex[0] - ex[1] : ex[0] * ex[1];
    const o = first(q.options[q.correct]), got = o.includes('^') ? +o.match(/\^\{(\d+)\}/)[1] : o === '1' ? 0 : 1;
    expect(got === exp, `степени: ${e} → ${exp}, ответ ${o}`);
  },
  'alg.square': q => identity(q), 'alg.factor': q => identity(q),
  'alg.value': q => {
    const [e, xs] = segs(q.q), x = +xs.split('=')[1];
    expect(near(ev(e, { x }), corr(q)), `значение ${e} при x=${x}`);
  },
  'fn.linear': q => {
    const s = segs(q.q);
    let exp;
    if (q.q.startsWith('Функция')) { const c = parsePoly(s[0].split('=')[1]); exp = pv(c, +s[2].split('=')[1]); }
    else if (q.q.includes('абсциссу')) { const c = parsePoly(s[0].split('=')[1]); exp = -co(c, 0) / co(c, 1); }
    else if (q.q.includes('ординату')) { const c = parsePoly(s[0].split('=')[1]); exp = co(c, 0); }
    else { const A = s[1].match(/-?\d+/g).map(Number), B = s[2].match(/-?\d+/g).map(Number); exp = (B[1] - A[1]) / (B[0] - A[0]); }
    expect(near(corr(q), exp), `линейная функция: ожидалось ${exp}`);
  },
  'fn.point': q => {
    const c = parsePoly(first(q.q).split('=')[1]);
    q.options.forEach((o, i) => { const p = ptOf(o); expect(near(pv(c, p[0]), p[1]) === (i === q.correct), `точка ${o}`); });
  },
  'fn.vertex': q => {
    const c = parsePoly(first(q.q).split('=')[1]), x0 = -co(c, 1) / (2 * co(c, 2)), p = ptOf(q.options[q.correct]);
    expect(near(p[0], x0) && near(p[1], pv(c, x0)), 'вершина параболы');
  },
  'fn.cross': q => {
    const [l1, l2] = segs(q.q).map(s => parsePoly(s.split('=')[1])), p = ptOf(q.options[q.correct]);
    expect(near(pv(l1, p[0]), p[1]) && near(pv(l2, p[0]), p[1]), 'пересечение прямых');
  },
  'quad.solve': q => {
    const c = parsePoly(first(q.q).split('=')[0]);
    q.options.forEach((o, i) => { const [a, b] = pair(o); const ok = near(pv(c, a), 0) && near(pv(c, b), 0) && a !== b; expect(ok === (i === q.correct), `корни ${o}`); });
  },
  'quad.disc': q => { const c = parsePoly(first(q.q).split('=')[0]); expect(corr(q) === co(c, 1) ** 2 - 4 * co(c, 2) * co(c, 0), 'дискриминант'); },
  'quad.vieta': q => {
    const c = parsePoly(first(q.q).split('=')[0]);
    expect(co(c, 1) ** 2 - 4 * co(c, 0) >= 0, 'у уравнения должны быть корни');
    expect(corr(q) === (q.q.includes('сумму') ? -co(c, 1) : co(c, 0)), 'Виет');
  },
  'quad.count': q => {
    const c = parsePoly(first(q.q).split('=')[0]), D = co(c, 1) ** 2 - 4 * co(c, 2) * co(c, 0);
    expect(q.correct === (D > 0 ? 0 : D === 0 ? 1 : 2), 'число корней');
  },
  'ineq.linear': q => {
    const e = first(q.q), m = e.match(/^(.*?)\s*(>|<|\\ge|\\le)\s*(-?\d+)$/), c = parsePoly(m[1]), R = +m[3];
    const rel = (s, a, b) => ({ '>': a > b, '<': a < b, '\\ge': a >= b, '\\le': a <= b })[s];
    const o = first(q.options[q.correct]).match(/^x (>|<|\\ge|\\le) (-?\d+)$/);
    for (let x = -20; x <= 20; x += 0.5) expect(rel(m[2], pv(c, x), R) === rel(o[1], x, +o[2]), `неравенство ${e}, вариант ${o[0]}, x=${x}`);
  },
  'ineq.count': q => {
    const e = first(q.q).replace(/\\le/g, '<='), parts = e.split(/(<=|<)/).map(s => s.trim());
    const L = +parts[0], R = +parts[4], mid = parsePoly(parts[2]);
    let cnt = 0;
    for (let x = -200; x <= 200; x++) {
      const v = pv(mid, x);
      if ((parts[1] === '<' ? L < v : L <= v) && (parts[3] === '<' ? v < R : v <= R)) cnt++;
    }
    expect(cnt === corr(q), `целые решения ${e}: ${cnt}`);
  },
  'geo.angles': q => {
    if (q.q.includes('равнобедренном')) { const t = +first(q.q).match(/\d+/)[0]; expect(near(corr(q) * 2 + t, 180), 'равнобедренный'); }
    else { const [A, B] = segs(q.q).slice(1, 3).map(s => +s.match(/= (\d+)/)[1]); expect(A + B + corr(q) === 180, 'сумма углов'); }
  },
  'geo.pyth': q => {
    const [a, b] = nums(q.q), x = corr(q);
    expect(q.q.startsWith('Катеты') ? near(a * a + b * b, x * x) : near(b * b + x * x, a * a) || near(a * a + x * x, b * b), 'Пифагор');
  },
  'geo.polygon': q => { const n = nums(q.q)[0]; expect(near(corr(q), q.q.includes('сумму') ? 180 * (n - 2) : (180 * (n - 2)) / n), 'углы многоугольника'); },
  'geo.circle': q => { const v = nums(q.q)[0], R = q.q.includes('диаметр') ? v / 2 : v; expect(near(corr(q), q.q.includes('площадь') ? R * R : 2 * R), 'круг'); },
  'geo.rect': q => {
    const n = nums(q.q.replace(/см²|см/g, ''));
    const exp = q.q.startsWith('Площадь прям') ? 2 * (n[1] + n[0] / n[1]) : q.q.includes('площадь') ? n[0] * n[1] : 2 * (n[0] + n[1]);
    expect(near(corr(q), exp), 'прямоугольник');
  },
  'geo.area': q => {
    const n = nums(q.q);
    const exp = q.q.includes('треугольника') ? (n[0] * n[1]) / 2 : q.q.includes('параллелограмма') ? n[0] * n[1] : ((n[0] + n[1]) / 2) * n[2];
    expect(near(corr(q), exp), 'площадь фигуры');
  },
  'prog.arith': q => {
    const n = nums(q.q.replace(/a_\{?(\d+)\}?/g, 'A$1 ').replace(/S_/g, ''));
    let exp;
    if (q.q.includes('сумму')) { const [N, , a1, d] = n; exp = ((2 * a1 + (N - 1) * d) * N) / 2; }
    else if (q.q.includes('разность')) { const [k, ak, m, am] = n; exp = (am - ak) / (m - k); }
    else { const [, a1, d, N] = n; exp = a1 + (N - 1) * d; }
    expect(near(corr(q), exp), `арифм. прогрессия: ожидалось ${exp}`);
  },
  'prog.geom': q => {
    const n = nums(q.q);
    let exp;
    if (q.q.includes('сумму')) { const [N, , b1, q0] = n; exp = (b1 * (q0 ** N - 1)) / (q0 - 1); }
    else { const [, b1, q0, N] = n; exp = b1 * q0 ** (N - 1); }
    expect(near(corr(q), exp), `геом. прогрессия: ожидалось ${exp}`);
  },
  'geo.solid': q => {
    const n = nums(q.q.replace(/см[²³]?/g, ''));
    const exp = q.q.includes('поверхности') ? 6 * n[0] ** 2 : q.q.includes('куба') ? n[0] ** 3 : n[0] * n[1] * n[2];
    expect(corr(q) === exp, `объём/поверхность: ожидалось ${exp}`);
  },
  'trig.table': q => {
    const e = first(q.q), fn = e.match(/\\(sin|cos|tg)/)[1], a = e.replace(/\\(sin|cos|tg)\s*/, '');
    const rad = a.includes('circ') ? (+a.match(/\d+/)[0] * Math.PI) / 180 : ev(a);
    const exp = { sin: Math.sin, cos: Math.cos, tg: Math.tan }[fn](rad);
    q.options.forEach((o, i) => expect(near(optVal(q, i), exp) === (i === q.correct), `тригонометрия ${e}: вариант ${o}`));
  },
  'trig.identity': q => {
    const s = segs(q.q), given = ev(s[1].split('=')[1]), q2 = s[2].includes('\\frac{\\pi}{2};');
    const sin = s[1].includes('sin') ? given : Math.sqrt(1 - given * given), cos = s[1].includes('cos') ? given : (q2 ? -1 : 1) * Math.sqrt(1 - given * given);
    const exp = s[0].includes('cos') ? cos : s[0].includes('sin') ? sin : sin / cos;
    expect(near(corr(q), exp), `тождество: ожидалось ${exp}`);
  },
  'trig.rad': q => {
    const s = first(q.q), toRad = s.includes('circ');
    const val = toRad ? (+s.match(/\d+/)[0] * Math.PI) / 180 : ev(s);
    const o = first(q.options[q.correct]), ov = toRad ? ev(o) : (+o.match(/\d+/)[0] * Math.PI) / 180;
    expect(near(ov, val), 'градусы/радианы');
  },
  'log.eq': q => {
    const m = first(q.q).match(/\\log_\{(\d+)\}\((.*)\) = (\d+)/);
    expect(near(ev(m[2], { x: corr(q) }), (+m[1]) ** +m[3]), 'логарифмическое уравнение');
  },
  'der.value': q => {
    const s = segs(q.q), fTex = s.find(x => x.startsWith('f(x)')).split('=')[1], c = parsePoly(fTex);
    const x0 = q.q.includes('касательной') ? +s.find(x => x.startsWith('x_0')).split('=')[1] : +s[0].match(/f'\((-?\d+)\)/)[1];
    const d = Object.keys(c).reduce((acc, k) => acc + (k > 0 ? k * c[k] * x0 ** (k - 1) : 0), 0);
    expect(near(corr(q), d), `производная в точке: ожидалось ${d}`);
  },
  'der.extr': q => {
    const c = parsePoly(first(q.q).split('=')[1]), x = corr(q);
    const d1 = 3 * co(c, 3) * x * x + 2 * co(c, 2) * x + co(c, 1), d2 = 6 * co(c, 3) * x + 2 * co(c, 2);
    expect(near(d1, 0) && (q.q.includes('минимума') ? d2 > 0 : d2 < 0), 'экстремум');
  },
  'stat.basic': q => {
    const xs = q.q.split(':')[1].replace(/\.$/, '').split(';').map(Number), s = xs.slice().sort((a, b) => a - b), n = xs.length;
    let exp;
    if (q.q.includes('среднее')) exp = xs.reduce((a, b) => a + b, 0) / n;
    else if (q.q.includes('медиану')) exp = n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2;
    else if (q.q.includes('размах')) exp = s[n - 1] - s[0];
    else { const cnt = {}; xs.forEach(v => (cnt[v] = (cnt[v] || 0) + 1)); const mx = Math.max(...Object.values(cnt)); const modes = Object.keys(cnt).filter(k => cnt[k] === mx); expect(modes.length === 1, 'мода единственна'); exp = +modes[0]; }
    expect(near(corr(q), exp), `статистика: ожидалось ${exp}`);
  },
  'prob.simple': q => { const [tot, fav] = nums(q.q); expect(near(corr(q), fav / tot), 'вероятность'); },
  'prob.dice': q => {
    let exp;
    if (q.q.startsWith('Монету')) {
      const n = q.q.includes('два раза.') || q.q.includes('бросают два') ? 2 : 3, k = q.q.includes('ни разу') ? 0 : ['один', 'два', 'три'].findIndex(w => q.q.includes('ровно ' + w)) + 1;
      let c = 0; for (let m = 0; m < 2 ** n; m++) if (m.toString(2).split('').filter(b => b === '1').length === k) c++;
      exp = c / 2 ** n;
    } else if (q.q.includes('дважды')) {
      const sNum = +q.q.match(/выпадет (\d+)/)[1]; let c = 0; for (let i = 1; i <= 6; i++) for (let j = 1; j <= 6; j++) if (i + j === sNum) c++; exp = c / 36;
    } else {
      const tests = { 'чётное': v => v % 2 === 0, 'больше 4': v => v > 4, 'меньше 3': v => v < 3, 'шестёрка': v => v === 6, 'кратное 3': v => v % 3 === 0, 'нечётное': v => v % 2 === 1, 'не меньше 2': v => v >= 2 };
      const key = Object.keys(tests).find(k => q.q.includes(k)); exp = [1, 2, 3, 4, 5, 6].filter(tests[key]).length / 6;
    }
    expect(near(corr(q), exp), `кубик/монета: ожидалось ${exp}`);
  },
  'comb.basic': q => {
    const n = nums(q.q)[0];
    let exp;
    if (q.q.includes('полке')) { exp = 1; for (let i = 2; i <= n; i++) exp *= i; }
    else if (q.q.includes('старосту')) exp = n * (n - 1);
    else exp = (n * (n - 1)) / 2;
    expect(corr(q) === exp, `комбинаторика: ожидалось ${exp}`);
  },
  'word.motion': q => {
    const n = nums(q.q);
    const exp = q.q.startsWith('Автобус') ? n[0] * n[1] : q.q.includes('навстречу') ? n[0] / (n[1] + n[2]) : n[1] / (n[2] - n[0]);
    expect(near(corr(q), exp), `движение: ожидалось ${exp}`);
  },
  'word.work': q => { const [a, b] = nums(q.q); expect(near(corr(q), (a * b) / (a + b)), 'совместная работа'); },
  'lin.word': q => {
    const n = nums(q.q), x = corr(q);
    if (q.q.startsWith('Задумали')) expect(n[0] * x + n[1] === n[2], 'задумали число');
    else if (q.q.includes('последовательных')) expect(3 * x + 3 === n[0], 'три числа');
    else if (q.q.includes('классах')) expect(2 * x + n[1] === n[0], 'классы');
    else expect(2 * (2 * x + n[1]) === n[0], 'периметр');
  }
};
function identity(q) {
  const e = first(q.q), v = (e.match(/[a-z]/) || ['x'])[0];
  const at = (t, x) => ev(t, { [v]: x });
  q.options.forEach((o, i) => {
    const same = [1.3, -2.7, 4.1].every(x => near(at(first(o), x), at(e, x)));
    expect(same === (i === q.correct), `тождество ${e} и вариант ${o}`);
  });
}

/* ---------- структура ---------- */
const BAD = /NaN|undefined|Infinity|null|\[object/;
const CTRL = /[\u0000-\u0008\u000b\u000c\u000e-\u001f]/;
const BARE = /(?<![\\a-zA-Z])(frac|cdot|sqrt|circ|angle|alpha|approx|sys|times|text|pi|le|ge|sin|cos|tg|log|lg)(?![a-zA-Z])/;
function textOk(s, where) {
  expect(typeof s === 'string' && s.trim() !== '', `${where}: пустой текст`);
  expect(!BAD.test(s), `${where}: «${s}»`);
  expect(!CTRL.test(s), `${where}: управляющий символ в «${JSON.stringify(s)}»`);
  expect((s.match(/\$/g) || []).length % 2 === 0, `${where}: непарные $ в «${s}»`);
  for (const m of segs(s)) {
    let d = 0;
    for (const ch of m) { if (ch === '{') d++; if (ch === '}') d--; expect(d >= 0, `${where}: скобки в ${m}`); }
    expect(d === 0, `${where}: скобки в ${m}`);
    expect(!BARE.test(m), `${where}: команда без \\ в «${m}»`);
  }
  const h = fmt.html(s);
  expect(!/<script|on\w+=/i.test(h), `${where}: опасный HTML`);
  expect(fmt.plain(s).trim() !== '', `${where}: пустой plain`);
}
function structural(q, where) {
  expect(q && (q.type === 'choice' || q.type === 'input'), `${where}: тип`);
  textOk(q.q, where + ' вопрос');
  textOk(q.explain, where + ' решение');
  if (q.type === 'choice') {
    expect(Array.isArray(q.options) && q.options.length >= 2 && q.options.length <= 6, `${where}: число вариантов ${q.options && q.options.length}`);
    q.options.forEach((o, i) => textOk(o, `${where} вариант ${i}`));
    expect(new Set(q.options).size === q.options.length, `${where}: одинаковые варианты ${JSON.stringify(q.options)}`);
    expect(Number.isInteger(q.correct) && q.correct >= 0 && q.correct < q.options.length, `${where}: индекс ответа`);
    expect(gen.check(q, q.correct) && !gen.check(q, (q.correct + 1) % q.options.length), `${where}: check() для выбора`);
  } else {
    const v = gen.parseNum(q.answer);
    expect(Number.isFinite(v), `${where}: ответ не число «${q.answer}»`);
    expect(gen.check(q, q.answer) && gen.check(q, String(q.answer).replace('.', ',')), `${where}: check() не принимает свой ответ`);
    expect(!gen.check(q, String(v + 1)), `${where}: check() принимает неверный ответ`);
  }
  if (q.fig) expect(/^<svg class="fig"/.test(q.fig) && !/<script|on\w+=/i.test(q.fig), `${where}: рисунок`);
}

for (const g of gen.list()) {
  test(`${g.id} — ${g.title}`, () => {
    for (let s = 1; s <= SEEDS; s++) {
      const where = `${g.id} #${s}`;
      const q = gen.make(g.id, gen.rng(s * 7919 + 13));
      structural(q, where);
      const sem = SEM[g.id];
      if (sem) {
        try { sem(q); } catch (e) { throw new Error(`${where}: ${e.message}\n${JSON.stringify(q, null, 1)}`); }
      }
    }
  });
}

test('у каждого генератора есть смысловая проверка или он табличный', () => {
  const tableOnly = new Set(['der.table']);
  const missing = gen.list().map(g => g.id).filter(id => !SEM[id] && !tableOnly.has(id));
  expect(missing.length === 0, 'нет проверки: ' + missing.join(', '));
});

test('проверка ответов: разные формы записи', () => {
  const q = { type: 'input', answer: '0.25' };
  for (const s of ['0,25', '0.25', '1/4', ' 0,250 ', '25%'.replace('25%', '0,25')]) expect(gen.check(q, s), 'должно приниматься: ' + s);
  expect(gen.check({ type: 'input', answer: '-3' }, '−3'), 'минус-юникод');
  expect(gen.check({ type: 'input', answer: '12' }, 'x = 12'), 'x = 12');
  expect(gen.check({ type: 'input', answer: '45' }, '45%'), '45%');
  expect(gen.check({ type: 'input', answer: '24' }, '24 см'), 'единицы измерения');
  expect(gen.check({ type: 'input', answer: '1.5' }, '1 1/2'), 'смешанное число');
  expect(gen.check({ type: 'input', answer: '12300' }, '12 300'), 'пробел в числе');
  expect(!gen.check({ type: 'input', answer: '12' }, ''), 'пустой ответ');
  expect(!gen.check({ type: 'input', answer: '12' }, '13'), 'неверный ответ');
  expect(gen.check({ type: 'input', answer: 'Москва', accept: ['москва'] }, 'МОСКВА'), 'текстовый ответ');
});

test('формулы: HTML экранируется', () => {
  const h = fmt.html('<img src=x onerror=alert(1)> $\\frac{<b>}{2}$');
  expect(!h.includes('<img') && !h.includes('<b>'), h);
  expect(fmt.plain('$2\\frac{1}{3} + \\sqrt{16} - x^{2}$') === '2 1/3 + √16 − x²', fmt.plain('$2\\frac{1}{3} + \\sqrt{16} - x^{2}$'));
  expect(fmt.plain('$\\frac{a + 1}{2}$') === '(a + 1)/2', fmt.plain('$\\frac{a + 1}{2}$'));
});

test('быстрые примеры для игр', () => {
  const r = gen.rng(42);
  for (const mode of ['add', 'sub', 'mul', 'div', 'mix', 'eq', 'sq']) {
    for (let L = 1; L <= 10; L++) {
      for (let k = 0; k < 60; k++) {
        const p = gen.quick(mode, L, r);
        expect(Number.isInteger(p.answer) && p.answer >= 0, `${mode} L${L}: ответ ${p.answer}`);
        const js = p.text.replace(/×|·/g, '*').replace(/:/g, '/').replace(/−/g, '-').replace(/(\d+)²/, '($1**2)').replace(/√(\d+)/, 'Math.sqrt($1)');
        if (js.includes('x')) { const [L0, R0] = js.split('='); expect(near(Function('x', 'return ' + L0)(p.answer), Function('return ' + R0)()), p.text); }
        else expect(near(Function('return ' + js)(), p.answer), `${p.text} ≠ ${p.answer}`);
      }
      const s = gen.statement(mode === 'eq' ? 'add' : mode, L, r);
      expect(typeof s.truth === 'boolean' && s.text.includes('='), 'утверждение');
    }
  }
});
