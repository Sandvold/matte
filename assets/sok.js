/* Søkeboks: søker i sider og delemner. #tagg viser alt med den taggen, for eksempel #potenser eller #8-trinn. */
(function () {
  var q = document.getElementById('site-q'), box = document.getElementById('site-res');
  if (!q || !box) return;
  var data = null, loading = false, sel = -1, links = [];
  function load(cb) {
    if (data) return cb();
    if (loading) return;
    loading = true;
    fetch('/assets/sok.json').then(function (r) { return r.json(); }).then(function (d) { data = d; cb(); }).catch(function () { loading = false; });
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function norm(s) { return String(s).toLowerCase(); }
  function hit(text, words) {
    var out = esc(text);
    words.forEach(function (w) { if (w.length > 1) out = out.replace(new RegExp('(' + w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'ig'), '<mark>$1</mark>'); });
    return out;
  }
  function run() {
    var raw = q.value.trim();
    if (!raw) { close(); return; }
    var words = norm(raw).split(/\s+/).filter(Boolean), tags = [], terms = [];
    words.forEach(function (w) { if (w.charAt(0) === '#' && w.length > 1) tags.push(w.slice(1)); else terms.push(w.replace(/^#/, '')); });
    var res = [];
    data.forEach(function (e) {
      var k = e.k.map(norm), t = norm(e.t), x = norm(e.x), score = 0;
      for (var i = 0; i < tags.length; i++) {
        if (!k.some(function (v) { return v.indexOf(tags[i]) === 0; })) return;
        score += 5;
      }
      for (var j = 0; j < terms.length; j++) {
        var w = terms[j];
        if (t.indexOf(w) !== -1) score += 6;
        else if (k.some(function (v) { return v.indexOf(w) !== -1; })) score += 3;
        else if (x.indexOf(w) !== -1) score += 1;
        else return;
      }
      if (e.u.indexOf('#') !== -1) score += 1;
      res.push([score, e]);
    });
    res.sort(function (a, b) { return b[0] - a[0]; });
    res = res.slice(0, 8);
    if (!res.length) { box.innerHTML = '<div class="tomt">Ingen treff. Prøv et annet ord, eller en tagg som #potenser.</div>'; open(); return; }
    box.innerHTML = res.map(function (r) {
      var e = r[1], snip = e.x, hs = terms.length ? norm(e.x).indexOf(terms[0]) : -1;
      if (hs > 60) snip = '… ' + e.x.slice(hs - 40);
      snip = snip.slice(0, 130) + (snip.length > 130 ? '…' : '');
      var tg = e.k.filter(function (v) { return v !== 'side' && v !== 'delemne'; }).map(function (v) { return '<span class="tag">#' + esc(v) + '</span>'; }).join('');
      return '<a href="' + esc(e.u) + '"><b>' + hit(e.t, terms) + (e.p && e.p !== e.t ? ' <small style="display:inline">· ' + esc(e.p) + '</small>' : '') + '</b><small>' + hit(snip, terms) + '</small>' + tg + '</a>';
    }).join('');
    open();
  }
  function open() { box.hidden = false; q.setAttribute('aria-expanded', 'true'); links = [].slice.call(box.querySelectorAll('a')); sel = -1; }
  function close() { box.hidden = true; q.setAttribute('aria-expanded', 'false'); sel = -1; }
  function mark() { links.forEach(function (a, i) { a.classList.toggle('on', i === sel); }); if (links[sel]) links[sel].scrollIntoView({ block: 'nearest' }); }
  q.addEventListener('input', function () { load(run); });
  q.addEventListener('focus', function () { load(function () { if (q.value.trim()) run(); }); });
  q.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape') { close(); q.blur(); }
    else if (ev.key === 'ArrowDown' && links.length) { ev.preventDefault(); sel = (sel + 1) % links.length; mark(); }
    else if (ev.key === 'ArrowUp' && links.length) { ev.preventDefault(); sel = (sel - 1 + links.length) % links.length; mark(); }
    else if (ev.key === 'Enter') { var a = links[sel >= 0 ? sel : 0]; if (a) { location.href = a.getAttribute('href'); close(); } }
  });
  box.addEventListener('click', function (ev) { var a = ev.target.closest && ev.target.closest('a'); if (a) { setTimeout(close, 50); } });
  document.addEventListener('click', function (ev) { if (!ev.target.closest('#site-search')) close(); });
  document.addEventListener('keydown', function (ev) { if (ev.key === '/' && !/INPUT|TEXTAREA|SELECT/.test((document.activeElement || {}).tagName || '')) { ev.preventDefault(); q.focus(); } });
})();
