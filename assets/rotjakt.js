/* Rotjakten (demo): dra i hjørnet av et hagebed og finn kvadratroten som sidelengde.
   Hele spillet regnes i nettleseren. Ingen fasit ligger i repoet: svaret er alltid sqrt(areal). */
(function () {
  var root = document.getElementById('rot-app');
  if (!root) return;
  var MAX = 16, NS = 'http://www.w3.org/2000/svg';
  function pick(a) { return a[Math.floor(Math.random() * a.length)]; }
  function tall(x) { return String(Math.round(x * 100) / 100).replace('.', ','); }
  function esc(s) { return String(s).replace(/[&<>]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]; }); }

  /* Fem runder: stigende vanskelighet, og alle sluttsvar er hele tall eller én desimal. */
  function lagRunder() {
    var sum = pick([[9, 16], [36, 64], [25, 144], [81, 144]]);
    var ikkeRot1 = pick([50, 70, 90, 110]), ikkeRot2 = pick([130, 150, 180, 200]);
    return [
      { A: pick([16, 25, 36, 49]), tekst: 'Hagen skal ha et kvadratisk bed på {A} fliser. Dra i hjørnet til sidene er riktig lange.', type: 'hel' },
      { A: pick([81, 100, 121, 144]), tekst: 'Nå skal bedet ha {A} fliser. Hvor lange blir sidene?', type: 'hel' },
      { A: sum[0] + sum[1], tekst: 'To bed på {a} og {b} fliser slås sammen til ett kvadratisk bed. Hvor lang blir siden?', a: sum[0], b: sum[1], type: 'sum' },
      { A: ikkeRot1, tekst: 'Bedet skal ha {A} fliser, men ingen hel side passer. Finn siden med én desimal.', type: 'desimal' },
      { A: ikkeRot2, tekst: 'Siste bed: {A} fliser. Finn siden med én desimal.', type: 'desimal' }
    ];
  }

  var runder, r, s, forsok, ferdig, losning;

  function start() { runder = lagRunder(); r = 0; forsok = 0; ferdig = false; nyRunde(); }
  function nyRunde() { s = 1; losning = false; tegn(); }

  function areal() { return Math.round(s * s * 100) / 100; }
  function rund() { return runder[r]; }
  function tekst(q) { return q.tekst.replace('{A}', '<b>' + q.A + '</b>').replace('{a}', '<b>' + q.a + '</b>').replace('{b}', '<b>' + q.b + '</b>'); }

  function bedInnhold() {
    var cells = '', i, j, fl = Math.floor(s + 1e-9), frac = Math.round((s - fl) * 10) / 10;
    for (i = 0; i < MAX; i++) for (j = 0; j < MAX; j++) cells += '<rect x="' + i + '" y="' + j + '" width="1" height="1" class="r-bakke"/>';
    for (i = 0; i < fl; i++) for (j = 0; j < fl; j++) cells += '<rect x="' + i + '" y="' + j + '" width="1" height="1" class="r-flis ' + ((i + j) % 2 ? 'b' : 'a') + '"/>';
    if (frac > 0) cells += '<rect x="' + fl + '" y="0" width="' + frac + '" height="' + (fl + frac) + '" class="r-rand"/><rect x="0" y="' + fl + '" width="' + fl + '" height="' + frac + '" class="r-rand"/>';
    for (i = 1; i <= MAX; i++) cells += '<text x="' + (i - 0.5) + '" y="-0.35" class="r-tick' + (i <= fl ? ' pa' : '') + '">' + i + '</text><text x="-0.45" y="' + (i - 0.35) + '" class="r-tick' + (i <= fl ? ' pa' : '') + '">' + i + '</text>';
    return cells + '<rect x="0" y="0" width="' + s + '" height="' + s + '" class="r-gjerde"/>';
  }

  /* Bygger oppsettet én gang per bed. Under dra og knappetrykk oppdateres bare innholdet, slik at pekeren beholdes. */
  function tegn() {
    if (ferdig) { slutt(); return; }
    var q = rund(), prikker = runder.map(function (_, i) { return '<span class="r-prikk' + (i < r ? ' ok' : i === r ? ' na' : '') + '"></span>'; }).join('');
    var mini = q.type === 'sum' ? '<div class="r-bed2" aria-hidden="true"><span style="width:' + Math.sqrt(q.a) * 7 + 'px;height:' + Math.sqrt(q.a) * 7 + 'px">' + q.a + '</span><em>+</em><span style="width:' + Math.sqrt(q.b) * 7 + 'px;height:' + Math.sqrt(q.b) * 7 + 'px">' + q.b + '</span></div>' : '';
    root.innerHTML =
      '<div class="r-top"><span class="kicker" style="margin:0">Bed ' + (r + 1) + ' av ' + runder.length + '</span><span class="r-prikker" aria-hidden="true">' + prikker + '</span></div>' +
      '<p class="r-oppdrag">' + tekst(q) + '</p>' + mini +
      '<div class="r-spill"><div class="r-brett"><svg id="rot-svg" viewBox="-1.1 -1.1 ' + (MAX + 1.5) + ' ' + (MAX + 1.5) + '" role="group" aria-label="Hagebed. Dra i hjørnet for å endre siden.">' +
      '<g id="rot-bed"></g><circle id="rot-h" r="0.6" class="r-hank" tabindex="0" role="slider" aria-label="Sidelengde" aria-valuemin="1" aria-valuemax="' + MAX + '"/></svg></div><div class="r-panel">' +
      '<p class="r-regn" aria-live="polite"><span id="rot-regn"></span><small>side · side = areal</small></p>' +
      '<div class="r-meter" aria-hidden="true"><i id="rot-fyll"></i><b id="rot-mal"></b></div><p class="r-status" id="rot-status"></p>' +
      '<div class="r-knapper" role="group" aria-label="Endre sidelengden"><button type="button" class="btn btn-soft btn-sm" data-d="-1">−1</button><button type="button" class="btn btn-soft btn-sm" data-d="-0.1">−0,1</button><button type="button" class="btn btn-soft btn-sm" data-d="0.1">+0,1</button><button type="button" class="btn btn-soft btn-sm" data-d="1">+1</button></div>' +
      '<div class="r-row"><button type="button" class="btn btn-primary" id="rot-las">Lås inn bedet</button></div>' +
      '<div id="rot-fb" aria-live="polite"></div></div></div>';
    kobl(); oppdater();
  }

  function oppdater() {
    var q = rund(), ar = areal(), top = q.A * 1.35;
    document.getElementById('rot-bed').innerHTML = bedInnhold();
    var h = document.getElementById('rot-h'); h.setAttribute('cx', s); h.setAttribute('cy', s); h.setAttribute('aria-valuenow', tall(s));
    document.getElementById('rot-regn').innerHTML = tall(s) + ' · ' + tall(s) + ' = <b>' + tall(ar) + '</b>';
    document.getElementById('rot-fyll').style.width = Math.min(ar / top, 1) * 100 + '%';
    document.getElementById('rot-mal').style.left = q.A / top * 100 + '%';
    document.getElementById('rot-status').textContent = ar === q.A ? 'Akkurat!' : ar < q.A ? 'For lite. Det mangler ' + tall(Math.round((q.A - ar) * 100) / 100) + ' fliser.' : 'For stort. Det er ' + tall(Math.round((ar - q.A) * 100) / 100) + ' fliser for mye.';
  }

  function sett(ny) {
    if (losning) return;
    ny = Math.round(Math.min(MAX, Math.max(1, ny)) * 10) / 10;
    if (ny === s) return; s = ny; oppdater();
    var fb = document.getElementById('rot-fb'); if (fb) fb.innerHTML = '';
  }

  function kobl() {
    Array.prototype.forEach.call(root.querySelectorAll('[data-d]'), function (b) { b.onclick = function () { sett(s + parseFloat(b.dataset.d)); }; });
    var svg = document.getElementById('rot-svg'), h = document.getElementById('rot-h'), drar = false;
    function fraPeker(e) {
      var p = svg.createSVGPoint(); p.x = e.clientX; p.y = e.clientY;
      var u = p.matrixTransform(svg.getScreenCTM().inverse());
      sett(Math.round((u.x + u.y) / 2));
    }
    svg.addEventListener('pointerdown', function (e) { drar = true; try { svg.setPointerCapture(e.pointerId); } catch (x) {} fraPeker(e); e.preventDefault(); });
    svg.addEventListener('pointermove', function (e) { if (drar) fraPeker(e); });
    svg.addEventListener('pointerup', function () { drar = false; });
    svg.addEventListener('pointercancel', function () { drar = false; });
    h.addEventListener('keydown', function (e) {
      var k = e.key, d = k === 'ArrowRight' || k === 'ArrowUp' ? 1 : k === 'ArrowLeft' || k === 'ArrowDown' ? -1 : 0;
      if (!d) return; e.preventDefault(); sett(s + d * (e.shiftKey ? 0.1 : 1));
    });
    document.getElementById('rot-las').onclick = las;
  }

  function melding(ok, html) { var el = document.getElementById('rot-fb'); el.innerHTML = '<div class="r-msg ' + (ok ? 'ok' : 'no') + '">' + html + '</div>'; }

  function las() {
    var q = rund(), ar = areal(), riktig;
    forsok++;
    if (q.type === 'desimal') riktig = Math.abs(s - Math.sqrt(q.A)) < 0.05;
    else riktig = ar === q.A;
    if (!riktig) {
      var h = '<b>Ikke helt.</b> ' + (q.type === 'desimal' ? 'Med side ' + tall(s) + ' blir arealet ' + tall(ar) + ', og du trenger ' + q.A + '. Prøv å justere med 0,1 om gangen.' : 'Arealet ble ' + tall(ar) + ', men du trenger ' + q.A + '.');
      if (q.type === 'sum' && s === Math.sqrt(q.a) + Math.sqrt(q.b)) h += ' Du har lagt sammen sidene (' + tall(Math.sqrt(q.a)) + ' + ' + tall(Math.sqrt(q.b)) + '). Det er <b>arealene</b> som skal legges sammen.';
      melding(false, h); return;
    }
    losning = true;
    var f;
    if (q.type === 'desimal') {
      var lo = Math.floor(s);
      f = '√' + q.A + ' ≈ <b>' + tall(s) + '</b>, fordi ' + tall(s) + ' · ' + tall(s) + ' = ' + tall(ar) + ', som er nær ' + q.A + '. Siden ' + lo + ' · ' + lo + ' = ' + lo * lo + ' og ' + (lo + 1) + ' · ' + (lo + 1) + ' = ' + (lo + 1) * (lo + 1) + ', ligger rota mellom ' + lo + ' og ' + (lo + 1) + '.';
    } else if (q.type === 'sum') {
      f = '√(' + q.a + ' + ' + q.b + ') = √' + q.A + ' = <b>' + tall(s) + '</b>. Husk: √' + q.a + ' + √' + q.b + ' = ' + (Math.sqrt(q.a) + Math.sqrt(q.b)) + ' er ikke det samme.';
    } else f = '√' + q.A + ' = <b>' + tall(s) + '</b>, fordi ' + tall(s) + ' · ' + tall(s) + ' = ' + q.A + '. Kvadratroten er sidelengden i et kvadrat med det arealet.';
    document.getElementById('rot-las').parentNode.innerHTML = '';
    melding(true, '<b>Riktig!</b> ' + f);
    var rad = document.querySelector('.r-row'); rad.innerHTML = '<button type="button" class="btn btn-primary" id="rot-neste">' + (r + 1 >= runder.length ? 'Se resultat' : 'Neste bed →') + '</button>';
    document.getElementById('rot-neste').onclick = function () { r++; if (r >= runder.length) ferdig = true; else { s = 1; losning = false; } tegn(); };
    document.getElementById('rot-neste').focus();
  }

  function slutt() {
    try { window.awardTask && window.awardTask('demo_rotjakt', 10); } catch (e) {}
    root.innerHTML = '<div class="r-slutt"><div class="r-stor">Hagen er ferdig!</div><p>Du fant sidene i alle fem bedene på ' + forsok + ' forsøk. Kvadratroten er sidelengden når du kjenner arealet.</p>' +
      '<div class="r-row" style="justify-content:center"><button type="button" class="btn btn-primary" id="rot-ny">Ny hage</button></div></div>';
    document.getElementById('rot-ny').onclick = start;
  }
  start();
})();
