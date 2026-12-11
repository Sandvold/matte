// Matteportalen: steg-for-steg-eksempler og skrevne svar. Alt innhold ligger også som vanlig HTML (for søk og for elever uten JavaScript).
(function () {
  function norm(s) { return String(s).toLowerCase().replace(/[−–]/g, '-').replace(/[·×]/g, '*').replace(/²/g, '^2').replace(/\s+/g, ''); }
  // Svarene sjekkes slik at likeverdige svar godtas (3x + 11 og 11 + 3x). "struct" = riktig verdi, men ikke ferdig forenklet.
  function primes(str) {
    var out = [], parts = norm(str).split('*');
    for (var i = 0; i < parts.length; i++) {
      var m = /^(\d+)(?:\^(\d+))?$/.exec(parts[i]);
      if (!m) return null;
      for (var k = 0; k < (m[2] ? Number(m[2]) : 1); k++) out.push(Number(m[1]));
    }
    return out.sort(function (x, y) { return x - y; }).join(',');
  }
  function toJs(s) {
    var j = s.replace(/\^/g, '**');
    return j.replace(/([a-z])(?=[a-z])/g, '$1*').replace(/(\d|\))(?=[a-z(])/g, '$1*').replace(/([a-z])(?=\()/g, '$1*');
  }
  function checkAns(t, raw) {
    var s = norm(raw), ans = norm(t.ans || '');
    if (!s) return 'no';
    if (t.type === 'num') { var v = Number(s.replace(',', '.')); return isFinite(v) && Math.abs(v - Number(ans.replace(',', '.'))) < 1e-9 ? 'ok' : 'no'; }
    if (t.type === 'frac') {
      var sf = s.replace(/\*/g, '');
      if (sf === ans) return 'ok';
      var m1 = /^(-?\d+)\/(\d+)$/.exec(sf), m2 = /^(-?\d+)\/(\d+)$/.exec(ans);
      if (m1 && m2 && Number(m1[2]) && Number(m1[1]) * Number(m2[2]) === Number(m2[1]) * Number(m1[2])) return 'short';
      return 'no';
    }
    if (t.type === 'alt') {
      var list = (t.alts && t.alts.length ? t.alts : [t.ans]).map(function (a) { return norm(a).replace(/\*/g, ''); });
      return list.indexOf(s.replace(/\*/g, '')) >= 0 ? 'ok' : 'no';
    }
    if (t.type === 'primfaktorer') { var p = primes(raw); return p !== null && p === primes(t.ans) ? 'ok' : 'no'; }
    if (t.type === 'expr') {
      if (!/^[0-9a-z+\-*()^.]+$/.test(s)) return 'no';
      var letters = {}, all = s + ans;
      for (var c = 0; c < all.length; c++) if (/[a-z]/.test(all[c])) letters[all[c]] = 1;
      var names = Object.keys(letters), vals = [2, 3, 5, 7, -2, 4], okv = true;
      try {
        var f = new Function(names.join(','), 'return (' + toJs(s) + ');');
        var g = new Function(names.join(','), 'return (' + toJs(ans) + ');');
        for (var p2 = 0; p2 < 6; p2++) {
          var args = names.map(function (n, i) { return vals[(p2 + i * 2) % 6]; });
          if (Math.abs(f.apply(null, args) - g.apply(null, args)) > 1e-9) okv = false;
        }
      } catch (e) { okv = false; }
      if (!okv) return 'no';
      var opts = t.opts || {};
      var terms = (s.replace(/^-/, '').replace(/\^-/g, '^').match(/[+-]/g) || []).length + 1;
      if ((opts.noParen && /[()]/.test(s)) || (opts.maxTerms && terms > opts.maxTerms)) return 'struct';
      return 'ok';
    }
    return 'no';
  }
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

  function specOf(form) {
    var o = (form.getAttribute('data-opts') || '').split(','), opts = {};
    o.forEach(function (x) { if (!x) return; var kv = x.split('='); opts[kv[0]] = kv.length > 1 ? Number(kv[1]) : true; });
    var alts = form.getAttribute('data-alts');
    return { type: form.getAttribute('data-type'), ans: form.getAttribute('data-ans'), alts: alts ? alts.split('|') : null, opts: opts };
  }
  function initTask(form) {
    var id = form.getAttribute('data-task'), t = specOf(form);
    var input = form.querySelector('input'), fb = form.querySelector('.feedback-box'), hint = form.querySelector('.hint');
    var tries = 0;
    function check() {
      var r = checkAns(t, input.value);
      fb.classList.add('show');
      if (r === 'ok') {
        var before = appState.solvedIds.indexOf(id) === -1;
        awardTask(id, 10);
        fb.className = 'feedback-box show ok';
        fb.textContent = 'Riktig!' + (before ? ' +10 XP' : '');
        if (hint) hint.classList.remove('show');
      } else {
        tries++;
        fb.className = 'feedback-box show err';
        fb.textContent = r === 'short' ? 'Verdien stemmer, men brøken kan forkortes mer.' : r === 'struct' ? 'Verdien stemmer, men du er ikke ferdig. Trekk sammen eller faktoriser helt.' : 'Ikke helt. Regn en gang til i kladdeboka og prøv igjen.';
        if (hint && tries >= 2) hint.classList.add('show');
      }
    }
    form.addEventListener('submit', function (e) { e.preventDefault(); check(); });
  }


  // Tankekart med fire hjørner: trykk på et tema for å zoome inn, og «Zoom ut» (eller Esc) for å gå ut igjen.
  function initZoom(map) {
    var inner = map.querySelector('.zoom-inner'), out = map.querySelector('.zoom-out'), cur = null, S = 2.1;
    var H = Number(map.getAttribute('data-h')) || 780;
    function apply() {
      if (!cur) { inner.style.transform = ''; return; }
      var w = map.clientWidth, h = map.clientHeight;
      var cx = Number(cur.getAttribute('data-cx')) / 1000 * w, cy = Number(cur.getAttribute('data-cy')) / H * h;
      var tx = Math.min(0, Math.max(w - S * w, w / 2 - S * cx)), ty = Math.min(0, Math.max(h - S * h, h / 2 - S * cy));
      inner.style.transform = 'translate(' + tx + 'px,' + ty + 'px) scale(' + S + ')';
    }
    function zoomTo(a) {
      if (cur) cur.classList.remove('on');
      cur = a; if (a) a.classList.add('on');
      map.classList.toggle('zoomed', !!a); out.hidden = !a;
      apply();
      if (a && map.scrollIntoView) map.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
    Array.prototype.forEach.call(map.querySelectorAll('a.topic[data-cx]'), function (a) {
      a.addEventListener('click', function (e) {
        if (cur === a) return;           // allerede zoomet inn: lenken åpner temaet
        e.preventDefault(); zoomTo(a);
      });
    });
    Array.prototype.forEach.call(map.querySelectorAll('[data-zoom-out]'), function (b) { b.addEventListener('click', function () { zoomTo(null); }); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && cur) zoomTo(null); });
    window.addEventListener('resize', apply);
  }

  // Oversikt: velg delemne i kartet og se den korte gjennomgangen.
  function initOversikt(box) {
    var tabs = Array.prototype.slice.call(box.querySelectorAll('[role=tab]'));
    function show(tab) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute('aria-selected', on ? 'true' : 'false');
        var p = document.getElementById(t.getAttribute('data-panel'));
        if (p) p.hidden = !on;
      });
    }
    tabs.forEach(function (t) { t.addEventListener('click', function () { show(t); }); });
  }

  // Øveside: vis alle nivåer eller bare ett.
  function initFilter(root) {
    var btns = Array.prototype.slice.call(root.querySelectorAll('[data-filter]'));
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        root.setAttribute('data-filter', b.getAttribute('data-filter'));
        btns.forEach(function (x) {
          var on = x === b;
          x.setAttribute('aria-pressed', on ? 'true' : 'false');
          x.className = 'btn btn-sm ' + (on ? 'btn-primary' : 'btn-soft');
        });
      });
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    Array.prototype.forEach.call(document.querySelectorAll('ol.steps'), initSteps);
    Array.prototype.forEach.call(document.querySelectorAll('form.oppg'), initTask);
    // Viser hva eleven allerede har løst, og tømmer boksene når fremdriften nullstilles
    function visLost() {
      Array.prototype.forEach.call(document.querySelectorAll('form.oppg'), function (f) {
        var fb = f.querySelector('.feedback-box');
        if (!fb) return;
        if (appState.solvedIds.indexOf(f.getAttribute('data-task')) !== -1) {
          fb.className = 'feedback-box show ok';
          fb.textContent = 'Riktig! Du har løst denne.';
        } else if (fb.classList.contains('ok')) {
          fb.className = 'feedback-box';
          fb.textContent = '';
          var inp = f.querySelector('input'); if (inp) inp.value = '';
        }
      });
    }
    window.matte.hooks.render.push(visLost);
    window.matte.hooks.reset.push(visLost);
    visLost();
    Array.prototype.forEach.call(document.querySelectorAll('.tree-map.corners'), initZoom);
    Array.prototype.forEach.call(document.querySelectorAll('.oversikt'), initOversikt);
    Array.prototype.forEach.call(document.querySelectorAll('.ovelse'), initFilter);
  });
})();
