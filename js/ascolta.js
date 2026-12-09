/* Ascolta la puntata: lettura ad alta voce con la sintesi vocale del browser */
(function () {
  var synth = window.speechSynthesis;
  var article = document.querySelector('article.chapter');
  var bar = document.querySelector('.topbar');
  if (!synth || !article || !bar) return;

  var CHIAVE = 'diario-pos-' + location.pathname.split('/').pop();
  var PRONUNCIA = [[/\bStrahd\b/g, 'Strad'], [/\bIreena\b/g, 'Irina']];
  var blocks = [], idx = 0, stato = 'fermo', voce = null, giro = 0, vel = 1, lock = null;

  function mem(k, v) {
    try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; }
  }

  function raccogli() {
    blocks = [];
    article.querySelectorAll('h3, h4, p, li, blockquote').forEach(function (el) {
      if (el.closest('figure') || el.closest('dialog')) return;
      if (el.tagName === 'P' && el.closest('blockquote, li')) return;
      var c = el.cloneNode(true);
      c.querySelectorAll('button, .sigillo, small').forEach(function (b) { b.remove(); });
      var t = c.textContent.replace(/\s+/g, ' ').trim();
      PRONUNCIA.forEach(function (p) { t = t.replace(p[0], p[1]); });
      if (t) blocks.push({ el: el, testo: t });
    });
  }
  raccogli();

  function scegliVoce() {
    var v = synth.getVoices().filter(function (x) { return /^it/i.test(x.lang); });
    var pref = v.filter(function (x) { return /google|natural|online|enhanced|premium|alice|luca|federica/i.test(x.name); });
    voce = pref[0] || v[0] || null;
  }
  scegliVoce();
  if ('onvoiceschanged' in synth) synth.onvoiceschanged = scegliVoce;

  /* --- schermo sempre acceso durante la lettura --- */
  function tieniAcceso() {
    if (!('wakeLock' in navigator) || lock) return;
    navigator.wakeLock.request('screen').then(function (l) {
      lock = l; l.addEventListener('release', function () { lock = null; });
    }).catch(function () {});
  }
  function lasciaSpegnere() { if (lock) { lock.release().catch(function () {}); lock = null; } }

  /* --- interfaccia --- */
  var opz = [0.75, 0.9, 1, 1.15, 1.3, 1.5, 1.75].map(function (v) {
    return '<option value="' + v + '">' + String(v).replace('.', ',') + '×</option>';
  }).join('');
  var box = document.createElement('div');
  box.className = 'ascolta';
  box.innerHTML =
    '<button type="button" class="ascolta-prev" aria-label="Paragrafo precedente" hidden>⏮</button>' +
    '<button type="button" class="ascolta-play">▶ Ascolta</button>' +
    '<button type="button" class="ascolta-next" aria-label="Paragrafo successivo" hidden>⏭</button>' +
    '<button type="button" class="ascolta-stop" aria-label="Ferma la lettura" hidden>■</button>' +
    '<select class="ascolta-vel" aria-label="Velocità di lettura">' + opz + '</select>' +
    '<span class="ascolta-pos"></span>';
  bar.appendChild(box);
  var q = function (s) { return box.querySelector(s); };
  var bPlay = q('.ascolta-play'), bStop = q('.ascolta-stop'), bPrev = q('.ascolta-prev'),
      bNext = q('.ascolta-next'), sVel = q('.ascolta-vel'), sPos = q('.ascolta-pos');

  vel = parseFloat(mem('diario-velocita')) || 1;
  sVel.value = String(vel);
  if (sVel.selectedIndex < 0) { vel = 1; sVel.value = '1'; }

  var salvato = parseInt(mem(CHIAVE), 10);
  if (salvato > 0 && salvato < blocks.length) idx = salvato;

  function evidenzia(i, scorri) {
    blocks.forEach(function (b) { b.el.classList.remove('in-lettura'); });
    if (blocks[i]) {
      blocks[i].el.classList.add('in-lettura');
      if (scorri) blocks[i].el.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  }

  function aggiorna() {
    var attivo = stato !== 'fermo';
    bPlay.textContent = stato === 'parla' ? '❚❚ Pausa' :
      (stato === 'pausa' || idx > 0 ? '▶ Riprendi' : '▶ Ascolta');
    bPlay.setAttribute('aria-label', bPlay.textContent);
    bStop.hidden = bPrev.hidden = bNext.hidden = !attivo;
    sPos.textContent = (attivo || idx > 0) ? (idx + 1) + ' / ' + blocks.length : '';
  }

  function leggi(i) {
    if (i < 0) i = 0;
    if (i >= blocks.length) { fine(); return; }
    idx = i; mem(CHIAVE, String(i));
    evidenzia(i, true); aggiorna();
    var mio = ++giro;
    var u = new SpeechSynthesisUtterance(blocks[i].testo);
    u.lang = 'it-IT'; if (voce) u.voice = voce;
    u.rate = vel;
    u.onend = function () { if (mio === giro && stato === 'parla') leggi(i + 1); };
    u.onerror = function (e) {
      if (mio === giro && stato === 'parla' && e.error !== 'interrupted' && e.error !== 'canceled') leggi(i + 1);
    };
    synth.speak(u);
  }

  function vaiA(i) { giro++; synth.cancel(); stato = 'parla'; tieniAcceso(); leggi(i); }

  function ferma() {
    giro++; synth.cancel(); stato = 'fermo';
    evidenzia(-1); lasciaSpegnere(); aggiorna();
  }
  function fine() { idx = 0; mem(CHIAVE, '0'); ferma(); }

  bPlay.addEventListener('click', function () {
    if (stato === 'parla') { stato = 'pausa'; giro++; synth.cancel(); lasciaSpegnere(); aggiorna(); }
    else vaiA(idx);
  });
  bStop.addEventListener('click', fine);
  bPrev.addEventListener('click', function () { vaiA(idx - 1); });
  bNext.addEventListener('click', function () { vaiA(idx + 1); });
  sVel.addEventListener('change', function () {
    vel = parseFloat(sVel.value) || 1;
    mem('diario-velocita', String(vel));
    if (stato === 'parla') vaiA(idx);
  });

  /* doppio tocco su un paragrafo: la lettura parte da lì */
  article.addEventListener('dblclick', function (e) {
    for (var i = 0; i < blocks.length; i++) {
      if (blocks[i].el.contains(e.target)) { vaiA(i); return; }
    }
  });

  /* tornando sulla pagina: riprende il blocco schermo e, se la voce si era fermata, la lettura */
  document.addEventListener('visibilitychange', function () {
    if (document.visibilityState === 'visible' && stato === 'parla') {
      tieniAcceso();
      if (!synth.speaking) vaiA(idx);
    }
  });

  window.addEventListener('pagehide', function () { synth.cancel(); });
  aggiorna();
})();
