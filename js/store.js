/* Хранение данных в браузере (localStorage). Если хранилище недоступно — работаем в памяти. */
(function (root) {
  'use strict';
  const MS = root.MS = root.MS || {};
  const P = 'mdiyor.';
  const mem = {};
  let ok = true;
  try { const k = P + '__t'; root.localStorage.setItem(k, '1'); root.localStorage.removeItem(k); } catch (e) { ok = false; }

  function get(k, def) {
    try {
      const v = ok ? root.localStorage.getItem(P + k) : mem[k];
      return v == null ? def : JSON.parse(v);
    } catch (e) { return def; }
  }
  function set(k, v) {
    const s = JSON.stringify(v);
    mem[k] = s;
    if (!ok) return true;
    try { root.localStorage.setItem(P + k, s); return true; } catch (e) { return false; }
  }
  function del(k) { delete mem[k]; try { if (ok) root.localStorage.removeItem(P + k); } catch (e) { /* нет доступа */ } }

  const DEFAULTS = {
    name: 'Diyor', role: 'Учитель математики', bio: '', school: '', telegram: '', phone: '', email: '',
    siteUrl: '', grades: { 5: 90, 4: 70, 3: 50 }, pin: '', photo: ''
  };
  const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);

  const store = {
    ok, get, set, del, uid,
    settings() { const s = Object.assign({}, DEFAULTS, get('settings', {})); s.grades = Object.assign({}, DEFAULTS.grades, s.grades); return s; },
    saveSettings(s) { return set('settings', s); },
    grade(pct, s) { s = s || store.settings(); return pct >= s.grades[5] ? 5 : pct >= s.grades[4] ? 4 : pct >= s.grades[3] ? 3 : 2; },

    // результаты тестов (журнал)
    results() { return get('results', []); },
    addResult(r) { const a = store.results(); r.id = r.id || uid(); if (!a.some(x => x.id === r.id)) a.unshift(r); set('results', a.slice(0, 3000)); return r; },
    saveResults(a) { return set('results', a); },

    // тесты учителя
    tests() { return get('tests', []); },
    saveTest(t) { const a = store.tests(); t.updated = Date.now(); const i = a.findIndex(x => x.id === t.id); if (i >= 0) a[i] = t; else a.unshift(t); set('tests', a); return t; },
    deleteTest(id) { set('tests', store.tests().filter(x => x.id !== id)); },
    test(id) { return store.tests().find(x => x.id === id) || null; },

    // ученик на этом устройстве
    student() { return get('student', { name: '', group: '' }); },
    saveStudent(s) { set('student', s); },

    // рекорды в играх
    best(key) { return (get('best', {}))[key] || 0; },
    setBest(key, v, lower) { const b = get('best', {}); const old = b[key]; if (old === undefined || (lower ? v < old : v > old)) { b[key] = v; set('best', b); return true; } return false; },

    // незаконченный тест
    attempt() { return get('attempt', null); },
    saveAttempt(a) { if (a) set('attempt', a); else del('attempt'); },

    // резервная копия
    backup() { return { app: 'mdiyor', v: 1, at: Date.now(), settings: get('settings', {}), tests: store.tests(), results: store.results(), best: get('best', {}) }; },
    restore(o) {
      if (!o || o.app !== 'mdiyor') throw new Error('Это не резервная копия этого сайта');
      if (o.settings) set('settings', o.settings);
      if (Array.isArray(o.tests)) { const cur = store.tests(); o.tests.forEach(t => { if (!cur.some(x => x.id === t.id)) cur.push(t); }); set('tests', cur); }
      if (Array.isArray(o.results)) { const cur = store.results(); o.results.forEach(r => { if (!cur.some(x => x.id === r.id)) cur.push(r); }); cur.sort((a, b) => b.date - a.date); set('results', cur); }
      if (o.best) set('best', Object.assign(get('best', {}), o.best));
    }
  };
  MS.store = store;
})(typeof window !== 'undefined' ? window : globalThis);
