// Felles for alle sider: fremdrift (XP), tema, HUD og hjelpefunksjoner.
// Fremdriften lagres i localStorage og deles mellom alle sidene på domenet.
window.matte = window.matte || { hooks: { boot: [], render: [], reset: [] } };
function runHooks(name) {
  (window.matte.hooks[name] || []).forEach(function (fn) { try { fn(); } catch (e) { console.error(e); } });
}
    const STORAGE_KEY = 'matte_lab_state_v1';
    let appState = {
      xp: 0,
      solvedIds: []
    };

    function loadAppState() {
      try {
        const raw = window.localStorage ? window.localStorage.getItem(STORAGE_KEY) : null;
        if (raw) {
          const parsed = JSON.parse(raw);
          if (parsed && typeof parsed === 'object') {
            appState = Object.assign({}, appState, parsed);
          }
        }
      } catch (e) {
        // Ignore storage errors gracefully
      }
      if (!Array.isArray(appState.solvedIds)) appState.solvedIds = [];

      if (appState.theme) setTheme(appState.theme);
      updateHud();
      runHooks('render');
    }

    function saveAppState() {
      try {
        if (window.localStorage) {
          window.localStorage.setItem(STORAGE_KEY, JSON.stringify(appState));
        }
      } catch (e) {
        // Ignore storage errors gracefully
      }
    }

    function updateHud() {
      const xpEl = document.getElementById('hud-xp');
      const doneEl = document.getElementById('hud-done');
      if (xpEl) xpEl.textContent = String(appState.xp || 0);
      if (doneEl) doneEl.textContent = String((appState.solvedIds || []).length);
    }

    function awardTask(taskId, points) {
      if (!appState.solvedIds) appState.solvedIds = [];
      if (appState.solvedIds.indexOf(taskId) === -1) {
        appState.solvedIds.push(taskId);
        appState.xp = (appState.xp || 0) + points;
        updateHud();
        saveAppState();
      }
    }

    function resetProgress(btn) {
      if (!btn) return;
      if (btn.dataset.armed !== 'true') {
        btn.dataset.armed = 'true';
        btn.textContent = 'Trykk igjen for å nullstille';
        setTimeout(function() {
          if (btn.dataset.armed === 'true') {
            btn.dataset.armed = 'false';
            btn.textContent = 'Nullstill fremdrift';
          }
        }, 4000);
        return;
      }
      btn.dataset.armed = 'false';
      btn.textContent = 'Nullstill fremdrift';
      var valgtTema = appState.theme;
      appState = { xp: 0, solvedIds: [] };
      if (valgtTema) { appState.theme = valgtTema; setTheme(valgtTema); }
      updateHud();
      runHooks('render');
      runHooks('reset');
      saveAppState();
    }

    // ---------- MIND MAP NAVIGATION ----------
    function jumpToSection(id) {
      const target = document.getElementById(id);
      if (!target) return;
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      target.classList.add('highlight-pulse');
      setTimeout(function() {
        target.classList.remove('highlight-pulse');
      }, 1400);
    }

    // ---------- THEME SWITCHER ----------
    function setTheme(themeName) {
      const valid = ['emerald', 'ocean', 'berry'];
      const chosen = valid.indexOf(themeName) !== -1 ? themeName : 'emerald';
      if (chosen === 'emerald') {
        document.documentElement.removeAttribute('data-theme');
      } else {
        document.documentElement.setAttribute('data-theme', chosen);
      }
      const btns = document.querySelectorAll('[data-theme-btn]');
      for (let i = 0; i < btns.length; i++) {
        btns[i].classList.toggle('active', btns[i].getAttribute('data-theme-btn') === chosen);
      }
      appState.theme = chosen;
      saveAppState();
    }


document.addEventListener('DOMContentLoaded', function () {
  if (window.lucide) window.lucide.createIcons();
  runHooks('boot');
  loadAppState();
});
