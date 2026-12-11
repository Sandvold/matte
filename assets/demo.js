// Matteportalen – interaktiv testlab (/demo/):
// 1. Knekk uttrykket (regnerekkefølge og føring steg for steg)
// 2. Areal- og fliselab (gange ut parenteser og faktorisere)
(function () {
  window.matte = window.matte || { hooks: { boot: [], render: [], reset: [] } };

  function $(id) { return document.getElementById(id); }
  function gcd(a, b) { return b === 0 ? a : gcd(b, a % b); }
  function isSolved(id) { return typeof appState !== 'undefined' && appState.solvedIds.indexOf(id) !== -1; }

  // =========================================================================
  // FANER MELLOM LABBENE
  // =========================================================================
  function initTabs() {
    var tabs = Array.prototype.slice.call(document.querySelectorAll('[data-demo-tab]'));
    tabs.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var key = btn.getAttribute('data-demo-tab');
        tabs.forEach(function (b) {
          var on = b === btn;
          b.setAttribute('aria-selected', on ? 'true' : 'false');
          b.className = 'btn ' + (on ? 'btn-primary' : 'btn-soft');
          var panel = $(b.getAttribute('aria-controls'));
          if (panel) panel.hidden = !on;
        });
        if (key === 'areal') { renderUt(); renderFak(); }
      });
    });
  }

  // =========================================================================
  // LAB 1: KNEKK UTTRYKKET (REGNEREKKEFØLGE)
  // =========================================================================
  function num(v) { return { t: 'num', v: v }; }
  function bin(op, l, r) { return { t: 'bin', op: op, l: l, r: r }; }
  function pow(b, e) { return { t: 'pow', b: b, e: e }; }
  function sq(x) { return { t: 'sqrt', x: x }; }
  function par(x) { return { t: 'paren', x: x }; }

  var KNEKK_ROUNDS = [
    { label: '1 · Lett', make: function () { return bin('+', num(3), bin('*', num(4), num(5))); } },
    { label: '2 · Parentes', make: function () { return bin('+', bin('*', num(2), par(bin('-', num(7), num(3)))), num(5)); } },
    { label: '3 · Potens', make: function () { return bin('+', num(3), bin('*', num(2), pow(par(bin('-', num(5), num(2))), 2))); } },
    { label: '4 · Rot og brøk', make: function () { return bin('-', bin('+', sq(num(36)), bin('*', bin('frac', num(24), num(3)), num(2))), num(5)); } },
    { label: '5 · Utfordring', make: function () { return bin('+', bin('*', num(2), par(bin('-', pow(num(3), 2), num(4)))), pow(par(bin('frac', num(18), num(6))), 2)); } }
  ];

  var kRound = 0;
  var kTree = null;
  var kTrace = [];
  var kSelectedPath = null;

  function opSymbol(op) {
    if (op === '*') return '·';
    if (op === '-') return '−';
    return op;
  }

  function precOf(n) {
    if (n.t === 'pow' || n.t === 'sqrt') return 3;
    if (n.t === 'bin' && (n.op === '*' || n.op === 'frac')) return 2;
    if (n.t === 'bin' && (n.op === '+' || n.op === '-')) return 1;
    return 0;
  }

  function isReady(n) {
    if (n.t === 'bin') return n.l.t === 'num' && n.r.t === 'num';
    if (n.t === 'pow') return n.b.t === 'num';
    if (n.t === 'sqrt') return n.x.t === 'num';
    return false;
  }

  function evalReady(n) {
    if (n.t === 'bin') {
      if (n.op === '+') return n.l.v + n.r.v;
      if (n.op === '-') return n.l.v - n.r.v;
      if (n.op === '*') return n.l.v * n.r.v;
      if (n.op === 'frac') return n.l.v / n.r.v;
    }
    if (n.t === 'pow') return Math.pow(n.b.v, n.e);
    if (n.t === 'sqrt') return Math.round(Math.sqrt(n.x.v));
    return 0;
  }

  function hasParen(n) {
    if (!n || n.t === 'num') return false;
    if (n.t === 'paren') return true;
    if (n.t === 'bin') return hasParen(n.l) || hasParen(n.r);
    if (n.t === 'pow') return hasParen(n.b);
    if (n.t === 'sqrt') return hasParen(n.x);
    return false;
  }

  function maxPrecIn(n) {
    if (!n || n.t === 'num' || n.t === 'paren') return 0;
    var p = precOf(n);
    if (n.t === 'bin') return Math.max(p, maxPrecIn(n.l), maxPrecIn(n.r));
    if (n.t === 'pow') return Math.max(p, maxPrecIn(n.b));
    if (n.t === 'sqrt') return Math.max(p, maxPrecIn(n.x));
    return p;
  }

  // Finn alle gyldige neste steg: inni innerste parenteser først, deretter høyeste prioritet i hvert scope
  function validPaths(root) {
    var out = {};
    function collectScope(node, path) {
      if (hasParen(node)) {
        // Det finnes parenteser i dette scopet -> gå inn i dem
        walkParens(node, path);
        return;
      }
      var mp = maxPrecIn(node);
      function mark(n, p) {
        if (!n || n.t === 'num') return;
        if (isReady(n) && precOf(n) === mp) { out[p] = true; return; }
        if (n.t === 'bin') { mark(n.l, p + '.l'); mark(n.r, p + '.r'); }
        else if (n.t === 'pow') mark(n.b, p + '.b');
        else if (n.t === 'sqrt') mark(n.x, p + '.x');
      }
      mark(node, path);
    }
    function walkParens(n, p) {
      if (!n || n.t === 'num') return;
      if (n.t === 'paren') { collectScope(n.x, p + '.x'); return; }
      if (n.t === 'bin') { walkParens(n.l, p + '.l'); walkParens(n.r, p + '.r'); }
      else if (n.t === 'pow') walkParens(n.b, p + '.b');
      else if (n.t === 'sqrt') walkParens(n.x, p + '.x');
    }
    collectScope(root, 'r');
    return out;
  }

  function getByPath(root, path) {
    var parts = path.split('.').slice(1);
    var cur = root;
    for (var i = 0; i < parts.length; i++) cur = cur[parts[i]];
    return cur;
  }

  function replaceAtPath(node, path, newVal, curPath) {
    curPath = curPath || 'r';
    if (curPath === path) return num(newVal);
    var res = node;
    if (node.t === 'bin') {
      res = bin(node.op, replaceAtPath(node.l, path, newVal, curPath + '.l'), replaceAtPath(node.r, path, newVal, curPath + '.r'));
    } else if (node.t === 'pow') {
      res = pow(replaceAtPath(node.b, path, newVal, curPath + '.b'), node.e);
    } else if (node.t === 'sqrt') {
      res = sq(replaceAtPath(node.x, path, newVal, curPath + '.x'));
    } else if (node.t === 'paren') {
      var inner = replaceAtPath(node.x, path, newVal, curPath + '.x');
      // Når parentesen bare inneholder ett tall, forsvinner parentesen
      res = inner.t === 'num' ? inner : par(inner);
    }
    return res;
  }

  function fmtNum(v) { return v < 0 ? '−' + Math.abs(v) : String(v); }

  function nodeToHtml(n) {
    if (n.t === 'num') return fmtNum(n.v);
    if (n.t === 'paren') return '(' + nodeToHtml(n.x) + ')';
    if (n.t === 'pow') return nodeToHtml(n.b) + '<sup>' + n.e + '</sup>';
    if (n.t === 'sqrt') return '√<span class="rad">' + nodeToHtml(n.x) + '</span>';
    if (n.t === 'bin') {
      if (n.op === 'frac') return '<span class="frac"><span>' + nodeToHtml(n.l) + '</span><span>' + nodeToHtml(n.r) + '</span></span>';
      return nodeToHtml(n.l) + ' ' + opSymbol(n.op) + ' ' + nodeToHtml(n.r);
    }
    return '';
  }

  function explainWrong(node, root) {
    if (hasParen(root) && !hasParen(node)) {
      return 'Regn ut inni parentesen først!';
    }
    if (node.t === 'bin' && (node.op === '+' || node.op === '-')) {
      if (maxPrecIn(root) === 3) return 'Potens og kvadratrot går foran pluss og minus!';
      if (maxPrecIn(root) === 2) return 'Gange og dele går foran pluss og minus!';
      if (node.l.t === 'bin' && (node.l.op === '+' || node.l.op === '-')) return 'Regn fra venstre mot høyre ved pluss og minus!';
    }
    if (node.t === 'bin' && (node.op === '*' || node.op === 'frac')) {
      if (maxPrecIn(root) === 3) return 'Potens og kvadratrot går foran gange og dele!';
      if (hasParen(node)) return 'Regn ut inni parentesen før du ganger eller deler!';
    }
    return 'Du må regne ut en annen del først – sjekk regnerekkefølgen!';
  }

  function renderKnekkNode(n, path) {
    var sel = kSelectedPath === path;
    if (n.t === 'num') {
      return '<span class="k-num">' + fmtNum(n.v) + '</span>';
    }
    if (n.t === 'paren') {
      return '<span class="k-node k-paren">(' + renderKnekkNode(n.x, path + '.x') + ')</span>';
    }
    if (n.t === 'sqrt') {
      if (isReady(n)) {
        return '<button type="button" class="k-op-btn' + (sel ? ' selected' : '') + '" data-kpath="' + path + '">√<span class="rad">' + fmtNum(n.x.v) + '</span></button>';
      }
      return '<span class="k-node">√<span class="rad">' + renderKnekkNode(n.x, path + '.x') + '</span></span>';
    }
    if (n.t === 'pow') {
      if (isReady(n)) {
        return '<button type="button" class="k-op-btn' + (sel ? ' selected' : '') + '" data-kpath="' + path + '">' + fmtNum(n.b.v) + '<sup>' + n.e + '</sup></button>';
      }
      return '<span class="k-node">' + renderKnekkNode(n.b, path + '.b') + '<button type="button" class="k-op-btn' + (sel ? ' selected' : '') + '" data-kpath="' + path + '" aria-label="Opphøyd i ' + n.e + '"><sup>' + n.e + '</sup></button></span>';
    }
    if (n.t === 'bin') {
      if (n.op === 'frac') {
        if (isReady(n)) {
          return '<button type="button" class="k-op-btn' + (sel ? ' selected' : '') + '" data-kpath="' + path + '"><span class="frac"><span>' + fmtNum(n.l.v) + '</span><span>' + fmtNum(n.r.v) + '</span></span></button>';
        }
        return '<span class="k-node"><span class="frac"><span>' + renderKnekkNode(n.l, path + '.l') + '</span><span>' + renderKnekkNode(n.r, path + '.r') + '</span></span></span>';
      }
      var cls = 'k-node' + (sel ? ' active-sub' : '');
      return '<span class="' + cls + '">' +
        renderKnekkNode(n.l, path + '.l') +
        '<button type="button" class="k-op-btn' + (sel ? ' selected' : '') + '" data-kpath="' + path + '">' + opSymbol(n.op) + '</button>' +
        renderKnekkNode(n.r, path + '.r') +
        '</span>';
    }
    return '';
  }

  function renderKnekkRounds() {
    var box = $('knekk-rounds');
    if (!box) return;
    box.innerHTML = KNEKK_ROUNDS.map(function (r, idx) {
      var done = isSolved('demo_knekk_' + idx);
      var on = idx === kRound;
      return '<button type="button" class="btn btn-sm ' + (on ? 'btn-primary' : 'btn-soft') + '" data-kround="' + idx + '">' +
        r.label + (done ? ' ✓' : '') + '</button>';
    }).join('');
    Array.prototype.forEach.call(box.querySelectorAll('[data-kround]'), function (b) {
      b.addEventListener('click', function () { startKnekk(Number(b.getAttribute('data-kround'))); });
    });
  }

  function renderKnekk() {
    var exprEl = $('knekk-expr');
    var traceEl = $('knekk-trace');
    var askEl = $('knekk-ask');
    var nextBtn = $('knekk-next');
    if (!exprEl) return;

    if (kTree.t === 'num') {
      exprEl.innerHTML = '<span class="k-done-val">= ' + fmtNum(kTree.v) + '</span>';
      askEl.hidden = true;
      nextBtn.hidden = kRound >= KNEKK_ROUNDS.length - 1;
    } else {
      exprEl.innerHTML = renderKnekkNode(kTree, 'r');
      nextBtn.hidden = true;
      Array.prototype.forEach.call(exprEl.querySelectorAll('[data-kpath]'), function (btn) {
        btn.addEventListener('click', function () { onKnekkClick(btn.getAttribute('data-kpath'), btn); });
      });
    }

    traceEl.innerHTML = kTrace.map(function (line, i) {
      var latest = i === kTrace.length - 1 ? ' class="latest"' : '';
      return '<li' + latest + '><span class="eq">' + (i === 0 ? '' : '=') + '</span><span>' + line + '</span></li>';
    }).join('');
  }

  function showKnekkFb(type, msg) {
    var fb = $('knekk-fb');
    if (!fb) return;
    if (!msg) { fb.className = 'feedback-box'; fb.textContent = ''; return; }
    fb.className = 'feedback-box show ' + type;
    fb.textContent = msg;
  }

  function onKnekkClick(path, btnEl) {
    var valid = validPaths(kTree);
    var node = getByPath(kTree, path);
    if (!valid[path]) {
      kSelectedPath = null;
      $('knekk-ask').hidden = true;
      btnEl.classList.remove('shake');
      void btnEl.offsetWidth;
      btnEl.classList.add('shake');
      showKnekkFb('err', explainWrong(node, kTree));
      return;
    }
    kSelectedPath = path;
    showKnekkFb('', '');
    renderKnekk();
    var askEl = $('knekk-ask');
    var lblEl = $('knekk-ask-label');
    var inpEl = $('knekk-input');
    lblEl.innerHTML = nodeToHtml(node);
    inpEl.value = '';
    askEl.hidden = false;
    inpEl.focus();
  }

  function submitKnekkStep(e) {
    e.preventDefault();
    if (!kSelectedPath) return;
    var node = getByPath(kTree, kSelectedPath);
    var expected = evalReady(node);
    var raw = ($('knekk-input').value || '').trim().replace(/[−–]/g, '-');
    var got = Number(raw);
    if (raw === '' || !isFinite(got) || Math.abs(got - expected) > 1e-9) {
      showKnekkFb('err', 'Ikke helt. Regn ut denne delen en gang til!');
      $('knekk-input').focus();
      $('knekk-input').select();
      return;
    }
    kTree = replaceAtPath(kTree, kSelectedPath, expected);
    kTrace.push(nodeToHtml(kTree));
    kSelectedPath = null;
    $('knekk-ask').hidden = true;

    if (kTree.t === 'num') {
      var taskId = 'demo_knekk_' + kRound;
      var first = !isSolved(taskId);
      if (typeof awardTask === 'function') awardTask(taskId, 15);
      showKnekkFb('ok', 'Knekt på ' + (kTrace.length - 1) + ' steg! Se den ferdige føringen under.' + (first ? ' +15 XP' : ''));
      renderKnekkRounds();
    } else {
      showKnekkFb('ok', 'Riktig steg! Hva regner du ut nå?');
    }
    renderKnekk();
  }

  function startKnekk(idx) {
    kRound = idx;
    kTree = KNEKK_ROUNDS[idx].make();
    kTrace = [nodeToHtml(kTree)];
    kSelectedPath = null;
    if ($('knekk-ask')) $('knekk-ask').hidden = true;
    showKnekkFb('', '');
    renderKnekkRounds();
    renderKnekk();
  }

  // =========================================================================
  // LAB 2: AREAL- OG FLISELAB (ALGEBRA)
  // =========================================================================
  var utSplit = false;
  var UT_CHALLENGES = [
    { a: 3, b: 1, c: 4 },
    { a: 2, b: 3, c: 5 },
    { a: 4, b: 2, c: 3 },
    { a: 5, b: 1, c: 2 }
  ];
  var utChalIdx = 0;

  function fmtBx(b) { return b === 1 ? 'x' : b + 'x'; }

  function renderUt() {
    var aEl = $('ut-a'), bEl = $('ut-b'), cEl = $('ut-c');
    if (!aEl) return;
    var a = Number(aEl.value), b = Number(bEl.value), c = Number(cEl.value);
    $('ut-a-val').textContent = a;
    $('ut-b-val').textContent = b;
    $('ut-c-val').textContent = c;

    var xRows = '', uRows = '';
    for (var r = 0; r < a; r++) {
      var xr = '', ur = '';
      for (var i = 0; i < b; i++) xr += '<span class="tile tile-x">x</span>';
      for (var j = 0; j < c; j++) ur += '<span class="tile tile-1">1</span>';
      xRows += '<div class="areal-row">' + xr + '</div>';
      uRows += '<div class="areal-row">' + ur + '</div>';
    }

    $('ut-stage').innerHTML =
      '<div class="areal-wrap">' +
        '<div class="areal-dim-y" title="Høyde">' + a + '</div>' +
        '<div class="areal-groups' + (utSplit ? ' split' : '') + '">' +
          '<div class="areal-group">' +
            '<div class="areal-dim-x">' + fmtBx(b) + '</div>' +
            '<div class="areal-grid">' + xRows + '</div>' +
            '<div class="areal-area-tag">' + a + ' · ' + fmtBx(b) + ' = ' + (a * b) + 'x</div>' +
          '</div>' +
          '<div class="areal-group">' +
            '<div class="areal-dim-x">+ ' + c + '</div>' +
            '<div class="areal-grid">' + uRows + '</div>' +
            '<div class="areal-area-tag">' + a + ' · ' + c + ' = ' + (a * c) + '</div>' +
          '</div>' +
        '</div>' +
      '</div>';

    var prod = a + '(' + fmtBx(b) + ' + ' + c + ')';
    if (utSplit) {
      $('ut-formula').innerHTML = prod + ' = <span class="hl-x">' + a + ' · ' + fmtBx(b) + '</span> + <span class="hl-1">' + a + ' · ' + c + '</span> = <span class="hl-x">' + (a * b) + 'x</span> + <span class="hl-1">' + (a * c) + '</span>';
    } else {
      $('ut-formula').innerHTML = 'Hele rektangelet: <strong>' + prod + '</strong> <span style="font-weight:500;font-size:.9em;color:var(--on-surface-variant)">(trykk «Klipp opp rektangelet» for å dele arealet)</span>';
    }

    var splitBtn = $('ut-split-btn');
    splitBtn.setAttribute('aria-pressed', utSplit ? 'true' : 'false');
    splitBtn.textContent = utSplit ? 'Sett sammen igjen' : 'Klipp opp rektangelet';
  }

  function loadUtChallenge(idx) {
    utChalIdx = idx % UT_CHALLENGES.length;
    var ch = UT_CHALLENGES[utChalIdx];
    $('ut-a').value = ch.a;
    $('ut-b').value = ch.b;
    $('ut-c').value = ch.c;
    utSplit = false;
    renderUt();
    var done = isSolved('demo_areal_ut_' + utChalIdx);
    $('ut-chal-q').textContent = 'Gang ut: ' + ch.a + '(' + fmtBx(ch.b) + ' + ' + ch.c + ') =';
    $('ut-chal-inp').value = '';
    var fb = $('ut-chal-fb');
    if (done) {
      fb.className = 'feedback-box show ok';
      fb.textContent = 'Du har allerede løst denne utfordringen.';
    } else {
      fb.className = 'feedback-box';
      fb.textContent = '';
    }
  }

  function normAlg(s) {
    return String(s || '').toLowerCase().replace(/[−–]/g, '-').replace(/[·×*]/g, '').replace(/\s+/g, '');
  }

  function checkUtChallenge(e) {
    e.preventDefault();
    var ch = UT_CHALLENGES[utChalIdx];
    var got = normAlg($('ut-chal-inp').value);
    var ab = ch.a * ch.b, ac = ch.a * ch.c;
    var ok1 = ab + 'x+' + ac;
    var ok2 = ac + '+' + ab + 'x';
    var fb = $('ut-chal-fb');
    if (got === ok1 || got === ok2) {
      var id = 'demo_areal_ut_' + utChalIdx;
      var first = !isSolved(id);
      if (typeof awardTask === 'function') awardTask(id, 15);
      utSplit = true;
      renderUt();
      fb.className = 'feedback-box show ok';
      fb.textContent = 'Riktig! ' + ch.a + '(' + fmtBx(ch.b) + ' + ' + ch.c + ') = ' + ab + 'x + ' + ac + '.' + (first ? ' +15 XP' : '');
    } else if (got === ab + 'x+' + ch.c) {
      fb.className = 'feedback-box show err';
      fb.textContent = 'Nesten! Husk å gange ' + ch.a + ' med ' + ch.c + ' også – klikk «Klipp opp rektangelet» for å se hvorfor.';
    } else {
      fb.className = 'feedback-box show err';
      fb.textContent = 'Ikke helt. Tell hvor mange x-fliser og 1-fliser det blir til sammen.';
    }
  }

  // ---- Modus B: Faktoriser ----
  var FAK_ROUNDS = [
    { bx: 6, c: 9 },
    { bx: 4, c: 8 },
    { bx: 6, c: 12 },
    { bx: 8, c: 12 },
    { bx: 10, c: 15 }
  ];
  var fakIdx = 0;
  var fakRows = 1;

  function renderFakRounds() {
    var box = $('fak-rounds');
    if (!box) return;
    box.innerHTML = FAK_ROUNDS.map(function (r, idx) {
      var done = isSolved('demo_areal_fak_' + idx);
      var on = idx === fakIdx;
      return '<button type="button" class="btn btn-sm ' + (on ? 'btn-primary' : 'btn-soft') + '" data-fround="' + idx + '">' +
        r.bx + 'x + ' + r.c + (done ? ' ✓' : '') + '</button>';
    }).join('');
    Array.prototype.forEach.call(box.querySelectorAll('[data-fround]'), function (b) {
      b.addEventListener('click', function () {
        fakIdx = Number(b.getAttribute('data-fround'));
        fakRows = 1;
        renderFakRounds();
        renderFak();
      });
    });
  }

  function renderFak() {
    var stage = $('fak-stage');
    if (!stage) return;
    var prob = FAK_ROUNDS[fakIdx];
    var best = gcd(prob.bx, prob.c);
    var r = fakRows;

    $('fak-expr-title').textContent = prob.bx + 'x + ' + prob.c;
    $('fak-rows-val').textContent = r;
    $('fak-rows-word').textContent = r === 1 ? 'rad' : 'rader';
    $('fak-minus').disabled = r <= 1;
    $('fak-plus').disabled = r >= 6;

    var qx = Math.floor(prob.bx / r), rx = prob.bx % r;
    var qc = Math.floor(prob.c / r), rc = prob.c % r;
    var even = rx === 0 && rc === 0;
    var perfect = even && r === best;

    var gridHtml = '';
    for (var row = 0; row < r; row++) {
      var cells = '';
      for (var i = 0; i < qx; i++) cells += '<span class="tile tile-x">x</span>';
      for (var j = 0; j < qc; j++) cells += '<span class="tile tile-1">1</span>';
      gridHtml += '<div class="areal-row">' + cells + '</div>';
    }

    var leftoverHtml = '';
    if (!even) {
      var rem = '';
      for (var lx = 0; lx < rx; lx++) rem += '<span class="tile tile-x tile-leftover">x</span>';
      for (var lc = 0; lc < rc; lc++) rem += '<span class="tile tile-1 tile-leftover">1</span>';
      leftoverHtml = '<div class="fak-leftover-row"><span class="fak-leftover-lbl">Til overs:</span>' + rem + '</div>';
    }

    var topLabel = even ? '<div class="areal-dim-x">' + fmtBx(qx) + ' + ' + qc + '</div>' : '';
    var rectCls = 'fak-rect' + (perfect ? ' perfect' : (even && r > 1 ? ' snapped' : ''));

    stage.innerHTML =
      '<div class="areal-wrap">' +
        '<div class="areal-dim-y">' + r + '</div>' +
        '<div class="' + rectCls + '">' +
          topLabel +
          '<div class="areal-grid">' + gridHtml + '</div>' +
          leftoverHtml +
        '</div>' +
      '</div>';

    var fb = $('fak-fb');
    if (!even) {
      var msgs = [];
      if (rx) msgs.push(rx + ' x-flis' + (rx > 1 ? 'er' : ''));
      if (rc) msgs.push(rc + ' ener-flis' + (rc > 1 ? 'er' : ''));
      fb.className = 'feedback-box show err';
      fb.textContent = 'Det blir ' + msgs.join(' og ') + ' til overs! ' + r + ' er ikke en felles faktor i ' + prob.bx + 'x + ' + prob.c + '.';
    } else if (r === 1) {
      fb.className = 'feedback-box show';
      fb.textContent = '1 rad gir 1(' + prob.bx + 'x + ' + prob.c + '). Trykk + for å prøve flere rader!';
    } else if (!perfect) {
      fb.className = 'feedback-box show';
      fb.textContent = 'Flisene går opp i ' + r + ' rader: ' + r + '(' + fmtBx(qx) + ' + ' + qc + '). Men kan du lage enda flere rader for å faktorisere helt?';
    } else {
      var id = 'demo_areal_fak_' + fakIdx;
      var first = !isSolved(id);
      if (typeof awardTask === 'function') awardTask(id, 15);
      fb.className = 'feedback-box show ok';
      fb.textContent = 'Perfekt rektangel! ' + prob.bx + 'x + ' + prob.c + ' = ' + r + '(' + fmtBx(qx) + ' + ' + qc + ').' + (first ? ' +15 XP' : '');
      renderFakRounds();
    }
  }

  function initAreal() {
    var modeBtns = Array.prototype.slice.call(document.querySelectorAll('[data-areal-mode]'));
    modeBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var m = btn.getAttribute('data-areal-mode');
        modeBtns.forEach(function (b) {
          var on = b === btn;
          b.setAttribute('aria-pressed', on ? 'true' : 'false');
          b.className = 'btn btn-sm ' + (on ? 'btn-primary' : 'btn-soft');
        });
        $('areal-mode-ut').hidden = m !== 'ut';
        $('areal-mode-fak').hidden = m !== 'fak';
        if (m === 'ut') renderUt(); else { renderFakRounds(); renderFak(); }
      });
    });

    ['ut-a', 'ut-b', 'ut-c'].forEach(function (id) {
      $(id).addEventListener('input', renderUt);
    });
    $('ut-split-btn').addEventListener('click', function () { utSplit = !utSplit; renderUt(); });
    $('ut-chal-form').addEventListener('submit', checkUtChallenge);
    $('ut-chal-next').addEventListener('click', function () { loadUtChallenge(utChalIdx + 1); });

    $('fak-minus').addEventListener('click', function () { if (fakRows > 1) { fakRows--; renderFak(); } });
    $('fak-plus').addEventListener('click', function () { if (fakRows < 6) { fakRows++; renderFak(); } });

    loadUtChallenge(0);
    renderFakRounds();
    renderFak();
  }

  document.addEventListener('DOMContentLoaded', function () {
    initTabs();
    $('knekk-ask').addEventListener('submit', submitKnekkStep);
    $('knekk-cancel').addEventListener('click', function () { kSelectedPath = null; $('knekk-ask').hidden = true; renderKnekk(); });
    $('knekk-restart').addEventListener('click', function () { startKnekk(kRound); });
    $('knekk-next').addEventListener('click', function () { if (kRound < KNEKK_ROUNDS.length - 1) startKnekk(kRound + 1); });
    startKnekk(0);
    initAreal();

    function syncProgress() {
      renderKnekkRounds();
      renderFakRounds();
    }
    window.matte.hooks.render.push(syncProgress);
    window.matte.hooks.reset.push(function () {
      syncProgress();
      startKnekk(kRound);
      loadUtChallenge(utChalIdx);
      fakRows = 1;
      renderFak();
    });
  });
})();
