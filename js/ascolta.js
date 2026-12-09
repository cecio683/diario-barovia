/* Ascolta la puntata: lettura ad alta voce con la sintesi vocale del browser */
(function () {
  var synth = window.speechSynthesis;
  var article = document.querySelector('article.chapter');
  var bar = document.querySelector('.topbar');
  if (!synth || !article || !bar) return;

  var blocks = [], idx = 0, stato = 'fermo', voce = null, giro = 0;

  function raccogli() {
    blocks = [];
    article.querySelectorAll('h3, h4, p, li, blockquote').forEach(function (el) {
      if (el.closest('figure') || el.closest('dialog')) return;
      if (el.tagName === 'P' && el.closest('blockquote, li')) return;
      var c = el.cloneNode(true);
      c.querySelectorAll('button, .sigillo, small').forEach(function (b) { b.remove(); });
      var t = c.textContent.replace(/\s+/g, ' ').trim();
      if (t) blocks.push({ el: el, testo: t });
    });
  }

  function scegliVoce() {
    var v = synth.getVoices().filter(function (x) { return /^it/i.test(x.lang); });
    var pref = v.filter(function (x) { return /google|natural|online|enhanced|premium|alice|luca|federica/i.test(x.name); });
    voce = pref[0] || v[0] || null;
  }
  scegliVoce();
  if ('onvoiceschanged' in synth) synth.onvoiceschanged = scegliVoce;

  var box = document.createElement('div');
  box.className = 'ascolta';
  box.innerHTML =
    '<button type="button" class="ascolta-play" aria-label="Ascolta la puntata">▶ Ascolta</button>' +
    '<button type="button" class="ascolta-stop" aria-label="Ferma la lettura" hidden>■</button>' +
    '<select class="ascolta-vel" aria-label="Velocità di lettura">' +
    [0.75, 0.9, 1, 1.15, 1.3, 1.5, 1.75].map(function (v) { return '<option value="' + v + '">' + String(v).replace('.', ',') + '×</option>'; }).join('') +
    '</select>';
  bar.appendChild(box);
  var bPlay = box.querySelector('.ascolta-play'), bStop = box.querySelector('.ascolta-stop');
  var sVel = box.querySelector('.ascolta-vel'), vel = 1;
  try { vel = parseFloat(localStorage.getItem('diario-velocita')) || 1; } catch (e) {}
  sVel.value = String(vel);
  if (sVel.selectedIndex < 0) { vel = 1; sVel.value = '1'; }
  sVel.addEventListener('change', function () {
    vel = parseFloat(sVel.value) || 1;
    try { localStorage.setItem('diario-velocita', String(vel)); } catch (e) {}
    if (stato === 'parla') { giro++; synth.cancel(); leggi(idx); }
  });

  function evidenzia(i) {
    blocks.forEach(function (b) { b.el.classList.remove('in-lettura'); });
    if (blocks[i]) {
      blocks[i].el.classList.add('in-lettura');
      blocks[i].el.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  }

  function aggiorna() {
    bPlay.textContent = stato === 'parla' ? '❚❚ Pausa' : (stato === 'pausa' ? '▶ Riprendi' : '▶ Ascolta');
    bPlay.setAttribute('aria-label', bPlay.textContent);
    bStop.hidden = stato === 'fermo';
  }

  function leggi(i) {
    if (i >= blocks.length) { ferma(); return; }
    idx = i; evidenzia(i);
    var mio = ++giro;
    var u = new SpeechSynthesisUtterance(blocks[i].testo);
    u.lang = 'it-IT'; if (voce) u.voice = voce;
    u.rate = vel;
    u.onend = function () { if (mio === giro && stato === 'parla') leggi(i + 1); };
    u.onerror = function (e) { if (mio === giro && stato === 'parla' && e.error !== 'interrupted' && e.error !== 'canceled') leggi(i + 1); };
    synth.speak(u);
  }

  function ferma() {
    giro++; synth.cancel(); stato = 'fermo'; idx = 0;
    evidenzia(-1); aggiorna();
  }

  bPlay.addEventListener('click', function () {
    if (stato === 'parla') { stato = 'pausa'; giro++; synth.cancel(); }
    else if (stato === 'pausa') { stato = 'parla'; leggi(idx); }
    else { raccogli(); synth.cancel(); stato = 'parla'; leggi(0); }
    aggiorna();
  });
  bStop.addEventListener('click', ferma);

  /* doppio clic su un paragrafo: la lettura parte da lì */
  article.addEventListener('dblclick', function (e) {
    if (!blocks.length) raccogli();
    for (var i = 0; i < blocks.length; i++) {
      if (blocks[i].el.contains(e.target)) {
        giro++; synth.cancel(); stato = 'parla'; aggiorna(); leggi(i); return;
      }
    }
  });

  window.addEventListener('pagehide', function () { synth.cancel(); });
})();
