/* Matte-labben (demo). Kart over delemner. Faner: Se, Spill (Matte-detektiven), Test.
   Sakene og spørsmålene kommer fra /assets/lab-data.json (laget og regnet etter av gen/lab.py). */
(function () {
  if (!document.getElementById('lab-map')) return;
  var KEY = 'matte-lab-v1', seen = {};
  try { seen = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { seen = {}; }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(seen)); } catch (e) {} }
  var D = null, cur = null, mode = 'se', cleanup = null;
  var $ = function (id) { return document.getElementById(id); };
  var COL = ['#7fdcc9', '#ffb59e', '#aab4ff', '#f5d77a'];
  var POS = [[63.17, 13.08], [83.34, 30.36], [87.92, 56.82], [74.75, 80.09], [50, 89.29], [25.25, 80.09], [12.08, 56.82], [16.66, 30.36], [36.83, 13.08]];
  var MODES = [['se', 'Se'], ['spill', 'Spill'], ['test', 'Test']];

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function shuffle(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  /* Tekst med regnemarkering: ^n potens, √[x] rot, {a|b} brøk, ⟦x⟧ uthevet */
  function fmt(s) {
    s = esc(s).replace(/\^(−?\d+)/g, '<sup>$1</sup>').replace(/√\[([^\]]*)\]/g, '√<span class="rad">$1</span>');
    s = s.replace(/\{([^{}|]*)\|([^{}]*)\}/g, '<span class="frac"><span>$1</span><span>$2</span></span>');
    return s.replace(/⟦/g, '<mark>').replace(/⟧/g, '</mark>');
  }
  function award(kind) { try { window.awardTask && window.awardTask('lab_' + kind + '_' + cur.id, 10); } catch (e) {} }
  function done(m) { seen[cur.id] = seen[cur.id] || {}; if (!seen[cur.id][m]) { seen[cur.id][m] = 1; save(); score(); drawMap(); var t = $('lab-tab-' + m); if (t) t.classList.add('done'); } }
  function isDone(t, m) { return seen[t.id] && seen[t.id][m]; }
  function allDone(t) { return MODES.every(function (x) { return isDone(t, x[0]); }); }
  function score() {
    var klare = D.tema.filter(function (t) { return t.klar; }), tn = 0, an = 0;
    klare.forEach(function (t) { var n = Object.keys(seen[t.id] || {}).length; if (n) tn++; an += n; });
    $('lab-s1').textContent = tn + ' av ' + klare.length + ' delemner';
    $('lab-s2').textContent = an + (an === 1 ? ' aktivitet' : ' aktiviteter');
  }

  /* ---------- Kart ---------- */
  function drawMap() {
    var paths = '', nodes = '';
    D.tema.forEach(function (t, i) {
      var c = COL[i % 4], x = POS[i][0], y = POS[i][1];
      paths += '<path style="--tc:' + c + '" d="M500,350 L' + (x * 10).toFixed(0) + ',' + (y * 7).toFixed(0) + '"/>';
      var cls = 'tn leaf' + (t.klar ? '' : ' ikke') + (t.klar && allDone(t) ? ' done' : '');
      nodes += '<button type="button" class="' + cls + '" role="tab" data-id="' + t.id + '" aria-selected="' + (cur && cur.id === t.id) + '"' +
        (t.klar ? '' : ' aria-disabled="true" title="Kommer snart"') + ' style="--tc:' + c + ';left:' + x + '%;top:' + y + '%;width:21%">' + t.n + '. ' + esc(t.navn) + '</button>';
    });
    $('lab-map').innerHTML = '<div class="ov-kart" role="tablist" aria-label="Delemner i regnerekkefølge"><svg viewBox="0 0 1000 700" preserveAspectRatio="none" aria-hidden="true">' + paths + '</svg>' +
      '<div class="tn center" style="--tc:#7fdcc9;left:50%;top:50%;width:24%"><b>Regnerekkefølge</b><small>Matte-labben</small></div>' + nodes + '</div>';
    Array.prototype.forEach.call($('lab-map').querySelectorAll('button.tn'), function (b) {
      b.onclick = function () { var t = D.tema.filter(function (x) { return x.id === b.dataset.id; })[0]; if (t && t.klar) select(t, true); };
    });
  }

  /* ---------- Panel ---------- */
  function select(t, user) {
    cur = t; drawMap();
    var p = $('lab-panel');
    p.innerHTML = '<div class="ov-top"><span class="badge">Delemne ' + t.n + '</span><span class="ov-n">Matte-labben</span></div>' +
      '<p class="ov-title">' + esc(t.navn) + '</p><p class="ov-kort">' + esc(t.kort) + '</p>' +
      '<div class="lab-tabs" role="tablist" id="lab-tabs" aria-label="Velg hvordan du vil lære"></div><div id="lab-stage"></div>' +
      '<div class="ov-btns"><a class="btn btn-soft" href="' + t.href + '">Se hele gjennomgangen →</a><a class="btn btn-soft" href="/8-trinn/regnerekkefolge/oppgaver/#' + t.id + '">Øv på delemnet →</a></div>';
    setMode('se', user);
    if (user && window.matchMedia('(max-width: 860px)').matches) { p.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
  }
  function drawTabs() {
    $('lab-tabs').innerHTML = MODES.map(function (m) {
      return '<button type="button" role="tab" class="lab-tab' + (isDone(cur, m[0]) ? ' done' : '') + '" id="lab-tab-' + m[0] + '" data-m="' + m[0] + '" aria-selected="' + (m[0] === mode) + '">' + m[1] + '</button>';
    }).join('');
    Array.prototype.forEach.call($('lab-tabs').querySelectorAll('.lab-tab'), function (b) { b.onclick = function () { setMode(b.dataset.m, true); }; });
  }
  function setMode(m, user) {
    if (cleanup) { cleanup(); cleanup = null; }
    mode = m; drawTabs();
    var st = $('lab-stage'); st.innerHTML = '';
    var r = VIEW[m](st); if (typeof r === 'function') cleanup = r;
  }

  var VIEW = {};

  /* ---------- Se: ett steg om gangen ---------- */
  VIEW.se = function (el) {
    var S = cur.se, i = 0;
    function show() {
      var rows = S.steg.slice(0, i + 1).map(function (s, k) {
        return '<div class="ln' + (k < i ? ' old' : '') + '"><span>' + (k ? '= ' : '') + fmt(s[0]) + '</span>' + (k === i ? '<span class="w">' + fmt(s[1]) + '</span>' : '') + '</div>';
      }).join('');
      el.innerHTML = '<p class="kicker">Eksempel. Klikk deg gjennom ett steg om gangen</p><div class="lab-lines" aria-live="polite">' + rows + '</div>' +
        '<div class="lab-row"><button type="button" class="btn btn-soft btn-sm" id="se-b"' + (i ? '' : ' disabled') + '>← Tilbake</button>' +
        '<button type="button" class="btn btn-primary btn-sm" id="se-n"' + (i >= S.steg.length - 1 ? ' disabled' : '') + '>Neste steg →</button>' +
        '<button type="button" class="btn btn-soft btn-sm" id="se-r">Start på nytt</button></div>' +
        '<details class="lab-think" style="margin-top:.9rem"><summary>Tenk selv</summary><p>' + esc(S.tenk) + '</p><p><b>Svar:</b> ' + esc(S.svar) + '</p></details>';
      $('se-b').onclick = function () { i--; show(); };
      $('se-n').onclick = function () { i++; show(); if (i >= S.steg.length - 1) done('se'); $('se-n').focus(); };
      $('se-r').onclick = function () { i = 0; show(); };
    }
    show();
  };

  /* ---------- Spill: Matte-detektiven ---------- */
  var RUNDE = 6;
  VIEW.spill = function (el) {
    var ok = shuffle(cur.saker.filter(function (s) { return s.ok; })).slice(0, 2),
        feil = shuffle(cur.saker.filter(function (s) { return !s.ok; })).slice(0, RUNDE - 2),
        saker = shuffle(ok.concat(feil)), i = 0, liv = 3, pts = 0, fase = 'dom', svar = null;
    function hjerter() { return '♥'.repeat(liv) + '<span style="opacity:.25">' + '♥'.repeat(3 - liv) + '</span>'; }
    function lines(s, klikk, vis) {
      return '<div class="lab-lines">' + s.l.map(function (ln, k) {
        var cls = 'ln', tag = 'div', extra = '';
        if (vis && s.at === k) cls += ' feil';
        if (vis && svar === k && s.at !== k) cls += ' feil';
        if (klikk && k > 0) { tag = 'button'; extra = ' type="button" data-k="' + k + '"'; }
        return '<' + tag + ' class="' + cls + '"' + extra + '><span>' + (k ? '= ' : '') + fmt(ln) + '</span></' + tag + '>';
      }).join('') + '</div>';
    }
    function ferdig() {
      var klart = liv > 0;
      if (klart) { done('spill'); award('spill'); }
      el.innerHTML = '<div class="lab-big">' + (klart ? 'Saken er løst! ' + pts + ' av ' + saker.length + ' riktige' : 'Spillet er over') + '</div>' +
        '<p class="lab-big lab-liv" aria-label="' + liv + ' liv igjen">' + hjerter() + '</p>' +
        '<p style="text-align:center">' + (klart ? 'Du klarte runden. Du fant feilene som en ekte detektiv.' : 'Du mistet alle livene. Prøv en ny runde med nye saker.') + '</p>' +
        '<div class="lab-row" style="justify-content:center"><button type="button" class="btn btn-primary" id="sp-r">Start på nytt</button></div>';
      $('sp-r').onclick = function () { setMode('spill', false); };
    }
    function fortsett(s, melding, rett) {
      fase = 'svar';
      el.innerHTML = head(s) + lines(s, false, true) +
        '<div class="lab-msg ' + (rett ? 'ok' : 'no') + '"><b>' + (rett ? 'Riktig! ' : 'Ikke helt. ') + '</b>' + esc(melding) + '</div>' +
        '<div class="lab-row"><button type="button" class="btn btn-primary" id="sp-n">' + (i + 1 >= saker.length || liv === 0 ? 'Se resultat' : 'Neste sak →') + '</button></div>';
      $('sp-n').onclick = function () { i++; if (i >= saker.length || liv === 0) ferdig(); else vis(); }; $('sp-n').focus();
    }
    function head(s) {
      return '<div class="lab-head"><span class="kicker" style="margin:0">Sak ' + (i + 1) + ' / ' + saker.length + '</span><span class="lab-liv" aria-label="' + liv + ' liv">Liv: ' + hjerter() + '</span></div>' +
        '<div class="lab-bar" aria-hidden="true"><i style="width:' + (i / saker.length * 100) + '%"></i></div>' +
        '<p style="margin:.2rem 0 .6rem"><b>' + esc(s.n) + '</b> har regnet slik:</p>';
    }
    function vis() {
      var s = saker[i]; fase = 'dom'; svar = null;
      el.innerHTML = head(s) + lines(s, false, false) +
        '<p style="margin:.8rem 0 .2rem">Er løsningen riktig, eller har ' + esc(s.n) + ' gjort en feil?</p>' +
        '<div class="lab-row"><button type="button" class="btn btn-soft" id="sp-ok">Alt er riktig</button><button type="button" class="btn btn-secondary" id="sp-feil">Det er en feil</button></div>';
      $('sp-ok').onclick = function () {
        if (s.ok) { pts++; fortsett(s, s.why, true); } else { liv--; fortsett(s, 'Her var det en feil. ' + s.why, false); }
      };
      $('sp-feil').onclick = function () {
        if (s.ok) { liv--; fortsett(s, s.why, false); return; }
        el.innerHTML = head(s) + lines(s, true, false) + '<p style="margin:.8rem 0 0"><b>Finn feilen.</b> Trykk på den første linjen som er feil.</p>';
        Array.prototype.forEach.call(el.querySelectorAll('button.ln'), function (b) {
          b.onclick = function () {
            svar = +b.dataset.k;
            if (svar === s.at) { pts++; fortsett(s, s.why, true); } else { liv--; fortsett(s, 'Feilen kom tidligere eller senere. ' + s.why, false); }
          };
        });
      };
    }
    vis();
  };

  /* ---------- Test: kort med stjerner ---------- */
  VIEW.test = function (el) {
    var order = shuffle(cur.test).slice(0, 6), i = 0, pts = 0, svart = false;
    function vis() {
      if (i >= order.length) {
        var f = pts / order.length, stars = f >= 0.99 ? 3 : f >= 0.6 ? 2 : f > 0 ? 1 : 0;
        done('test'); if (pts === order.length) award('test');
        el.innerHTML = '<div class="lab-stars" aria-label="' + stars + ' av 3 stjerner">' + '★'.repeat(stars) + '<span style="opacity:.25">' + '★'.repeat(3 - stars) + '</span></div>' +
          '<div class="lab-big">' + pts + ' av ' + order.length + ' riktige</div><p style="text-align:center">' + (stars === 3 ? 'Perfekt! Du kan dette.' : 'Prøv igjen og slå rekorden din.') + '</p>' +
          '<div class="lab-row" style="justify-content:center"><button type="button" class="btn btn-primary" id="te-r">Prøv igjen</button></div>';
        $('te-r').onclick = function () { setMode('test', false); }; return;
      }
      var q = order[i]; svart = false;
      el.innerHTML = '<div class="lab-head"><span class="kicker" style="margin:0">Test · ' + (i + 1) + ' av ' + order.length + '</span><span class="xp-pill">' + pts + ' poeng</span></div>' +
        '<div class="lab-bar" aria-hidden="true"><i style="width:' + (i / order.length * 100) + '%"></i></div><p style="font-size:1.2rem;font-weight:700;margin:.2rem 0">' + fmt(q.t) + '</p>' +
        '<div class="lab-opts">' + q.o.map(function (o, k) { return '<button type="button" class="lab-opt" data-k="' + k + '">' + fmt(o) + '</button>'; }).join('') + '</div><div id="te-fb"></div>';
      Array.prototype.forEach.call(el.querySelectorAll('.lab-opt'), function (b) {
        b.onclick = function () {
          if (svart) return; svart = true;
          var k = +b.dataset.k, rett = k === q.a; if (rett) pts++;
          b.classList.add(rett ? 'ok' : 'no');
          Array.prototype.forEach.call(el.querySelectorAll('.lab-opt'), function (x) { if (+x.dataset.k === q.a) x.classList.add('ok'); x.disabled = true; });
          $('te-fb').innerHTML = '<div class="lab-msg ' + (rett ? 'ok' : 'no') + '"><b>' + (rett ? 'Riktig! ' : 'Ikke helt. ') + '</b>' + fmt(q.why) + '</div>' +
            '<div class="lab-row"><button type="button" class="btn btn-primary" id="te-n">' + (i + 1 >= order.length ? 'Se resultat' : 'Neste →') + '</button></div>';
          $('te-n').onclick = function () { i++; vis(); }; $('te-n').focus();
        };
      });
    }
    vis();
  };

  function init() {
    score(); drawMap();
    var f = D.tema.filter(function (t) { return t.klar; })[0];
    select(f, false);
  }
  window.matte = window.matte || { hooks: { boot: [], render: [], reset: [] } };
  (window.matte.hooks.reset = window.matte.hooks.reset || []).push(function () {
    seen = {}; try { localStorage.removeItem(KEY); } catch (e) {}
    if (D) { score(); select(cur || D.tema.filter(function (t) { return t.klar; })[0], false); }
  });
  fetch('/assets/lab-data.json').then(function (r) { return r.json(); }).then(function (d) { D = d; init(); })
    .catch(function () { $('lab-panel').innerHTML = '<p>Klarte ikke å laste Matte-labben. Prøv å laste siden på nytt.</p>'; });
})();
