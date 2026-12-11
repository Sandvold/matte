// Matteportalen – felles motor for «Prøv selv»-laber:
// 1. Knekk uttrykket (regnerekkefølge og føring steg for steg)
// 2. Fliselab (aktiv utganging, minus foran parentes med flis-snuing/nullpar, og faktorisering)
(function () {
  window.matte = window.matte || { hooks: { boot: [], render: [], reset: [] } };

  function $(id) { return document.getElementById(id); }
  function gcd(a, b) { return b === 0 ? a : gcd(b, a % b); }
  function isSolved(id) { return typeof appState !== 'undefined' && appState.solvedIds.indexOf(id) !== -1; }

  // =========================================================================
  // FANER PÅ /demo/ (kun hvis siden har [data-demo-tab])
  // =========================================================================
  function initTabs() {
    var tabs = Array.prototype.slice.call(document.querySelectorAll('[data-demo-tab]'));
    if (!tabs.length) return;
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
        if (key === 'areal') { renderUt(); renderMin(); renderFak(); }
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

  // Tilfeldige tall hver gang, men alltid hele tall, delinger som går opp og rota av kvadrattall.
  function ri(lo, hi) { return lo + Math.floor(Math.random() * (hi - lo + 1)); }

  var KNEKK_ROUNDS = [
    { label: '1 · Lett', make: function () {
      // a + b · c
      return bin('+', num(ri(2, 9)), bin('*', num(ri(2, 9)), num(ri(2, 9))));
    } },
    { label: '2 · Parentes', make: function () {
      // a · (b − c) + d
      var b = ri(5, 9), c = ri(2, b - 2);
      return bin('+', bin('*', num(ri(2, 6)), par(bin('-', num(b), num(c)))), num(ri(2, 9)));
    } },
    { label: '3 · Negative tall', make: function () {
      // a · (b − c) + d med b < c, slik at parentesen blir negativ. Svaret er positivt.
      var a = ri(2, 5), b = ri(1, 4), c = b + ri(2, 5);
      return bin('+', bin('*', num(a), par(bin('-', num(b), num(c)))), num(a * (c - b) + ri(1, 9)));
    } },
    { label: '4 · Potens', make: function () {
      // a + b · (c − d)²
      var d = ri(1, 4), k = ri(2, 3);
      return bin('+', num(ri(2, 9)), bin('*', num(ri(2, 4)), pow(par(bin('-', num(d + k), num(d))), 2)));
    } },
    { label: '5 · Rot og brøk', make: function () {
      // (√r + (m·q / m) · k) − d
      var r = ri(4, 9), m = ri(2, 6), q = ri(2, 6), k = ri(2, 4), tot = r + q * k;
      return bin('-', bin('+', sq(num(r * r)), bin('*', bin('frac', num(m * q), num(m)), num(k))), num(ri(2, Math.min(9, tot - 1))));
    } },
    { label: '6 · Utfordring', make: function () {
      // a · (b² − c) + (m·q / m)²
      var b = ri(2, 4), m = ri(2, 6), q = ri(2, 4);
      return bin('+', bin('*', num(ri(2, 4)), par(bin('-', pow(num(b), 2), num(ri(1, b * b - 1))))), pow(par(bin('frac', num(m * q), num(m))), 2));
    } }
  ];
  var kOrig = {};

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

  function validPaths(root) {
    var out = {};
    function collectScope(node, path) {
      if (hasParen(node)) {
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
      res = inner.t === 'num' ? inner : par(inner);
    }
    return res;
  }

  function fmtNum(v, wrapNeg) {
    var s = v < 0 ? '−' + Math.abs(v) : String(v);
    return (wrapNeg && v < 0) ? '(' + s + ')' : s;
  }

  function nodeToHtml(n, wrapNeg) {
    if (n.t === 'num') return fmtNum(n.v, wrapNeg);
    if (n.t === 'paren') return '(' + nodeToHtml(n.x, false) + ')';
    if (n.t === 'pow') return nodeToHtml(n.b, true) + '<sup>' + n.e + '</sup>';
    if (n.t === 'sqrt') return '√<span class="rad">' + nodeToHtml(n.x, false) + '</span>';
    if (n.t === 'bin') {
      if (n.op === 'frac') return '<span class="frac"><span>' + nodeToHtml(n.l, false) + '</span><span>' + nodeToHtml(n.r, false) + '</span></span>';
      return nodeToHtml(n.l, false) + ' ' + opSymbol(n.op) + ' ' + nodeToHtml(n.r, true);
    }
    return '';
  }

  function explainWrong(node, root) {
    if (hasParen(root) && !hasParen(node)) return 'Regn ut inni parentesen først!';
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

  function renderKnekkNode(n, path, wrapNeg) {
    var sel = kSelectedPath === path;
    if (n.t === 'num') return '<span class="k-num">' + fmtNum(n.v, wrapNeg) + '</span>';
    if (n.t === 'paren') return '<span class="k-node k-paren">(' + renderKnekkNode(n.x, path + '.x', false) + ')</span>';
    if (n.t === 'sqrt') {
      if (isReady(n)) {
        return '<button type="button" class="k-op-btn' + (sel ? ' selected' : '') + '" data-kpath="' + path + '" aria-label="Kvadratrot av ' + fmtNum(n.x.v, false) + '">√<span class="rad">' + fmtNum(n.x.v, false) + '</span></button>';
      }
      return '<span class="k-node">√<span class="rad">' + renderKnekkNode(n.x, path + '.x', false) + '</span></span>';
    }
    if (n.t === 'pow') {
      if (isReady(n)) {
        return '<button type="button" class="k-op-btn' + (sel ? ' selected' : '') + '" data-kpath="' + path + '" aria-label="' + fmtNum(n.b.v, false) + ' opphøyd i ' + n.e + '">' + fmtNum(n.b.v, true) + '<sup>' + n.e + '</sup></button>';
      }
      return '<span class="k-node">' + renderKnekkNode(n.b, path + '.b', true) + '<button type="button" class="k-op-btn' + (sel ? ' selected' : '') + '" data-kpath="' + path + '" aria-label="Opphøyd i ' + n.e + '"><sup>' + n.e + '</sup></button></span>';
    }
    if (n.t === 'bin') {
      if (n.op === 'frac') {
        if (isReady(n)) {
          return '<button type="button" class="k-op-btn' + (sel ? ' selected' : '') + '" data-kpath="' + path + '" aria-label="' + fmtNum(n.l.v, false) + ' delt på ' + fmtNum(n.r.v, false) + '"><span class="frac"><span>' + fmtNum(n.l.v, false) + '</span><span>' + fmtNum(n.r.v, false) + '</span></span></button>';
        }
        return '<span class="k-node"><span class="frac"><span>' + renderKnekkNode(n.l, path + '.l', false) + '</span><span>' + renderKnekkNode(n.r, path + '.r', false) + '</span></span></span>';
      }
      var opName = n.op === '+' ? 'pluss' : (n.op === '-' ? 'minus' : 'gange');
      var cls = 'k-node' + (sel ? ' active-sub' : '');
      return '<span class="' + cls + '">' +
        renderKnekkNode(n.l, path + '.l', false) +
        '<button type="button" class="k-op-btn' + (sel ? ' selected' : '') + '" data-kpath="' + path + '" aria-label="' + opName + '">' + opSymbol(n.op) + '</button>' +
        renderKnekkNode(n.r, path + '.r', true) +
        '</span>';
    }
    return '';
  }

  function renderKnekkRounds() {
    var box = $('knekk-rounds');
    if (!box) return;
    box.innerHTML = KNEKK_ROUNDS.map(function (r, idx) {
      var done = isSolved('lab_knekk_' + (idx + 1));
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
    if (!exprEl || !kTree) return;

    if (kTree.t === 'num') {
      exprEl.innerHTML = '<span class="k-done-val">= ' + fmtNum(kTree.v, false) + '</span>';
      askEl.hidden = true;
      nextBtn.hidden = kRound >= KNEKK_ROUNDS.length - 1;
    } else {
      exprEl.innerHTML = renderKnekkNode(kTree, 'r', false);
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
    lblEl.innerHTML = nodeToHtml(node, false);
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
    kTrace.push(nodeToHtml(kTree, false));
    kSelectedPath = null;
    $('knekk-ask').hidden = true;

    if (kTree.t === 'num') {
      var taskId = 'lab_knekk_' + (kRound + 1);
      var first = !isSolved(taskId);
      if (typeof awardTask === 'function') awardTask(taskId, 15);
      showKnekkFb('ok', 'Knekt på ' + (kTrace.length - 1) + ' steg! Se den ferdige føringen under.' + (first ? ' +15 XP' : ''));
      renderKnekkRounds();
    } else {
      showKnekkFb('ok', 'Riktig steg! Hva regner du ut nå?');
    }
    renderKnekk();
  }

  // again = true: samme uttrykk på nytt. Ellers trekkes nye tall.
  function startKnekk(idx, again) {
    if (!$('knekk-expr')) return;
    kRound = idx;
    if (!again || !kOrig[idx]) kOrig[idx] = JSON.stringify(KNEKK_ROUNDS[idx].make());
    kTree = JSON.parse(kOrig[idx]);
    kTrace = [nodeToHtml(kTree, false)];
    kSelectedPath = null;
    if ($('knekk-ask')) $('knekk-ask').hidden = true;
    showKnekkFb('', '');
    renderKnekkRounds();
    renderKnekk();
  }

  function initKnekk() {
    if (!$('knekk-expr')) return;
    $('knekk-ask').addEventListener('submit', submitKnekkStep);
    $('knekk-cancel').addEventListener('click', function () { kSelectedPath = null; $('knekk-ask').hidden = true; renderKnekk(); });
    $('knekk-restart').addEventListener('click', function () { startKnekk(kRound, true); });
    $('knekk-next').addEventListener('click', function () { if (kRound < KNEKK_ROUNDS.length - 1) startKnekk(kRound + 1); });
    startKnekk(0);
  }

  // =========================================================================
  // HJELPERE FOR LINEÆRE ALGEBRAUTTRYKK (ax + c)
  // =========================================================================
  function fmtBx(b) { return b === 1 ? 'x' : (b === -1 ? '−x' : (b < 0 ? '−' + Math.abs(b) + 'x' : b + 'x')); }

  function fmtLin(xCoeff, cVal) {
    var parts = [];
    if (xCoeff !== 0) parts.push(fmtBx(xCoeff));
    if (cVal !== 0) {
      if (!parts.length) parts.push(cVal < 0 ? '−' + Math.abs(cVal) : String(cVal));
      else parts.push((cVal > 0 ? '+ ' : '− ') + Math.abs(cVal));
    }
    return parts.length ? parts.join(' ') : '0';
  }

  function parseLin(raw) {
    var s = String(raw || '').toLowerCase().replace(/[−–]/g, '-').replace(/[·×*]/g, '').replace(/\s+/g, '');
    if (!s || !/^[0-9x+\-]+$/.test(s)) return null;
    if (/[+\-]{2,}|[+\-]$/.test(s)) return null;
    var tokens = s.match(/[+\-]?[^+\-]+/g);
    if (!tokens) return null;
    var x = 0, c = 0;
    for (var i = 0; i < tokens.length; i++) {
      var tk = tokens[i];
      if (tk.indexOf('x') !== -1) {
        var m = /^([+\-]?)(\d*)x$/.exec(tk);
        if (!m) return null;
        var sign = m[1] === '-' ? -1 : 1;
        var coef = m[2] === '' ? 1 : Number(m[2]);
        x += sign * coef;
      } else {
        var n = Number(tk);
        if (!isFinite(n)) return null;
        c += n;
      }
    }
    return { x: x, c: c };
  }

  // =========================================================================
  // LAB 2 – MODUS A: AKTIV GANG UT PARENTESER (FYLL REKTANGELET)
  // =========================================================================
  var UT_CHALLENGES = [
    { a: 3, b: 1, c: 4 },
    { a: 4, b: 2, c: 3 },
    { a: 2, b: 3, c: 5 },
    { a: 5, b: 1, c: 2 }
  ];
  var utIdx = 0;
  var utState = 'empty';
  var utGuess = null;

  function renderUtRounds() {
    var box = $('ut-rounds');
    if (!box) return;
    box.innerHTML = UT_CHALLENGES.map(function (ch, idx) {
      var done = isSolved('lab_areal_ut_' + (idx + 1));
      var on = idx === utIdx;
      return '<button type="button" class="btn btn-sm ' + (on ? 'btn-primary' : 'btn-soft') + '" data-uround="' + idx + '">' +
        ch.a + '(' + fmtBx(ch.b) + ' + ' + ch.c + ')' + (done ? ' ✓' : '') + '</button>';
    }).join('');
    Array.prototype.forEach.call(box.querySelectorAll('[data-uround]'), function (b) {
      b.addEventListener('click', function () { loadUtChallenge(Number(b.getAttribute('data-uround'))); });
    });
  }

  function renderUt() {
    var stage = $('ut-stage');
    if (!stage) return;
    var ch = UT_CHALLENGES[utIdx];
    var totalX = ch.a * ch.b, totalC = ch.a * ch.c;
    var filledX = 0, filledC = 0;
    if (utState === 'ok') { filledX = totalX; filledC = totalC; }
    else if (utState === 'hint') { filledX = ch.b; filledC = ch.c; }
    else if (utState === 'guess' && utGuess) { filledX = Math.max(0, utGuess.x); filledC = Math.max(0, utGuess.c); }

    var xRows = '', uRows = '', xi = 0, ci = 0;
    for (var r = 0; r < ch.a; r++) {
      var xr = '', ur = '';
      for (var i = 0; i < ch.b; i++) {
        xi++;
        if (xi <= filledX) xr += '<span class="tile tile-x">x</span>';
        else if (utState === 'guess') xr += '<span class="tile tile-x tile-missing">?</span>';
        else xr += '<span class="tile tile-x tile-empty"></span>';
      }
      for (var j = 0; j < ch.c; j++) {
        ci++;
        if (ci <= filledC) ur += '<span class="tile tile-1">1</span>';
        else if (utState === 'guess') ur += '<span class="tile tile-1 tile-missing">?</span>';
        else ur += '<span class="tile tile-1 tile-empty"></span>';
      }
      xRows += '<div class="areal-row">' + xr + '</div>';
      uRows += '<div class="areal-row">' + ur + '</div>';
    }

    var splitCls = (utState === 'ok' || utState === 'hint') ? ' split' : '';
    var tagX = utState === 'ok' ? (ch.a + ' · ' + fmtBx(ch.b) + ' = ' + totalX + 'x') : (utState === 'hint' ? (ch.a + ' rader med ' + fmtBx(ch.b)) : '');
    var tagC = utState === 'ok' ? (ch.a + ' · ' + ch.c + ' = ' + totalC) : (utState === 'hint' ? (ch.a + ' rader med ' + ch.c) : '');

    stage.innerHTML =
      '<div class="areal-wrap">' +
        '<div class="areal-dim-y" title="Høyde">' + ch.a + '</div>' +
        '<div class="areal-groups' + splitCls + '">' +
          '<div class="areal-group">' +
            '<div class="areal-dim-x">' + fmtBx(ch.b) + '</div>' +
            '<div class="areal-grid">' + xRows + '</div>' +
            '<div class="areal-area-tag">' + tagX + '</div>' +
          '</div>' +
          '<div class="areal-group">' +
            '<div class="areal-dim-x">+ ' + ch.c + '</div>' +
            '<div class="areal-grid">' + uRows + '</div>' +
            '<div class="areal-area-tag">' + tagC + '</div>' +
          '</div>' +
        '</div>' +
      '</div>';
  }

  function loadUtChallenge(idx) {
    if (!$('ut-stage')) return;
    utIdx = idx % UT_CHALLENGES.length;
    var ch = UT_CHALLENGES[utIdx];
    utGuess = null;
    utState = isSolved('lab_areal_ut_' + (utIdx + 1)) ? 'ok' : 'empty';
    $('ut-chal-q').textContent = ch.a + '(' + fmtBx(ch.b) + ' + ' + ch.c + ') =';
    $('ut-chal-inp').value = '';
    var fb = $('ut-chal-fb');
    if (utState === 'ok') {
      fb.className = 'feedback-box show ok';
      fb.textContent = 'Løst! ' + ch.a + '(' + fmtBx(ch.b) + ' + ' + ch.c + ') = ' + (ch.a * ch.b) + 'x + ' + (ch.a * ch.c) + '.';
    } else {
      fb.className = 'feedback-box';
      fb.textContent = '';
    }
    renderUtRounds();
    renderUt();
  }

  function checkUtChallenge(e) {
    e.preventDefault();
    var ch = UT_CHALLENGES[utIdx];
    var ab = ch.a * ch.b, ac = ch.a * ch.c;
    var parsed = parseLin($('ut-chal-inp').value);
    var fb = $('ut-chal-fb');
    if (!parsed) {
      fb.className = 'feedback-box show err';
      fb.textContent = 'Skriv et uttrykk som f.eks. ' + ab + 'x + ' + ac + '.';
      return;
    }
    if (parsed.x === ab && parsed.c === ac) {
      var id = 'lab_areal_ut_' + (utIdx + 1);
      var first = !isSolved(id);
      if (typeof awardTask === 'function') awardTask(id, 15);
      utState = 'ok';
      renderUtRounds();
      renderUt();
      fb.className = 'feedback-box show ok';
      fb.textContent = 'Fullt rektangel! ' + ch.a + '(' + fmtBx(ch.b) + ' + ' + ch.c + ') = ' + ab + 'x + ' + ac + '.' + (first ? ' +15 XP' : '');
      return;
    }
    utGuess = parsed;
    utState = 'guess';
    renderUt();
    fb.className = 'feedback-box show err';
    if (parsed.x === ab && parsed.c === ch.c) {
      fb.textContent = 'Se på de røde rutene! Du glemte å gange ' + ch.a + ' med ' + ch.c + ' – det mangler ' + (ch.a - 1) + ' rader (' + (ac - ch.c) + ' ener-ruter)!';
    } else if (parsed.c === ac && parsed.x === ch.b) {
      fb.textContent = 'Se på de røde rutene! Du glemte å gange ' + ch.a + ' med ' + fmtBx(ch.b) + ' – det mangler ' + (ab - ch.b) + ' x-fliser!';
    } else if (parsed.x > ab || parsed.c > ac) {
      fb.textContent = 'Det ble for mange fliser! Sjekk hvor mange x-er og enere som får plass i ' + ch.a + ' rader.';
    } else {
      fb.textContent = 'Rektangelet er ikke fullt ennå – se på de røde rutene som mangler og prøv igjen!';
    }
  }

  // =========================================================================
  // LAB 2 – MODUS B: MINUS FORAN PARENTES (FLIS-SNUING OG NULLPAR)
  // =========================================================================
  var MIN_ROUNDS = [
    { expr: '−(2x − 3)', outX: 0, outC: 0, inX: 2, inC: -3 },
    { expr: '5x − (2x + 3)', outX: 5, outC: 0, inX: 2, inC: 3 },
    { expr: '4x + 2 − (x − 3)', outX: 4, outC: 2, inX: 1, inC: -3 },
    { expr: '3x − 2 − (2x − 4)', outX: 3, outC: -2, inX: 2, inC: -4 }
  ];
  var minIdx = 0;
  var minStep = 0;
  var minJustFlipped = false;

  function tileHtml(kind, extraCls) {
    var cls = extraCls ? ' ' + extraCls : '';
    if (kind === 'px') return '<span class="tile tile-x' + cls + '">+x</span>';
    if (kind === 'nx') return '<span class="tile tile-neg-x' + cls + '">−x</span>';
    if (kind === 'p1') return '<span class="tile tile-1' + cls + '">+1</span>';
    return '<span class="tile tile-neg-1' + cls + '">−1</span>';
  }

  function makeTiles(xCount, cCount, extraCls) {
    var html = '';
    var i;
    for (i = 0; i < Math.abs(xCount); i++) html += tileHtml(xCount > 0 ? 'px' : 'nx', extraCls);
    for (i = 0; i < Math.abs(cCount); i++) html += tileHtml(cCount > 0 ? 'p1' : 'n1', extraCls);
    return html;
  }

  function nullPairsCount(r) {
    var fx = -r.inX, fc = -r.inC;
    var px = (r.outX * fx < 0) ? Math.min(Math.abs(r.outX), Math.abs(fx)) : 0;
    var pc = (r.outC * fc < 0) ? Math.min(Math.abs(r.outC), Math.abs(fc)) : 0;
    return { x: px, c: pc, total: px + pc };
  }

  function renderMinRounds() {
    var box = $('min-rounds');
    if (!box) return;
    box.innerHTML = MIN_ROUNDS.map(function (r, idx) {
      var done = isSolved('lab_areal_min_' + (idx + 1));
      var on = idx === minIdx;
      return '<button type="button" class="btn btn-sm ' + (on ? 'btn-primary' : 'btn-soft') + '" data-mround="' + idx + '">' +
        r.expr + (done ? ' ✓' : '') + '</button>';
    }).join('');
    Array.prototype.forEach.call(box.querySelectorAll('[data-mround]'), function (b) {
      b.addEventListener('click', function () { loadMinRound(Number(b.getAttribute('data-mround'))); });
    });
  }

  function renderMin() {
    var stage = $('min-stage');
    if (!stage) return;
    var r = MIN_ROUNDS[minIdx];
    var np = nullPairsCount(r);
    var resX = r.outX - r.inX;
    var resC = r.outC - r.inC;

    $('min-expr-title').textContent = r.expr;
    $('min-chal-q').textContent = r.expr + ' =';
    $('min-flip-btn').hidden = minStep > 0;
    $('min-cancel-btn').hidden = !(minStep === 1 && np.total > 0);

    if (minStep === 0) {
      var leftBox = (r.outX !== 0 || r.outC !== 0)
        ? '<div class="min-group" aria-label="Utenfor parentesen">' + makeTiles(r.outX, r.outC) + '</div>'
        : '';
      stage.innerHTML =
        '<div class="min-board">' +
          leftBox +
          '<div class="min-paren-wrap">' +
            '<button type="button" class="min-sign" id="min-sign-btn" title="Klikk for å snu fortegnene i parentesen" aria-label="Minus foran parentesen – snu fortegn">−</button>' +
            '<div class="min-paren-box" aria-label="Inni parentesen">' + makeTiles(r.inX, r.inC) + '</div>' +
          '</div>' +
        '</div>' +
        '<div class="min-status-line">Klikk på den røde minusknappen (<strong>−</strong>) for å løse opp parentesen og snu fortegnene!</div>';
      var signBtn = $('min-sign-btn');
      if (signBtn) signBtn.addEventListener('click', doMinFlip);
    } else if (minStep === 1) {
      var fx = -r.inX, fc = -r.inC;
      var flipCls = minJustFlipped ? 'flipped' : '';
      var tiles = '';
      var outXPos = r.outX > 0, outCPos = r.outC > 0;
      var i;
      for (i = 0; i < Math.abs(r.outX); i++) tiles += tileHtml(outXPos ? 'px' : 'nx', i < np.x ? 'pair-hl' : '');
      for (i = 0; i < Math.abs(fx); i++) tiles += tileHtml(fx > 0 ? 'px' : 'nx', (i < np.x ? 'pair-hl ' : '') + flipCls);
      for (i = 0; i < Math.abs(r.outC); i++) tiles += tileHtml(outCPos ? 'p1' : 'n1', i < np.c ? 'pair-hl' : '');
      for (i = 0; i < Math.abs(fc); i++) tiles += tileHtml(fc > 0 ? 'p1' : 'n1', (i < np.c ? 'pair-hl ' : '') + flipCls);

      var note = np.total > 0
        ? '<div class="min-null-note">Fant ' + np.total + ' nullpar (+ og − med grønn ramme). Klikk «Fjern nullpar»!</div>'
        : '<div class="min-status-line">Alle fortegn i parentesen er snudd! Tell flisene og skriv svaret under.</div>';

      stage.innerHTML =
        '<div class="min-board"><div class="min-group">' + tiles + '</div></div>' + note;
      minJustFlipped = false;
    } else {
      stage.innerHTML =
        '<div class="min-board"><div class="min-group">' + makeTiles(resX, resC) + '</div></div>' +
        '<div class="min-null-note">Nullparene er borte! Nå ser du svaret rett på flisene – skriv det under.</div>';
    }
  }

  function doMinFlip() {
    if (minStep !== 0) return;
    minStep = 1;
    minJustFlipped = true;
    renderMin();
  }

  function doMinCancel() {
    if (minStep !== 1) return;
    minStep = 2;
    renderMin();
  }

  function loadMinRound(idx) {
    if (!$('min-stage')) return;
    minIdx = idx % MIN_ROUNDS.length;
    minStep = 0;
    minJustFlipped = false;
    $('min-chal-inp').value = '';
    var fb = $('min-chal-fb');
    var r = MIN_ROUNDS[minIdx];
    if (isSolved('lab_areal_min_' + (minIdx + 1))) {
      fb.className = 'feedback-box show ok';
      fb.textContent = 'Løst! ' + r.expr + ' = ' + fmtLin(r.outX - r.inX, r.outC - r.inC) + '.';
    } else {
      fb.className = 'feedback-box';
      fb.textContent = '';
    }
    renderMinRounds();
    renderMin();
  }

  function checkMinChallenge(e) {
    e.preventDefault();
    var r = MIN_ROUNDS[minIdx];
    var wantX = r.outX - r.inX, wantC = r.outC - r.inC;
    var parsed = parseLin($('min-chal-inp').value);
    var fb = $('min-chal-fb');
    if (!parsed) {
      fb.className = 'feedback-box show err';
      fb.textContent = 'Skriv et uttrykk som f.eks. 2x − 1.';
      return;
    }
    if (parsed.x === wantX && parsed.c === wantC) {
      var id = 'lab_areal_min_' + (minIdx + 1);
      var first = !isSolved(id);
      if (typeof awardTask === 'function') awardTask(id, 15);
      minStep = nullPairsCount(r).total > 0 ? 2 : 1;
      renderMinRounds();
      renderMin();
      fb.className = 'feedback-box show ok';
      fb.textContent = 'Riktig! ' + r.expr + ' = ' + fmtLin(wantX, wantC) + '.' + (first ? ' +15 XP' : '');
    } else if (parsed.x === wantX && parsed.c === r.outC + r.inC) {
      fb.className = 'feedback-box show err';
      fb.textContent = 'Nesten! Husk at minustegnet foran parentesen snur fortegnet på det siste leddet også!';
    } else {
      fb.className = 'feedback-box show err';
      fb.textContent = 'Ikke helt. Bruk «Snu fortegn» og «Fjern nullpar» for å se hvilke fliser som blir igjen.';
    }
  }

  function initArealGangeUt() {
    if (!$('ut-stage') && !$('min-stage')) return;
    var modeBtns = Array.prototype.slice.call(document.querySelectorAll('[data-areal-mode]'));
    modeBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var m = btn.getAttribute('data-areal-mode');
        modeBtns.forEach(function (b) {
          var on = b === btn;
          b.setAttribute('aria-pressed', on ? 'true' : 'false');
          b.className = 'btn btn-sm ' + (on ? 'btn-primary' : 'btn-soft');
        });
        if ($('areal-mode-ut')) $('areal-mode-ut').hidden = m !== 'ut';
        if ($('areal-mode-min')) $('areal-mode-min').hidden = m !== 'min';
        if (m === 'ut') renderUt();
        else if (m === 'min') renderMin();
      });
    });

    if ($('ut-chal-form')) {
      $('ut-chal-form').addEventListener('submit', checkUtChallenge);
      $('ut-hint-btn').addEventListener('click', function () {
        if (utState === 'ok') return;
        utState = utState === 'hint' ? 'empty' : 'hint';
        renderUt();
      });
      loadUtChallenge(0);
    }

    if ($('min-chal-form')) {
      $('min-flip-btn').addEventListener('click', doMinFlip);
      $('min-cancel-btn').addEventListener('click', doMinCancel);
      $('min-reset-btn').addEventListener('click', function () { minStep = 0; renderMin(); });
      $('min-chal-form').addEventListener('submit', checkMinChallenge);
      loadMinRound(0);
    }
  }

  // =========================================================================
  // LAB 2 – MODUS C: FAKTORISER
  // =========================================================================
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
      var done = isSolved('lab_areal_fak_' + (idx + 1));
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
      var id = 'lab_areal_fak_' + (fakIdx + 1);
      var first = !isSolved(id);
      if (typeof awardTask === 'function') awardTask(id, 15);
      fb.className = 'feedback-box show ok';
      fb.textContent = 'Perfekt rektangel! ' + prob.bx + 'x + ' + prob.c + ' = ' + r + '(' + fmtBx(qx) + ' + ' + qc + ').' + (first ? ' +15 XP' : '');
      renderFakRounds();
    }
  }

  function initArealFak() {
    if (!$('fak-stage')) return;
    $('fak-minus').addEventListener('click', function () { if (fakRows > 1) { fakRows--; renderFak(); } });
    $('fak-plus').addEventListener('click', function () { if (fakRows < 6) { fakRows++; renderFak(); } });
    renderFakRounds();
    renderFak();
  }

  // Eksporter generator-test for uavhengig kontroll
  window.matte.labTest = { rounds: KNEKK_ROUNDS, validPaths: validPaths, getByPath: getByPath, evalReady: evalReady, replaceAtPath: replaceAtPath };

  document.addEventListener('DOMContentLoaded', function () {
    initTabs();
    initKnekk();
    initArealGangeUt();
    initArealFak();

    function syncProgress() {
      renderKnekkRounds();
      renderUtRounds();
      renderMinRounds();
      renderFakRounds();
    }
    window.matte.hooks.render.push(syncProgress);
    window.matte.hooks.reset.push(function () {
      syncProgress();
      if ($('knekk-expr')) startKnekk(kRound, true);
      if ($('ut-stage')) loadUtChallenge(utIdx);
      if ($('min-stage')) loadMinRound(minIdx);
      if ($('fak-stage')) { fakRows = 1; renderFak(); }
    });
  });
})();
