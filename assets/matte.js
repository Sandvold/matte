// Matteportalen: steg-for-steg-eksempler og skrevne svar. Alt innhold ligger også som vanlig HTML (for søk og for elever uten JavaScript).
(function () {
  function norm(s) { return String(s).toLowerCase().replace(/[−–]/g, '-').replace(/[·×]/g, '*').replace(/²/g, '^2').replace(/\s+/g, ''); }
  // Svarene sjekkes slik at likeverdige svar godtas (3x + 11 og 11 + 3x). "struct" = riktig verdi, men ikke ferdig forenklet.
  function checkAns(t, raw) {
    var s = norm(raw);
    if (!s) return 'no';
    if (t.type === 'num') { var v = Number(s.replace(',', '.')); return isFinite(v) && Math.abs(v - t.ans) < 1e-9 ? 'ok' : 'no'; }
    if (t.type === 'frac') return s.replace(/\*/g, '') === t.ans ? 'ok' : 'no';
    if (t.type === 'alt') return t.alts.indexOf(s.replace(/\*/g, '')) >= 0 ? 'ok' : 'no';
    if (t.type === 'expr') {
      if (!/^[0-9a-z+\-*()^.]+$/.test(s)) return 'no';
      var j = s.replace(/\^/g, '**');
      j = j.replace(/([a-z])(?=[a-z])/g, '$1*').replace(/(\d|\))(?=[a-z(])/g, '$1*').replace(/([a-z])(?=\()/g, '$1*');
      var okv = true;
      try {
        var f = new Function('x', 'a', 'b', 'return (' + j + ');');
        var pts = [[1, 2, 3], [2, 5, -1], [3, -2, 4], [5, 7, 2]];
        for (var i = 0; i < pts.length; i++) { if (Math.abs(f.apply(null, pts[i]) - t.fn.apply(null, pts[i])) > 1e-9) okv = false; }
      } catch (e) { okv = false; }
      if (!okv) return 'no';
      var terms = (s.replace(/^-/, '').replace(/\^-/g, '^').match(/[+-]/g) || []).length + 1;
      if ((t.noParen && /[()]/.test(s)) || terms > t.maxTerms) return 'struct';
      return 'ok';
    }
    return 'no';
  }
  var TASKS = {
    regnerekkefolge_1: { type: 'num', ans: 8 },
    regnerekkefolge_2: { type: 'num', ans: 13 },
    regnerekkefolge_3: { type: 'frac', ans: '4/9' },
    algebra_1: { type: 'expr', fn: function (x, a, b) { return 3 * a + 4 * b; }, noParen: true, maxTerms: 2 },
    algebra_2: { type: 'expr', fn: function (x) { return 3 * x + 11; }, noParen: true, maxTerms: 2 },
    algebra_3: { type: 'alt', alts: ['4(2a+3)', '(2a+3)4'] }
  };
  window.matte.checkAns = checkAns;

  function initSteps(ol) {
    var items = ol.querySelectorAll('li');
    var wrap = ol.parentNode, cur = 0;
    var prev = wrap.querySelector('[data-step="prev"]'), next = wrap.querySelector('[data-step="next"]'), again = wrap.querySelector('[data-step="restart"]');
    ol.classList.add('js'); wrap.classList.add('js-on');
    function show() {
      for (var i = 0; i < items.length; i++) {
        items[i].classList.toggle('hid', i > cur);
        items[i].classList.toggle('now', i === cur);
      }
      prev.disabled = cur === 0; next.disabled = cur >= items.length - 1;
    }
    prev.addEventListener('click', function () { cur = Math.max(0, cur - 1); show(); });
    next.addEventListener('click', function () { cur = Math.min(items.length - 1, cur + 1); show(); });
    again.addEventListener('click', function () { cur = 0; show(); });
    show();
  }

  function initTask(form) {
    var id = form.getAttribute('data-task'), t = TASKS[id];
    if (!t) return;
    var input = form.querySelector('input'), fb = form.querySelector('.feedback-box'), hint = form.querySelector('.hint');
    var tries = 0;
    function check() {
      var r = checkAns(t, input.value);
      fb.classList.add('show');
      if (r === 'ok') {
        var before = appState.solvedIds.indexOf('sjekk_' + id) === -1;
        awardTask('sjekk_' + id, 10);
        fb.className = 'feedback-box show ok';
        fb.textContent = 'Riktig!' + (before ? ' +10 XP' : '');
        if (hint) hint.classList.remove('show');
      } else {
        tries++;
        fb.className = 'feedback-box show err';
        fb.textContent = r === 'struct' ? 'Verdien stemmer, men du er ikke ferdig. Trekk sammen eller faktoriser helt.' : 'Ikke helt. Regn en gang til i boka og prøv igjen.';
        if (hint && tries >= 2) hint.classList.add('show');
      }
    }
    form.addEventListener('submit', function (e) { e.preventDefault(); check(); });
  }

  document.addEventListener('DOMContentLoaded', function () {
    Array.prototype.forEach.call(document.querySelectorAll('ol.steps'), initSteps);
    Array.prototype.forEach.call(document.querySelectorAll('form.oppg'), initTask);
  });
})();
