/* Кабинет учителя: мои тесты, конструктор, варианты для печати, журнал, профиль. */
(function (root) {
  'use strict';
  const MS = root.MS;
  const doc = root.document;
  const { icon, esc, md, $, $$, plural, pct, toast, modal, confirm, copy, download, fmtDate, fmtDay, fmtTime, framed } = MS.ui;
  const TABS = [['', 'Мои тесты', 'tests'], ['new', 'Конструктор', 'edit'], ['variants', 'Варианты для печати', 'print'], ['journal', 'Журнал', 'list'], ['profile', 'Профиль', 'user']];
  const SNIPS = [['дробь', '$\\frac{a}{b}$'], ['степень', '$x^{2}$'], ['корень', '$\\sqrt{x}$'], ['индекс', '$x_{1}$'], ['·', '$\\cdot$'], ['≤', '$\\le$'], ['≥', '$\\ge$'], ['≠', '$\\ne$'], ['π', '$\\pi$'], ['°', '$^{\\circ}$'], ['система', '$\\sys{x + y = 5}{x - y = 1}$']];
  let unlocked = false;

  /* ---------- вход по PIN ---------- */
  function render(page, sub) {
    const s = MS.store.settings();
    if (s.pin && !unlocked) { lockScreen(page, sub); return null; }
    let m, ctl = null;
    const tab = sub.startsWith('edit-') ? 'new' : sub.startsWith('variants') ? 'variants' : sub;
    page.innerHTML = '<div class="page-head"><div><h1 class="page-title">Кабинет учителя</h1><p class="page-sub">Создавайте свои тесты, отправляйте их ученикам по ссылке или коду, печатайте варианты и собирайте результаты в журнал.</p></div></div>' +
      '<nav class="tabs" aria-label="Разделы кабинета">' + TABS.map(([h, t, ic]) => '<a href="#teacher' + (h ? '-' + h : '') + '"' + (tab === h ? ' aria-current="page"' : '') + '>' + icon(ic) + t + '</a>').join('') + '</nav><div data-tab></div>';
    const box = $('[data-tab]', page);
    if (sub === '') myTests(box);
    else if (sub === 'new') ctl = builder(box, null);
    else if ((m = sub.match(/^edit-([A-Za-z0-9]+)$/))) ctl = builder(box, m[1]);
    else if (sub === 'variants' || sub.startsWith('variants-')) variants(box, sub.slice(9));
    else if (sub === 'journal') journal(box);
    else if (sub === 'profile') profile(box);
    else root.location.replace('#teacher');
    return ctl;
  }
  function lockScreen(page, sub) {
    page.innerHTML = '<form class="card lock" data-lock>' + icon('lock', 'big') + '<h1 class="sec-title">Кабинет учителя</h1><p class="muted">Введите PIN-код, чтобы открыть кабинет.</p>' +
      '<p class="mt"><input type="password" inputmode="numeric" name="pin" maxlength="12" aria-label="PIN-код" autocomplete="off" autofocus></p><p class="mt"><button class="btn primary block" type="submit">Открыть</button></p>' +
      '<p class="small muted mt">PIN защищает от случайных учеников за этим компьютером, но не является настоящей защитой данных.</p></form>';
    const f = $('[data-lock]', page);
    setTimeout(() => f.pin.focus(), 30);
    f.addEventListener('submit', e => {
      e.preventDefault();
      if (f.pin.value === MS.store.settings().pin) { unlocked = true; render(page, sub); }
      else { toast('Неверный PIN', 'x'); f.pin.select(); }
    });
  }

  /* ---------- мои тесты ---------- */
  function howHtml() {
    return '<section class="sec"><div class="sec-head"><h2 class="sec-title">Как это работает</h2></div><ol class="how">' +
      '<li>Создайте тест в <a href="#teacher-new">конструкторе</a>: свои вопросы, задания из банка или всё вместе.</li>' +
      '<li>Нажмите «Поделиться» и отправьте ученикам ссылку, код или QR-код — например, в Telegram-группу класса.</li>' +
      '<li>Ученик проходит тест на своём телефоне или компьютере и получает код результата.</li>' +
      '<li>Ученик присылает вам код, а вы вставляете его в <a href="#teacher-journal">журнал</a> — сразу видно оценку и ошибки.</li></ol></section>';
  }
  function myTests(box) {
    const list = MS.store.tests();
    const nRes = MS.store.results().length;
    box.innerHTML =
      '<div class="stat-tiles"><div class="stat-tile"><b>' + list.length + '</b><span>' + plural(list.length, 'мой тест', 'моих теста', 'моих тестов') + '</span></div>' +
      '<div class="stat-tile"><b>' + MS.bank.tests.length + '</b><span>готовых тестов в банке</span></div>' +
      '<div class="stat-tile"><b>' + MS.gen.list().length + '</b><span>генераторов задач</span></div>' +
      '<div class="stat-tile"><b>' + nRes + '</b><span>' + plural(nRes, 'результат', 'результата', 'результатов') + ' в журнале</span></div></div>' +
      '<section class="sec"><div class="sec-head"><h2 class="sec-title">Мои тесты</h2><div class="row"><button class="btn" data-import>' + icon('download') + 'Добавить по коду</button><a class="btn primary" href="#teacher-new">' + icon('plus') + 'Создать тест</a></div></div>' +
      (list.length ? '<div class="list">' + list.map(t => {
        const n = (t.questions || []).length;
        return '<div class="card list-item"><div class="grow"><b>' + esc(t.title) + '</b><small>' + n + ' ' + plural(n, 'задание', 'задания', 'заданий') + (t.grade ? ' · ' + esc(t.grade) : '') + (t.minutes ? ' · ' + t.minutes + ' мин' : '') + (t.mode === 'exam' ? ' · только контрольная' : '') + ' · изменён ' + fmtDay(t.updated || Date.now()) + '</small></div>' +
          '<div class="row"><button class="btn sm primary" data-share="' + t.id + '">' + icon('share') + 'Поделиться</button>' +
          '<a class="btn sm" href="#test-u-' + t.id + '">' + icon('play') + 'Пройти</a>' +
          '<a class="btn sm" href="#teacher-edit-' + t.id + '">' + icon('edit') + 'Изменить</a>' +
          '<a class="btn sm" href="#teacher-variants-u' + t.id + '">' + icon('print') + 'Печать</a>' +
          '<button class="btn sm icon" data-copy-test="' + t.id + '" aria-label="Копия теста" title="Сделать копию">' + icon('copyplus') + '</button>' +
          '<button class="btn sm icon danger" data-del="' + t.id + '" aria-label="Удалить" title="Удалить">' + icon('trash') + '</button></div></div>';
      }).join('') + '</div>'
        : '<div class="card empty"><p><b>Пока нет своих тестов.</b></p><p class="mt">Соберите первый за пару минут — можно взять задания из банка, и числа будут новыми у каждого ученика.</p><p class="mt"><a class="btn primary" href="#teacher-new">' + icon('plus') + 'Создать тест</a></p></div>') +
      '</section>' +
      '<section class="sec"><div class="sec-head"><h2 class="sec-title">Готовые тесты из банка</h2></div><p class="muted mb">Любой готовый тест тоже можно отправить ученикам или распечатать в нескольких вариантах.</p>' +
      '<div class="list">' + MS.bank.tests.map(t => '<div class="card list-item flat"><div class="grow"><b>' + esc(t.title) + '</b><small>' + MS.bank.gradeLabel(t.grades) + ' · ' + MS.bank.count(t) + ' заданий · ' + t.minutes + ' мин</small></div>' +
        '<div class="row"><button class="btn sm" data-share-bank="' + t.id + '">' + icon('share') + 'Поделиться</button><a class="btn sm" href="#teacher-variants-b' + t.id + '">' + icon('print') + 'Печать</a></div></div>').join('') + '</div></section>' +
      howHtml();
    box.onclick = async e => {
      const t = e.target.closest('button');
      if (!t) return;
      if (t.dataset.share) shareTest(MS.store.test(t.dataset.share));
      else if (t.dataset.shareBank) shareBank(MS.bank.byId(t.dataset.shareBank));
      else if (t.dataset.del) {
        const x = MS.store.test(t.dataset.del);
        if (x && await confirm('Удалить тест?', '«' + x.title + '» будет удалён с этого устройства. Результаты в журнале останутся.', 'Удалить', true)) { MS.store.deleteTest(x.id); toast('Тест удалён', 'trash'); myTests(box); }
      } else if (t.dataset.copyTest) {
        const x = MS.store.test(t.dataset.copyTest);
        if (x) { const c = JSON.parse(JSON.stringify(x)); c.id = MS.store.uid(); c.title = x.title + ' (копия)'; MS.store.saveTest(c); toast('Копия создана', 'copy'); myTests(box); }
      } else if (t.hasAttribute('data-import')) importTest(box);
    };
  }
  async function importTest(box) {
    const v = await modal({
      title: 'Добавить тест по коду', html: '<p>Вставьте код или ссылку на тест — например, от коллеги. Тест появится в списке «Мои тесты», его можно будет изменить.</p><label class="field"><span>Код или ссылка</span><textarea id="imp" rows="3" spellcheck="false"></textarea></label>',
      actions: [{ label: 'Отмена', value: null }, { label: 'Добавить', cls: 'primary', onClick: async (b) => {
        const m = $('#imp', b).value.match(/T1[zp][A-Za-z0-9-]+/);
        if (!m) { toast('Код не найден', 'alert'); return false; }
        try { const t = await MS.share.readTest(m[0]); delete t.key; t.id = MS.store.uid(); MS.store.saveTest(t); toast('Тест добавлен', 'check'); return true; }
        catch (err) { toast('Код повреждён', 'alert'); return false; }
      } }]
    });
    if (v) myTests(box);
  }

  async function shareDialog(title, code, hash) {
    const url = MS.share.link(hash);
    const qrText = url || code;
    const qr = MS.share.qrSvg(qrText);
    const s = MS.store.settings();
    const msg = 'Тест «' + title + '»' + (url ? '' : '. Откройте сайт, нажмите «Код от учителя» и вставьте код:\n' + code);
    modal({
      title: 'Поделиться тестом', wide: true,
      html: '<div class="share-grid"><div class="stack">' +
        (url ? '<div><div class="label">Ссылка на тест</div><div class="codebox" data-url>' + esc(url) + '</div><div class="row mt"><button class="btn primary" data-copy-url>' + icon('link') + 'Скопировать ссылку</button>' +
          '<a class="btn" target="_blank" rel="noopener" href="' + esc(MS.share.telegram('Тест «' + title + '»', url)) + '">' + icon('send') + 'Telegram</a></div></div>'
          : '<div class="note warn">' + icon('info') + ' <b>Ссылка пока недоступна:</b> укажите адрес сайта в <a href="#teacher-profile">профиле</a> (после публикации, например, на GitHub Pages). А пока отправьте ученикам код — они вставят его на главной странице в поле «Код от учителя».</div>') +
        '<div><div class="label">Код теста</div><div class="codebox" data-code>' + esc(code) + '</div><div class="row mt"><button class="btn' + (url ? '' : ' primary') + '" data-copy-code>' + icon('copy') + 'Скопировать код</button>' +
          (url ? '' : '<a class="btn" target="_blank" rel="noopener" href="' + esc(MS.share.telegram(msg, s.siteUrl || code)) + '">' + icon('send') + 'Telegram</a>') + '</div></div>' +
        '</div>' + (qr ? '<div class="stack"><div class="label">QR-код ' + (url ? 'ссылки' : 'кода') + '</div>' + qr + '<button class="btn sm" data-qr-big>' + icon('qr') + 'Показать крупно</button><p class="small muted">Покажите на проекторе — ученики отсканируют камерой.</p></div>' : '') + '</div>' +
        '<p class="small muted">Тест целиком хранится в коде: сервер не нужен. Если измените тест, отправьте новый код.</p>',
      onOpen: b => b.addEventListener('click', e => {
        if (e.target.closest('[data-copy-url]')) copy(url, 'Ссылка скопирована');
        if (e.target.closest('[data-copy-code]')) copy(code, 'Код скопирован');
        if (e.target.closest('[data-qr-big]')) bigQr(qr, title);
      })
    });
  }
  function bigQr(svg, title) {
    modal({ title: title, wide: true, html: '<div class="qr-big">' + svg + '</div><p class="small muted center">Наведите камеру телефона на код.</p>' });
  }
  async function shareTest(t) {
    if (!t) return;
    const code = await MS.share.testCode(t);
    shareDialog(t.title, code, 't-' + code);
  }
  async function shareBank(t) {
    if (!t) return;
    const url = MS.share.link('test-' + t.id);
    const qr = url ? MS.share.qrSvg(url) : '';
    modal({
      title: 'Поделиться тестом', wide: !!qr,
      html: '<p><b>' + esc(t.title) + '</b> · ' + MS.bank.gradeLabel(t.grades) + '</p>' +
        (url ? '<div class="share-grid"><div class="stack"><div class="codebox">' + esc(url) + '</div><div class="row"><button class="btn primary" data-c>' + icon('link') + 'Скопировать ссылку</button><a class="btn" target="_blank" rel="noopener" href="' + esc(MS.share.telegram('Тест «' + t.title + '»', url)) + '">' + icon('send') + 'Telegram</a></div></div>' + (qr ? '<div class="stack">' + qr + '<button class="btn sm" data-qr-big>' + icon('qr') + 'Показать крупно</button></div>' : '') + '</div>'
          : '<div class="note">' + icon('info') + ' Этот тест есть на сайте у всех: ученикам достаточно открыть раздел «Тесты» и выбрать «' + esc(t.title) + '». Чтобы отправлять прямые ссылки, укажите адрес сайта в <a href="#teacher-profile">профиле</a>.</div>'),
      onOpen: b => b.addEventListener('click', e => {
        if (e.target.closest('[data-c]')) copy(url, 'Ссылка скопирована');
        if (e.target.closest('[data-qr-big]')) bigQr(qr, t.title);
      })
    });
  }

  /* ---------- конструктор ---------- */
  function genOptions(sel) {
    const groups = {};
    MS.gen.list().forEach(g => { (groups[g.topic] = groups[g.topic] || []).push(g); });
    return Object.keys(groups).map(t => '<optgroup label="' + esc(t) + '">' + groups[t].map(g => '<option value="' + g.id + '"' + (g.id === sel ? ' selected' : '') + '>' + esc(g.title) + ' (' + MS.bank.gradeLabel(g.grades) + ')</option>').join('') + '</optgroup>').join('');
  }
  function builder(box, id) {
    const orig = id ? MS.store.test(id) : null;
    if (id && !orig) { box.innerHTML = '<div class="card empty">Тест не найден. <a href="#teacher">К списку</a></div>'; return null; }
    const T = orig ? JSON.parse(JSON.stringify(orig)) : { id: MS.store.uid(), title: '', grade: '', desc: '', minutes: 20, shuffle: false, mode: 'any', questions: [] };
    let dirty = false, lastField = null;

    function qHtml(q, i) {
      const head = '<div class="head"><span class="n">' + (i + 1) + '</span>' +
        '<select data-f="type" aria-label="Тип задания"><option value="choice"' + (q.type === 'choice' ? ' selected' : '') + '>Выбор ответа</option><option value="input"' + (q.type === 'input' ? ' selected' : '') + '>Ввод ответа</option><option value="gen"' + (q.type === 'gen' ? ' selected' : '') + '>Задание из банка</option></select>' +
        '<span class="grow"></span>' +
        '<button class="btn sm icon ghost" data-q-up aria-label="Выше" title="Выше"' + (i === 0 ? ' disabled' : '') + '>' + icon('up') + '</button>' +
        '<button class="btn sm icon ghost" data-q-down aria-label="Ниже" title="Ниже"' + (i === T.questions.length - 1 ? ' disabled' : '') + '>' + icon('down') + '</button>' +
        '<button class="btn sm icon ghost" data-q-dup aria-label="Дублировать" title="Дублировать">' + icon('copyplus') + '</button>' +
        '<button class="btn sm icon ghost danger" data-q-del aria-label="Удалить" title="Удалить">' + icon('trash') + '</button></div>';
      let body = '';
      if (q.type === 'gen') {
        const sample = MS.gen.gens[q.gen] ? MS.gen.make(q.gen) : null;
        body = '<label class="field"><span>Генератор задач — у каждого ученика свои числа</span><select data-f="gen">' + genOptions(q.gen) + '</select></label>' +
          (sample ? '<div class="preview"><span class="small muted">Пример: </span>' + md(sample.q) + '</div>' : '');
      } else {
        body = '<label class="field"><span>Условие</span><textarea data-f="q" rows="2" placeholder="Например: Найдите значение выражения $\\frac{3}{4} + \\frac{1}{8}$">' + esc(q.q || '') + '</textarea></label>' +
          '<div class="preview" data-prev>' + (q.q ? md(q.q) : '') + '</div>';
        if (q.type === 'choice') {
          body += '<div class="field"><span>Варианты ответа — отметьте верный</span>' + q.options.map((o, k) =>
            '<div class="opt-edit"><input type="radio" name="c' + i + '" data-f="correct" value="' + k + '"' + (q.correct === k ? ' checked' : '') + ' aria-label="Верный ответ ' + 'АБВГДЕ'[k] + '">' +
            '<input type="text" data-f="opt" data-k="' + k + '" value="' + esc(o) + '" placeholder="Вариант ' + 'АБВГДЕ'[k] + '">' +
            '<button class="btn sm icon ghost" data-opt-del="' + k + '" aria-label="Убрать вариант"' + (q.options.length <= 2 ? ' disabled' : '') + '>' + icon('x') + '</button></div>').join('') +
            (q.options.length < 6 ? '<div><button class="btn sm ghost" data-opt-add>' + icon('plus') + 'Вариант</button></div>' : '') + '</div>';
        } else {
          body += '<div class="form-grid"><label class="field"><span>Правильный ответ</span><input type="text" data-f="answer" value="' + esc(q.answer || '') + '" placeholder="Число: 12, -3, 2,5 или 3/4"></label>' +
            '<label class="field"><span>Подсказка (необязательно)</span><input type="text" data-f="hint" value="' + esc(q.hint || '') + '" placeholder="Видна только в тренировке"></label></div>';
        }
        body += '<label class="field"><span>Объяснение (покажется в разборе)</span><textarea data-f="explain" rows="2">' + esc(q.explain || '') + '</textarea></label>';
      }
      return '<div class="card qedit" data-qi="' + i + '">' + head + body + '</div>';
    }
    function draw() {
      box.innerHTML =
        '<div class="card stack" data-meta>' +
          '<div class="form-grid"><label class="field span-2"><span>Название теста</span><input type="text" data-m="title" maxlength="120" value="' + esc(T.title) + '" placeholder="Например, Проверочная: дроби, 6 класс" required></label>' +
          '<label class="field"><span>Класс</span><input type="text" data-m="grade" maxlength="40" value="' + esc(T.grade) + '" placeholder="6 класс"></label>' +
          '<label class="field"><span>Время, минут (0 — без лимита)</span><input type="number" data-m="minutes" min="0" max="240" value="' + (T.minutes | 0) + '"></label></div>' +
          '<label class="field"><span>Описание для учеников</span><textarea data-m="desc" rows="2" maxlength="600">' + esc(T.desc) + '</textarea></label>' +
          '<div class="row"><label class="check"><input type="checkbox" data-m="shuffle"' + (T.shuffle ? ' checked' : '') + '>Перемешивать задания</label>' +
          '<label class="check"><input type="checkbox" data-m="exam"' + (T.mode === 'exam' ? ' checked' : '') + '>Только контрольная (без подсказок и ответов до конца)</label></div>' +
        '</div>' +
        '<div class="sec-head sec"><h2 class="sec-title">Задания <span class="badge" data-count>' + T.questions.length + '</span></h2>' +
          '<div class="row"><button class="btn sm" data-add="choice">' + icon('plus') + 'Выбор ответа</button><button class="btn sm" data-add="input">' + icon('plus') + 'Ввод ответа</button><button class="btn sm" data-add="gen">' + icon('plus') + 'Из банка</button><button class="btn sm" data-add-topic>' + icon('sheets') + 'Тема целиком</button></div></div>' +
        '<div class="note small mb">' + icon('info') + ' Формулы пишите между знаками <b>$…$</b>: <code>$\\frac{1}{2}$</code> — дробь, <code>$x^{2}$</code> — степень, <code>$\\sqrt{16}$</code> — корень. Кнопки ниже вставляют шаблон в поле, где стоит курсор.' +
          '<div class="snips mt">' + SNIPS.map((s, k) => '<button type="button" data-snip="' + k + '">' + esc(s[0]) + '</button>').join('') + '</div></div>' +
        '<div class="list" data-qs>' + (T.questions.length ? T.questions.map(qHtml).join('') : '<div class="card empty flat">Добавьте первое задание кнопками выше.</div>') + '</div>' +
        '<div class="builder-bar"><div class="row"><button class="btn ghost" data-cancel>Отмена</button><span class="grow"></span>' +
          '<button class="btn" data-preview aria-label="Проверить как ученик">' + icon('eye') + '<span class="hide-sm">Проверить как ученик</span></button><button class="btn primary" data-save>' + icon('check') + 'Сохранить</button></div></div>';
    }
    function redrawQ(i) {
      const el = box.querySelector('[data-qi="' + i + '"]');
      if (el) el.outerHTML = qHtml(T.questions[i], i);
    }
    function redrawAll() {
      $('[data-qs]', box).innerHTML = T.questions.length ? T.questions.map(qHtml).join('') : '<div class="card empty flat">Добавьте первое задание кнопками выше.</div>';
      $('[data-count]', box).textContent = T.questions.length;
    }
    const blank = type => (type === 'choice' ? { type, q: '', options: ['', '', '', ''], correct: 0, explain: '' } : type === 'input' ? { type, q: '', answer: '', explain: '', hint: '' } : { type: 'gen', gen: MS.gen.list()[0].id });

    function validate() {
      const errs = [];
      if (!T.title.trim()) errs.push('Укажите название теста');
      if (!T.questions.length) errs.push('Добавьте хотя бы одно задание');
      T.questions.forEach((q, i) => {
        const n = 'Задание ' + (i + 1) + ': ';
        if (q.type === 'gen') return;
        if (!String(q.q || '').trim()) errs.push(n + 'нет условия');
        if (q.type === 'choice') {
          if (q.options.filter(o => o.trim()).length < 2) errs.push(n + 'нужно минимум два варианта');
          if (!String(q.options[q.correct] || '').trim()) errs.push(n + 'верный вариант пустой');
          const filled = q.options.map(o => o.trim()).filter(Boolean);
          if (new Set(filled).size !== filled.length) errs.push(n + 'есть одинаковые варианты');
        }
        if (q.type === 'input' && !String(q.answer || '').trim()) errs.push(n + 'нет правильного ответа');
        const dollars = (String(q.q || '').match(/(?<!\\)\$/g) || []).length;
        if (dollars % 2) errs.push(n + 'непарный знак $ в условии');
      });
      return errs;
    }
    function cleaned() {
      const t = JSON.parse(JSON.stringify(T));
      t.title = t.title.trim(); t.minutes = Math.max(0, Math.min(240, t.minutes | 0));
      t.questions = t.questions.map(q => {
        if (q.type !== 'choice') return q;
        const keep = q.options.map((o, k) => [o.trim(), k]).filter(x => x[0]);
        return Object.assign({}, q, { options: keep.map(x => x[0]), correct: Math.max(0, keep.findIndex(x => x[1] === q.correct)) });
      });
      return t;
    }
    async function saveIt(silent) {
      const errs = validate();
      if (errs.length) {
        await modal({ title: 'Проверьте тест', html: '<ul>' + errs.slice(0, 8).map(e => '<li>' + esc(e) + '</li>').join('') + '</ul>', actions: [{ label: 'Понятно', cls: 'primary' }] });
        return false;
      }
      MS.store.saveTest(cleaned()); dirty = false;
      if (!silent) toast('Тест сохранён', 'check');
      return true;
    }

    draw();
    box.addEventListener('focusin', e => { if (e.target.matches('textarea[data-f], input[data-f="opt"], input[data-f="answer"], input[data-f="hint"], textarea[data-m]')) lastField = e.target; });
    box.addEventListener('input', e => {
      const t = e.target; dirty = true;
      if (t.dataset.m) {
        if (t.dataset.m === 'exam') T.mode = t.checked ? 'exam' : 'any';
        else if (t.type === 'checkbox') T[t.dataset.m] = t.checked;
        else if (t.dataset.m === 'minutes') T.minutes = Math.max(0, parseInt(t.value, 10) || 0);
        else T[t.dataset.m] = t.value;
        return;
      }
      const card = t.closest('[data-qi]'); if (!card) return;
      const i = +card.dataset.qi, q = T.questions[i], f = t.dataset.f;
      if (f === 'q') { q.q = t.value; const p = $('[data-prev]', card); if (p) p.innerHTML = md(t.value); }
      else if (f === 'opt') q.options[+t.dataset.k] = t.value;
      else if (f === 'correct') q.correct = +t.value;
      else if (f === 'answer' || f === 'hint' || f === 'explain') q[f] = t.value;
    });
    box.addEventListener('change', e => {
      const t = e.target, card = t.closest('[data-qi]');
      if (!card) return;
      const i = +card.dataset.qi, q = T.questions[i];
      if (t.dataset.f === 'type' && t.value !== q.type) {
        const nq = blank(t.value);
        if (q.q && nq.type !== 'gen') nq.q = q.q;
        if (q.explain && nq.type !== 'gen') nq.explain = q.explain;
        if (q.type === 'choice' && nq.type === 'input') nq.answer = q.options[q.correct] || '';
        T.questions[i] = nq; redrawQ(i); dirty = true;
      } else if (t.dataset.f === 'gen') { q.gen = t.value; redrawQ(i); dirty = true; }
    });
    box.addEventListener('click', async e => {
      const b = e.target.closest('button');
      if (!b) return;
      const card = b.closest('[data-qi]'), i = card ? +card.dataset.qi : -1;
      if (b.dataset.add) {
        T.questions.push(blank(b.dataset.add)); dirty = true; redrawAll();
        const last = box.querySelector('[data-qi="' + (T.questions.length - 1) + '"]');
        if (last) { last.scrollIntoView({ behavior: MS.ui.reduced() ? 'auto' : 'smooth', block: 'center' }); const f = last.querySelector('textarea, select'); if (f) try { f.focus({ preventScroll: true }); } catch (err) { /* нет фокуса */ } }
      } else if (b.hasAttribute('data-add-topic')) {
        let pick = null;
        await modal({
          title: 'Добавить тему целиком', html: '<p>Добавит несколько заданий одного типа — у каждого ученика будут свои числа.</p>' +
            '<label class="field"><span>Тема</span><select id="tp">' + genOptions('') + '</select></label><label class="field mt"><span>Сколько заданий</span><input type="number" id="tn" min="1" max="30" value="5"></label>',
          actions: [{ label: 'Отмена', value: null }, { label: 'Добавить', cls: 'primary', onClick: bx => { pick = { g: $('#tp', bx).value, n: Math.max(1, Math.min(30, parseInt($('#tn', bx).value, 10) || 1)) }; } }]
        });
        if (pick) {
          for (let k = 0; k < pick.n; k++) T.questions.push({ type: 'gen', gen: pick.g });
          dirty = true; redrawAll(); toast('Добавлено заданий: ' + pick.n, 'check');
        }
      } else if (b.dataset.snip !== undefined) {
        const s = SNIPS[+b.dataset.snip][1];
        if (!lastField || !box.contains(lastField)) { toast('Сначала поставьте курсор в поле условия или ответа', 'info'); return; }
        const st = lastField.selectionStart || 0, en = lastField.selectionEnd || 0, v = lastField.value;
        lastField.value = v.slice(0, st) + s + v.slice(en);
        lastField.focus(); lastField.selectionStart = lastField.selectionEnd = st + s.length;
        lastField.dispatchEvent(new Event('input', { bubbles: true }));
      } else if (b.hasAttribute('data-q-up') && i > 0) { [T.questions[i - 1], T.questions[i]] = [T.questions[i], T.questions[i - 1]]; dirty = true; redrawAll(); }
      else if (b.hasAttribute('data-q-down') && i < T.questions.length - 1) { [T.questions[i + 1], T.questions[i]] = [T.questions[i], T.questions[i + 1]]; dirty = true; redrawAll(); }
      else if (b.hasAttribute('data-q-dup')) { T.questions.splice(i + 1, 0, JSON.parse(JSON.stringify(T.questions[i]))); dirty = true; redrawAll(); }
      else if (b.hasAttribute('data-q-del')) { T.questions.splice(i, 1); dirty = true; redrawAll(); }
      else if (b.hasAttribute('data-opt-add')) { T.questions[i].options.push(''); redrawQ(i); }
      else if (b.dataset.optDel !== undefined) {
        const q = T.questions[i], k = +b.dataset.optDel;
        q.options.splice(k, 1);
        if (q.correct === k) q.correct = 0; else if (q.correct > k) q.correct--;
        redrawQ(i);
      } else if (b.hasAttribute('data-save')) { if (await saveIt()) root.location.hash = 'teacher'; }
      else if (b.hasAttribute('data-cancel')) {
        if (dirty && !(await confirm('Выйти без сохранения?', 'Изменения в тесте будут потеряны.', 'Выйти', true))) return;
        dirty = false; root.location.hash = 'teacher';
      }
      else if (b.hasAttribute('data-preview')) { if (await saveIt(true)) root.location.hash = 'test-u-' + T.id; }
    });
    const beforeUnload = e => { if (dirty) { e.preventDefault(); e.returnValue = ''; } };
    root.addEventListener('beforeunload', beforeUnload);
    return { destroy() { root.removeEventListener('beforeunload', beforeUnload); if (dirty && validate().length === 0) { MS.store.saveTest(cleaned()); toast('Изменения сохранены', 'check'); } } };
  }

  /* ---------- варианты для печати ---------- */
  function variants(box, pre) {
    const own = MS.store.tests();
    const sel = pre || 'b' + MS.bank.tests[0].id;
    box.innerHTML = '<div class="card stack no-print"><div class="form-grid">' +
      '<label class="field span-2"><span>Тест</span><select id="v-test">' +
        (own.length ? '<optgroup label="Мои тесты">' + own.map(t => '<option value="u' + t.id + '"' + (sel === 'u' + t.id ? ' selected' : '') + '>' + esc(t.title) + '</option>').join('') + '</optgroup>' : '') +
        '<optgroup label="Готовые тесты">' + MS.bank.tests.map(t => '<option value="b' + t.id + '"' + (sel === 'b' + t.id ? ' selected' : '') + '>' + esc(t.title) + ' — ' + MS.bank.gradeLabel(t.grades) + '</option>').join('') + '</optgroup></select></label>' +
      '<label class="field"><span>Сколько вариантов</span><input type="number" id="v-n" min="1" max="30" value="4"></label></div>' +
      '<div class="row"><label class="check"><input type="checkbox" id="v-key" checked>Лист с ответами для учителя</label><label class="check"><input type="checkbox" id="v-opts" checked>Варианты ответов в заданиях с выбором</label></div>' +
      '<div class="row"><button class="btn primary" data-gen>' + icon('refresh') + 'Сгенерировать</button><button class="btn" data-print>' + icon('print') + 'Печать</button><button class="btn" data-copy-text>' + icon('copy') + 'Скопировать текстом</button></div>' +
      '<p class="small muted">В каждом варианте задания одного типа, но с разными числами — списать у соседа не получится. Нажмите «Сгенерировать» ещё раз, чтобы получить новые числа.</p></div>' +
      '<div class="variant-preview mt" data-vp></div>';
    let data = null;
    function getTest() {
      const v = $('#v-test', box).value;
      return v[0] === 'u' ? MS.store.test(v.slice(1)) : MS.bank.byId(v.slice(1));
    }
    function gen() {
      const t = getTest(); if (!t) return;
      const n = Math.max(1, Math.min(30, parseInt($('#v-n', box).value, 10) || 1));
      const base = MS.gen.newSeed();
      data = { t, vars: Array.from({ length: n }, (_, k) => MS.bank.build(t, (base + k * 7919) >>> 0)) };
      const showOpts = $('#v-opts', box).checked, key = $('#v-key', box).checked;
      const html = data.vars.map((qs, k) => '<section class="pv"><div class="pv-head"><h3>' + esc(t.title) + '</h3><span class="v">Вариант ' + (k + 1) + '</span></div>' +
        '<div class="pv-name"><span>Фамилия, имя</span><span>Класс</span><span>Дата</span></div><ol>' +
        qs.map(q => '<li>' + md(q.q) + (q.fig || '') + (q.type === 'choice' && showOpts ? '<div class="opts-p">' + q.options.map((o, j) => '<span>' + 'АБВГДЕЖЗ'[j] + ') ' + md(o) + '</span>').join('') + '</div>' : '') +
          '<span class="ans-line">Ответ: ______________</span></li>').join('') + '</ol></section>').join('') +
        (key ? '<section class="pv-key"><h3>Ответы — ' + esc(t.title) + '</h3><table><thead><tr><th>Вариант</th>' + data.vars[0].map((_, j) => '<th>' + (j + 1) + '</th>').join('') + '</tr></thead><tbody>' +
          data.vars.map((qs, k) => '<tr><th>' + (k + 1) + '</th>' + qs.map(q => '<td>' + (q.type === 'choice' && showOpts ? 'АБВГДЕЖЗ'[q.correct] : MS.quiz.correctHtml(q)) + '</td>').join('') + '</tr>').join('') + '</tbody></table></section>' : '');
      $('[data-vp]', box).innerHTML = html;
      $('#print-root').innerHTML = html;
    }
    function asText() {
      if (!data) gen();
      const P = MS.fmt.plain, showOpts = $('#v-opts', box).checked;
      const ansText = q => (q.type === 'choice' ? (showOpts ? 'АБВГДЕЖЗ'[q.correct] + ') ' : '') + P(q.options[q.correct]) : String(q.answer));
      let out = data.vars.map((qs, k) => data.t.title + ' — Вариант ' + (k + 1) + '\nФамилия, имя: ____________  Класс: ____\n\n' +
        qs.map((q, j) => (j + 1) + '. ' + P(q.q) + (q.fig ? ' [см. чертёж]' : '') + (q.type === 'choice' && showOpts ? '\n   ' + q.options.map((o, i) => 'АБВГДЕЖЗ'[i] + ') ' + P(o)).join('   ') : '')).join('\n') + '\n').join('\n' + '-'.repeat(40) + '\n\n');
      if ($('#v-key', box).checked) out += '\n' + '='.repeat(40) + '\nОТВЕТЫ\n' + data.vars.map((qs, k) => 'Вариант ' + (k + 1) + ': ' + qs.map((q, j) => (j + 1) + ') ' + ansText(q)).join('; ')).join('\n') + '\n';
      return out;
    }
    gen();
    box.addEventListener('change', e => { if (e.target.matches('select, input')) gen(); });
    box.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      if (b.hasAttribute('data-gen')) gen();
      else if (b.hasAttribute('data-copy-text')) copy(asText(), 'Варианты скопированы — вставьте в Word или Google Документы');
      else if (b.hasAttribute('data-print')) {
        if (!data) gen();
        if (framed) {
          modal({ title: 'Печать', html: '<p>В режиме предпросмотра печать недоступна. Откройте сайт в отдельной вкладке браузера и нажмите «Печать» ещё раз — или скопируйте варианты текстом и распечатайте из Word.</p>',
            actions: [{ label: 'Скопировать текстом', icon: 'copy', onClick: () => { copy(asText()); } }, { label: 'Закрыть', cls: 'primary' }] });
          return;
        }
        doc.body.classList.add('print-variants');
        const done = () => { doc.body.classList.remove('print-variants'); root.removeEventListener('afterprint', done); };
        root.addEventListener('afterprint', done);
        try { root.print(); } catch (err) { done(); }
        setTimeout(done, 60000);
      }
    });
  }

  /* ---------- журнал ---------- */
  const J = { test: '', group: '', q: '' };
  function journal(box) {
    const all = MS.store.results();
    const tests = [...new Set(all.map(r => r.title))].sort((a, b) => a.localeCompare(b, 'ru'));
    const groups = [...new Set(all.map(r => r.group).filter(Boolean))].sort((a, b) => a.localeCompare(b, 'ru', { numeric: true }));
    if (J.test && !tests.includes(J.test)) J.test = '';
    if (J.group && !groups.includes(J.group)) J.group = '';
    box.innerHTML =
      '<section class="card stack"><h2 class="sec-title">Добавить результаты</h2>' +
        '<p class="muted">Вставьте сообщения учеников с кодами результатов — можно сразу несколько, вместе с текстом. Коды найдутся сами.</p>' +
        '<textarea id="j-in" rows="3" spellcheck="false" placeholder="Например: Алина Каримова — «Дроби»: 8 из 10… R1z…"></textarea>' +
        '<div class="row"><button class="btn primary" data-import>' + icon('plus') + 'Добавить в журнал</button><span class="small muted">Результаты тестов, пройденных на этом устройстве, попадают сюда автоматически.</span></div></section>' +
      '<section class="sec">' +
        (all.length ? '' : '<div class="card empty"><p><b>Журнал пуст.</b></p><p class="mt">Когда ученики пришлют коды результатов, вставьте их в поле выше.</p></div>') +
        (all.length ? '<div class="filters"><select id="j-test" aria-label="Тест"><option value="">Все тесты</option>' + tests.map(t => '<option' + (t === J.test ? ' selected' : '') + '>' + esc(t) + '</option>').join('') + '</select>' +
          '<select id="j-group" aria-label="Класс"><option value="">Все классы</option>' + groups.map(g => '<option' + (g === J.group ? ' selected' : '') + '>' + esc(g) + '</option>').join('') + '</select>' +
          '<label class="search">' + icon('search') + '<input type="search" id="j-q" placeholder="Поиск ученика" value="' + esc(J.q) + '" aria-label="Поиск ученика"></label></div>' +
          '<div data-jbody></div>' : '') +
      '</section>';
    if (all.length) {
      ['j-test', 'j-group'].forEach(idn => $('#' + idn, box).addEventListener('change', e => { J[idn === 'j-test' ? 'test' : 'group'] = e.target.value; body(); }));
      $('#j-q', box).addEventListener('input', e => { J.q = e.target.value; body(); });
      body();
    }
    function rows() {
      const q = J.q.trim().toLowerCase();
      return MS.store.results().filter(r => (!J.test || r.title === J.test) && (!J.group || r.group === J.group) && (!q || (r.name || '').toLowerCase().includes(q)));
    }
    function body() {
      const rs = rows(), el = $('[data-jbody]', box);
      if (!el) return;
      const ps = rs.map(r => pct(r.score, r.max)), gs = ps.map(p => MS.store.grade(p));
      const avg = ps.length ? Math.round(ps.reduce((a, b) => a + b, 0) / ps.length) : 0;
      const avgGrade = gs.length ? (gs.reduce((a, b) => a + b, 0) / gs.length).toFixed(1).replace('.', ',') : '—';
      const dist = [5, 4, 3, 2].map(g => gs.filter(x => x === g).length);
      const maxD = Math.max(1, ...dist);
      // слабые задания: по одному тесту, если выбран
      let weak = '';
      if (J.test && rs.length) {
        const len = Math.max(...rs.map(r => r.marks.length));
        const miss = Array.from({ length: len }, (_, j) => rs.filter(r => r.marks[j] === '0').length);
        const top = miss.map((m, j) => [m, j]).filter(x => x[0] > 0).sort((a, b) => b[0] - a[0]).slice(0, 5);
        if (top.length) weak = '<div class="card"><h3>Чаще всего ошибаются</h3><p class="small muted mb">Номера заданий в тесте «' + esc(J.test) + '»</p><div class="dist">' +
          top.map(([m, j]) => '<div class="dist-row" title="Задание ' + (j + 1) + ': ошиблись ' + m + ' из ' + rs.length + '"><span class="g n">№' + (j + 1) + '</span><span class="track"><i data-frac="' + (m / rs.length) + '"></i><span class="tip">' + Math.round(m / rs.length * 100) + '%</span></span></div>').join('') + '</div></div>';
      }
      el.innerHTML =
        '<div class="stat-tiles mb"><div class="stat-tile"><b>' + rs.length + '</b><span>' + plural(rs.length, 'результат', 'результата', 'результатов') + '</span></div>' +
          '<div class="stat-tile"><b>' + avg + '%</b><span>средний процент</span></div><div class="stat-tile"><b>' + avgGrade + '</b><span>средняя оценка</span></div>' +
          '<div class="stat-tile"><b>' + new Set(rs.map(r => (r.name || '').toLowerCase())).size + '</b><span>учеников</span></div></div>' +
        '<div class="home-grid mb"><div class="card"><h3>Распределение оценок</h3><p class="small muted mb">Сколько работ получили каждую оценку</p><div class="dist" role="list">' +
          [5, 4, 3, 2].map((g, k) => '<div class="dist-row" role="listitem" title="Оценка ' + g + ': ' + dist[k] + ' ' + plural(dist[k], 'работа', 'работы', 'работ') + (rs.length ? ' (' + Math.round(dist[k] / rs.length * 100) + '%)' : '') + '"><span class="g">' + g + '</span>' +
            '<span class="track"><i data-frac="' + (dist[k] / maxD) + '"></i><span class="tip">' + dist[k] + '</span></span></div>').join('') + '</div></div>' +
          (weak || (J.test ? '<div class="card"><h3>Ошибок нет</h3><p class="muted">В выбранных работах все задания решены верно.</p></div>' : '<div class="card"><h3>Совет</h3><p class="muted">Выберите один тест в фильтре — появится список заданий, в которых ученики ошибаются чаще всего.</p></div>')) + '</div>' +
        '<div class="row mb"><button class="btn sm" data-csv>' + icon('download') + (framed ? 'Скопировать для Excel' : 'Скачать CSV') + '</button><button class="btn sm" data-tsv>' + icon('copy') + 'Скопировать таблицу</button><span class="grow"></span><button class="btn sm danger" data-clear>' + icon('trash') + 'Очистить журнал</button></div>' +
        (rs.length ? '<div class="table-wrap"><table class="tbl"><thead><tr><th>Ученик</th><th>Класс</th><th>Тест</th><th class="num">Баллы</th><th class="num">%</th><th>Оценка</th><th>Задания</th><th>Дата</th><th>Время</th><th></th></tr></thead><tbody>' +
          rs.map(r => {
            const p = pct(r.score, r.max);
            return '<tr><td><b>' + esc(r.name || 'Без имени') + '</b>' + (r.source === 'code' ? (r.verified ? ' <span class="verified" title="Код подлинный">' + icon('shield') + '</span>' : ' <span class="unverified" title="Код был изменён вручную — проверьте результат">' + icon('alert') + '</span>') : '') + '</td>' +
              '<td>' + esc(r.group || '') + '</td><td>' + esc(r.title) + (r.mode === 'train' ? ' <span class="badge grey">тренировка</span>' : '') + '</td>' +
              '<td class="num">' + r.score + '/' + r.max + '</td><td class="num">' + p + '</td><td class="g">' + MS.store.grade(p) + '</td>' +
              '<td><span class="marks" aria-label="Верно ' + r.score + ' из ' + r.max + '">' + String(r.marks || '').split('').map(x => '<i class="' + (x === '1' ? 'y' : '') + '"></i>').join('') + '</span></td>' +
              '<td class="nowrap">' + fmtDate(r.date) + '</td><td class="num">' + fmtTime(r.time || 0) + '</td>' +
              '<td><button class="btn sm icon ghost danger" data-rm="' + esc(r.id) + '" aria-label="Удалить запись" title="Удалить">' + icon('trash') + '</button></td></tr>';
          }).join('') + '</tbody></table></div>' : '<div class="card empty flat">Под фильтр ничего не попало.</div>');
      el.querySelectorAll('[data-frac]').forEach(x => { x.style.width = 'calc((100% - 52px) * ' + Math.max(0, Math.min(1, +x.dataset.frac)) + ')'; });
    }
    function table(sep) {
      const head = ['Ученик', 'Класс', 'Тест', 'Баллы', 'Из', 'Процент', 'Оценка', 'Режим', 'Дата', 'Время, сек', 'Подлинность'];
      const q = v => { v = String(v == null ? '' : v); return sep === ',' && /[",\n;]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v.replace(/[\t\n]/g, ' '); };
      return [head].concat(rows().map(r => [r.name, r.group, r.title, r.score, r.max, pct(r.score, r.max), MS.store.grade(pct(r.score, r.max)), r.mode === 'train' ? 'тренировка' : 'контрольная', fmtDate(r.date), r.time || 0, r.source === 'code' ? (r.verified ? 'да' : 'код изменён') : 'это устройство']))
        .map(row => row.map(q).join(sep)).join('\n');
    }
    box.onclick = async e => {
      const b = e.target.closest('button'); if (!b) return;
      if (b.hasAttribute('data-import')) {
        const txt = $('#j-in', box).value, codes = MS.share.findCodes(txt, 'R');
        if (!codes.length) { toast('Коды результатов не найдены', 'alert'); return; }
        let added = 0, dup = 0, bad = 0, forged = 0;
        const have = new Set(MS.store.results().map(r => r.id));
        for (const c of codes) {
          try {
            const r = await MS.share.readResult(c);
            if (have.has(r.id)) { dup++; continue; }
            if (!r.verified) forged++;
            MS.store.addResult(r); have.add(r.id); added++;
          } catch (err) { bad++; }
        }
        const all = MS.store.results(); all.sort((a, b2) => b2.date - a.date); MS.store.saveResults(all);
        toast('Добавлено: ' + added + (dup ? ', уже были: ' + dup : '') + (bad ? ', повреждены: ' + bad : ''), added ? 'check' : 'info');
        if (forged) modal({ title: 'Внимание', html: '<p>' + forged + ' ' + plural(forged, 'код был изменён', 'кода были изменены', 'кодов были изменены') + ' вручную после прохождения теста. Такие записи отмечены значком ' + icon('alert') + ' — проверьте их.</p>', actions: [{ label: 'Понятно', cls: 'primary' }] });
        journal(box);
      } else if (b.hasAttribute('data-csv')) {
        const csv = '﻿' + table(';');
        if (!download('журнал-' + fmtDay(Date.now()) + '.csv', csv, 'text/csv;charset=utf-8')) copy(table('\t'), 'Таблица скопирована — вставьте в Excel или Google Таблицы');
      } else if (b.hasAttribute('data-tsv')) copy(table('\t'), 'Таблица скопирована — вставьте в Excel или Google Таблицы');
      else if (b.dataset.rm) { MS.store.saveResults(MS.store.results().filter(r => r.id !== b.dataset.rm)); toast('Запись удалена', 'trash'); journal(box); }
      else if (b.hasAttribute('data-clear')) {
        if (await confirm('Очистить журнал?', 'Все результаты будут удалены с этого устройства. Сначала можно сохранить резервную копию в профиле.', 'Очистить', true)) { MS.store.saveResults([]); journal(box); }
      }
    };
  }

  /* ---------- профиль ---------- */
  function profile(box) {
    const s = MS.store.settings();
    box.innerHTML =
      '<form class="card stack" data-prof>' +
        '<h2 class="sec-title">Профиль учителя</h2><p class="muted">Эти данные видны ученикам на главной странице. Всё хранится только в этом браузере.</p>' +
        '<div class="photo-row">' + (s.photo ? '<img class="avatar" src="' + esc(s.photo) + '" alt="">' : '<div class="avatar"><span>' + esc((s.name || 'D').charAt(0).toUpperCase()) + '</span></div>') +
          '<label class="btn">' + icon('upload') + 'Загрузить фото<input type="file" accept="image/*" id="p-photo" class="sr"></label>' + (s.photo ? '<button class="btn ghost danger" type="button" data-nophoto>Убрать фото</button>' : '') + '</div>' +
        '<div class="form-grid">' +
          '<label class="field"><span>Имя</span><input type="text" name="name" maxlength="40" value="' + esc(s.name) + '"></label>' +
          '<label class="field"><span>Кто вы</span><input type="text" name="role" maxlength="60" value="' + esc(s.role) + '"></label>' +
          '<label class="field"><span>Школа</span><input type="text" name="school" maxlength="80" value="' + esc(s.school) + '" placeholder="Необязательно"></label>' +
          '<label class="field"><span>Telegram</span><input type="text" name="telegram" maxlength="40" value="' + esc(s.telegram) + '" placeholder="@username"></label>' +
          '<label class="field"><span>Телефон</span><input type="tel" name="phone" maxlength="30" value="' + esc(s.phone) + '" placeholder="Необязательно"></label>' +
          '<label class="field"><span>Эл. почта</span><input type="email" name="email" maxlength="80" value="' + esc(s.email) + '" placeholder="Необязательно"></label>' +
        '</div>' +
        '<label class="field"><span>О себе</span><textarea name="bio" rows="3" maxlength="600" placeholder="Пара слов для учеников и родителей">' + esc(s.bio) + '</textarea></label>' +
        '<label class="field"><span>Адрес сайта — для ссылок на тесты и QR-кодов</span><input type="url" name="siteUrl" maxlength="200" value="' + esc(s.siteUrl) + '" placeholder="https://имя.github.io/сайт/"></label>' +
        '<h3 class="mt">Оценки</h3><p class="small muted">Минимальный процент верных ответов для каждой оценки.</p>' +
        '<div class="form-grid"><label class="field"><span>«5» — от, %</span><input type="number" name="g5" min="1" max="100" value="' + s.grades[5] + '"></label>' +
          '<label class="field"><span>«4» — от, %</span><input type="number" name="g4" min="1" max="100" value="' + s.grades[4] + '"></label>' +
          '<label class="field"><span>«3» — от, %</span><input type="number" name="g3" min="1" max="100" value="' + s.grades[3] + '"></label></div>' +
        '<h3 class="mt">PIN-код кабинета</h3><p class="small muted">Если за этим компьютером работают ученики, кабинет можно закрыть PIN-кодом. Пусто — без PIN.</p>' +
        '<div class="form-grid"><label class="field"><span>PIN</span><input type="password" name="pin" maxlength="12" inputmode="numeric" value="' + esc(s.pin) + '" autocomplete="new-password"></label></div>' +
        '<div class="row"><button class="btn primary" type="submit">' + icon('check') + 'Сохранить профиль</button></div>' +
      '</form>' +
      '<section class="card stack sec"><h2 class="sec-title">Резервная копия</h2><p class="muted">Тесты, журнал и настройки хранятся в этом браузере. Сохраните копию, чтобы перенести их на другой компьютер или не потерять при очистке браузера.</p>' +
        '<div class="row"><button class="btn" data-backup>' + icon('download') + (framed ? 'Скопировать копию' : 'Скачать копию') + '</button><label class="btn">' + icon('upload') + 'Загрузить из файла<input type="file" accept=".json,application/json" id="p-restore" class="sr"></label><button class="btn" data-paste>' + icon('copy') + 'Вставить текстом</button></div>' +
        '<div class="row mt"><button class="btn danger" data-reset>' + icon('trash') + 'Удалить все данные сайта на этом устройстве</button></div></section>';
    const f = $('[data-prof]', box);
    f.addEventListener('submit', e => {
      e.preventDefault();
      const n = Object.fromEntries(new FormData(f).entries());
      const cur = MS.store.settings();
      const g5 = +n.g5 || 90, g4 = +n.g4 || 70, g3 = +n.g3 || 50;
      if (!(g5 > g4 && g4 > g3)) { toast('Пороги должны убывать: «5» > «4» > «3»', 'alert'); return; }
      let url = (n.siteUrl || '').trim();
      if (url && !/^https?:\/\//i.test(url)) url = 'https://' + url;
      Object.assign(cur, { name: n.name.trim() || 'Diyor', role: n.role.trim(), school: n.school.trim(), telegram: n.telegram.trim(), phone: n.phone.trim(), email: n.email.trim(), bio: n.bio.trim(), siteUrl: url, grades: { 5: g5, 4: g4, 3: g3 }, pin: n.pin });
      MS.store.saveSettings(cur);
      root.dispatchEvent(new Event('mdiyor:settings'));
      toast('Профиль сохранён', 'check');
    });
    box.onchange = async e => {
      if (e.target.id === 'p-photo' && e.target.files[0]) {
        try { const url = await shrink(e.target.files[0], 320); const cur = MS.store.settings(); cur.photo = url; if (!MS.store.saveSettings(cur)) throw new Error('мало места'); toast('Фото обновлено', 'check'); profile(box); }
        catch (err) { toast('Не удалось загрузить фото', 'alert'); }
      }
      if (e.target.id === 'p-restore' && e.target.files[0]) {
        try { restore(JSON.parse(await e.target.files[0].text())); } catch (err) { toast('Файл не подходит', 'alert'); }
      }
    };
    function restore(o) {
      try { MS.store.restore(o); root.dispatchEvent(new Event('mdiyor:settings')); toast('Данные восстановлены', 'check'); profile(box); }
      catch (err) { toast(err.message || 'Не удалось восстановить', 'alert'); }
    }
    box.onclick = async e => {
      const b = e.target.closest('button'); if (!b) return;
      if (b.hasAttribute('data-nophoto')) { const cur = MS.store.settings(); cur.photo = ''; MS.store.saveSettings(cur); profile(box); }
      else if (b.hasAttribute('data-backup')) {
        const txt = JSON.stringify(MS.store.backup());
        if (!download('математика-diyor-копия-' + fmtDay(Date.now()) + '.json', txt, 'application/json')) copy(txt, 'Копия скопирована — сохраните текст в файл');
      } else if (b.hasAttribute('data-paste')) {
        let txt = '';
        await modal({ title: 'Восстановить из текста', html: '<label class="field"><span>Текст резервной копии</span><textarea id="bk" rows="6" spellcheck="false"></textarea></label>',
          actions: [{ label: 'Отмена', value: null }, { label: 'Восстановить', cls: 'primary', onClick: bx => { txt = $('#bk', bx).value.trim(); } }] });
        if (txt) { try { restore(JSON.parse(txt)); } catch (err) { toast('Текст не похож на резервную копию', 'alert'); } }
      } else if (b.hasAttribute('data-reset')) {
        if (await confirm('Удалить всё?', 'Тесты, журнал, рекорды и настройки будут удалены с этого устройства без возможности восстановления.', 'Удалить всё', true)) {
          ['settings', 'tests', 'results', 'best', 'attempt', 'daily', 'received', 'student', 'mute', 'blots-mode', 'sprint-mode', 'pairs-mode'].forEach(MS.store.del);
          unlocked = false; root.dispatchEvent(new Event('mdiyor:settings')); toast('Данные удалены', 'trash'); root.location.hash = 'home';
        }
      }
    };
  }
  function shrink(file, size) {
    return new Promise((resolve, reject) => {
      const img = new Image(), url = URL.createObjectURL(file);
      img.onload = () => {
        const k = Math.min(1, size / Math.min(img.width, img.height)), w = Math.round(img.width * k), h = Math.round(img.height * k), s = Math.min(w, h);
        const c = doc.createElement('canvas'); c.width = c.height = s;
        c.getContext('2d').drawImage(img, (w - s) / 2 / k, (h - s) / 2 / k, s / k, s / k, 0, 0, s, s);
        URL.revokeObjectURL(url);
        resolve(c.toDataURL('image/jpeg', 0.85));
      };
      img.onerror = () => { URL.revokeObjectURL(url); reject(new Error('img')); };
      img.src = url;
    });
  }

  MS.teacher = { render };
})(window);
