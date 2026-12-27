/* Проверка банка тестов, «Задачи дня», хранилища и кодов отправки.
   Запуск:  node --test tests/site.test.js                                        */
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fmt = require('../js/fmt.js');
const gen = require('../js/gen.js');
const bank = require('../js/bank.js');
require('../js/store.js');
require('../js/share.js');
globalThis.qrcode = require('../vendor/qrcode.js');
const { store, share } = globalThis.MS;

const balanced = s => (String(s).match(/(?<!\\)\$/g) || []).length % 2 === 0;

test('банк: все тесты ссылаются на существующие генераторы и собираются', () => {
  const ids = new Set();
  for (const t of bank.tests) {
    assert.ok(!ids.has(t.id), 'повтор id ' + t.id); ids.add(t.id);
    assert.ok(/^[a-z0-9]+$/.test(t.id), 'id должен быть простым: ' + t.id);
    assert.ok(t.title && t.desc && t.minutes > 0, t.id);
    assert.ok(t.grades[0] >= 5 && t.grades[1] <= 11 && t.grades[0] <= t.grades[1], t.id);
    for (const [g, n] of t.items) { assert.ok(gen.gens[g], t.id + ': нет генератора ' + g); assert.ok(n > 0); }
    for (let seed = 1; seed <= 30; seed++) {
      const qs = bank.build(t, seed * 7919);
      assert.strictEqual(qs.length, bank.count(t), t.id);
      for (const q of qs) {
        assert.ok(q.q && balanced(q.q), t.id + ' ' + q.gen);
        assert.ok(q.type === 'choice' ? q.options.length >= 2 && q.correct >= 0 && q.correct < q.options.length : String(q.answer) !== '', t.id);
      }
    }
    // один и тот же seed — один и тот же вариант
    assert.deepStrictEqual(bank.build(t, 42), bank.build(t, 42));
  }
  assert.strictEqual(bank.gradeLabel([5, 5]), '5 класс');
  assert.strictEqual(bank.gradeLabel([7, 9]), '7–9 класс');
  assert.ok(bank.tests.length >= 25);
});

test('банк: тест учителя — перемешивание вариантов сохраняет верный ответ, fig удаляется', () => {
  const t = {
    shuffle: true,
    questions: [
      { type: 'choice', q: 'Сколько будет $2 + 2$?', options: ['3', '4', '5', '22'], correct: 1, fig: '<svg onload=alert(1)>' },
      { type: 'input', q: 'Найдите $x$: $x + 1 = 3$', answer: '2' },
      { type: 'gen', gen: 'lin.basic' },
      { type: 'gen', gen: 'нет.такого' }
    ]
  };
  for (let seed = 1; seed < 50; seed++) {
    const qs = bank.build(t, seed);
    assert.strictEqual(qs.length, 3);
    const c = qs.find(q => q.type === 'choice' && !q.gen);
    assert.strictEqual(c.options[c.correct], '4');
    assert.ok(!('fig' in c));
  }
  assert.strictEqual(t.questions[0].correct, 1, 'исходный тест не меняется');
});

test('задача дня: 30 задач, числовые ответы, корректная разметка', () => {
  assert.strictEqual(bank.daily.length, 30);
  for (const d of bank.daily) {
    assert.ok(Number.isFinite(d.a), d.q);
    assert.ok(balanced(d.q) && balanced(d.s), d.q);
    for (const s of [d.q, d.s]) {
      const h = fmt.html(s);
      assert.ok(!/undefined|NaN|\\[a-z]/i.test(h), 'разметка: ' + h);
      assert.ok(!/\\[a-z]/i.test(fmt.plain(s)), 'текст: ' + fmt.plain(s));
    }
    assert.ok(gen.check({ type: 'input', answer: String(d.a) }, String(d.a)));
  }
  const a = bank.todayProblem(new Date(2026, 0, 1, 0, 5)), b = bank.todayProblem(new Date(2026, 0, 1, 23, 55));
  assert.strictEqual(a.index, b.index, 'в течение суток задача одна');
  assert.notStrictEqual(bank.todayProblem(new Date(2026, 0, 2)).index, a.index);
});

test('хранилище: настройки, оценки, журнал, тесты, рекорды, копия', () => {
  const s = store.settings();
  assert.strictEqual(s.name, 'Diyor');
  assert.strictEqual(store.grade(95), 5); assert.strictEqual(store.grade(90), 5);
  assert.strictEqual(store.grade(70), 4); assert.strictEqual(store.grade(50), 3); assert.strictEqual(store.grade(49.9), 2);
  store.saveSettings(Object.assign(s, { grades: { 5: 85, 4: 65, 3: 40 } }));
  assert.strictEqual(store.grade(86), 5); assert.strictEqual(store.grade(41), 3);

  const r = store.addResult({ name: 'Аня', score: 8, max: 10, date: 1 });
  store.addResult({ id: r.id, name: 'Аня', score: 8, max: 10, date: 1 });
  assert.strictEqual(store.results().length, 1, 'повтор не добавляется');

  store.saveTest({ id: 'a', title: 'A', questions: [] });
  store.saveTest({ id: 'a', title: 'A2', questions: [] });
  assert.strictEqual(store.tests().length, 1); assert.strictEqual(store.test('a').title, 'A2');

  assert.ok(store.setBest('g', 10)); assert.ok(!store.setBest('g', 5)); assert.strictEqual(store.best('g'), 10);
  assert.ok(store.setBest('t', 30, true)); assert.ok(store.setBest('t', 20, true)); assert.strictEqual(store.best('t'), 20);

  const bk = JSON.parse(JSON.stringify(store.backup()));
  store.deleteTest('a'); store.saveResults([]);
  store.restore(bk);
  assert.strictEqual(store.tests().length, 1); assert.strictEqual(store.results().length, 1);
  assert.throws(() => store.restore({ foo: 1 }));
});

test('коды: тест проходит туда и обратно, лишнее отбрасывается', async () => {
  const t = {
    title: 'Дроби — проверочная', grade: '6 класс', desc: 'Короткая проверка', minutes: 15, shuffle: true, mode: 'exam',
    questions: [
      { type: 'choice', q: 'Чему равно $\\frac{1}{2} + \\frac{1}{4}$?', options: ['$\\frac{3}{4}$', '$\\frac{2}{6}$', '$1$'], correct: 0, explain: 'Общий знаменатель 4.', fig: '<svg>' },
      { type: 'input', q: 'Сократите $\\frac{6}{8}$', answer: '3/4', hint: 'Разделите на 2' },
      { type: 'gen', gen: 'frac.addsub' }
    ]
  };
  const code = await share.testCode(t);
  assert.ok(/^T1[zp][A-Za-z0-9-]+$/.test(code), code);
  const back = await share.readTest(code);
  assert.strictEqual(back.title, t.title); assert.strictEqual(back.minutes, 15); assert.strictEqual(back.mode, 'exam');
  assert.strictEqual(back.questions.length, 3);
  assert.strictEqual(back.questions[0].correct, 0); assert.ok(!('fig' in back.questions[0]));
  assert.strictEqual(back.questions[1].answer, '3/4'); assert.strictEqual(back.questions[2].gen, 'frac.addsub');
  assert.strictEqual(back.key, (await share.readTest('https://site.example/#t-' + code)).key, 'ссылка тоже читается');
  await assert.rejects(share.readTest('привет'));

  const bad = share.expandTest({ t: 'X', m: 99999, q: [{ k: 'c', q: 'Q', o: ['a', 'b'], c: 7 }, { k: 'g', g: 'evil' }, { k: 'i', q: '' }, { k: 'c', q: 'one', o: ['a'] }] });
  assert.strictEqual(bad.minutes, 240);
  assert.strictEqual(bad.questions.length, 1); assert.strictEqual(bad.questions[0].correct, 1);
});

test('коды: результат, подпись, поиск кодов в тексте', async () => {
  const r = { name: 'Тимур Каримов', group: '7Б', title: 'Линейная функция', testKey: 'fn7', score: 7, max: 10, date: 1765500000000, time: 612, marks: '1101101101' };
  const code = await share.resultCode(r);
  assert.ok(/^R1[zp][A-Za-z0-9-]+$/.test(code));
  const back = await share.readResult(code);
  assert.strictEqual(back.name, r.name); assert.strictEqual(back.score, 7); assert.strictEqual(back.marks, r.marks);
  assert.strictEqual(back.verified, true);

  const o = await share.unpack(code.slice(2)); o.s = 10;
  const forged = 'R1' + (await share.pack(o));
  assert.strictEqual((await share.readResult(forged)).verified, false, 'подделка заметна');

  // завышенный балл в поддельном коде не даёт больше 100 %
  const crazy = await share.readResult('R1' + (await share.pack({ n: 'X', t: 'T', s: 99, m: 5, a: '1111111111', d: 1 })));
  assert.strictEqual(crazy.max, 5);
  assert.strictEqual(crazy.score, 5);
  assert.strictEqual(crazy.marks, '11111');
  const neg = await share.readResult('R1' + (await share.pack({ n: 'Y', s: -3, m: 0 })));
  assert.strictEqual(neg.score, 0);
  assert.strictEqual(neg.max, 1);

  const text = 'Вот мой результат: ' + code + '\nи ещё ' + forged + ' спасибо!';
  assert.deepStrictEqual(share.findCodes(text, 'R'), [code, forged]);
  assert.deepStrictEqual(share.findCodes('нет кодов', 'R'), []);
});

test('ссылки: QR-код и Telegram', () => {
  const svg = share.qrSvg('https://example.org/#t-T1zABCDEF');
  assert.ok(svg.startsWith('<svg class="qr"') && svg.includes('<path d="M'));
  assert.strictEqual(share.qrSvg('x'.repeat(5000)), '', 'слишком длинный текст — без QR');
  const tg = share.telegram('Мой результат', 'https://example.org/');
  assert.ok(tg.startsWith('https://t.me/share/url?url=https%3A%2F%2Fexample.org%2F&text='));
});
