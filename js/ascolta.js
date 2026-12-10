/* Ascolta la puntata.
   Se esiste audio/puntata-NN.mp3 (generato dalla GitHub Action) usa quello: funziona anche a schermo spento
   e si controlla dalla schermata di blocco. Altrimenti legge con la sintesi vocale del browser. */
(function () {
  var article = document.querySelector('article.chapter');
  var bar = document.querySelector('.topbar');
  if (!article || !bar) return;

  var synth = window.speechSynthesis || null;
  var NOME = (location.pathname.split('/').pop() || '').replace(/\.html$/, '');
  var CHIAVE = 'diario-pos-' + NOME + '.html';
  var PRONUNCIA = [[/\bStrahd\b/g, 'Strad'], [/\bIreena\b/g, 'Irina']];
  var blocks = [], idx = 0, stato = 'fermo', voce = null, giro = 0, vel = 1, lock = null;
  var modo = synth ? 'voce' : null, audio = null, inizi = null;

  function mem(k, v) {
    try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; }
  }

  /* blocchi da leggere: stessa logica di scripts/genera_audio.py */
  article.querySelectorAll('h3, h4, p, li, blockquote').forEach(function (el) {
    if (el.closest('figure') || el.closest('dialog')) return;
    if (el.tagName === 'P' && el.closest('blockquote, li')) return;
    var c = el.cloneNode(true);
    c.querySelectorAll('button, .sigillo, small').forEach(function (b) { b.remove(); });
    var t = c.textContent.replace(/\s+/g, ' ').trim();
    PRONUNCIA.forEach(function (p) { t = t.replace(p[0], p[1]); });
    if (t) blocks.push({ el: el, testo: t });
  });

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
  if (!modo) box.hidden = true;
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
      if (scorri && document.visibilityState === 'visible') blocks[i].el.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  }

  function aggiorna() {
    var attivo = stato !== 'fermo';
    bPlay.textContent = stato === 'parla' ? '❚❚ Pausa' :
      (stato === 'pausa' || idx > 0 ? '▶ Riprendi' : '▶ Ascolta');
    bPlay.setAttribute('aria-label', bPlay.textContent);
    bStop.hidden = !attivo;
    bPrev.hidden = bNext.hidden = !attivo || (modo === 'audio' && !inizi);
    sPos.textContent = (attivo || idx > 0) && (modo !== 'audio' || inizi) ? (idx + 1) + ' / ' + blocks.length : '';
  }

  function segna(i) {
    if (i === idx && blocks[i] && blocks[i].el.classList.contains('in-lettura')) return;
    idx = i; mem(CHIAVE, String(i)); evidenzia(i, true); aggiorna();
  }

  /* ===================== modalità audio (MP3) ===================== */
  function avviaAudio(meta) {
    modo = 'audio';
    if (synth) { giro++; synth.cancel(); }
    box.hidden = false;
    audio = new Audio('audio/' + NOME + '.mp3?v=' + encodeURIComponent(meta.impronta || ''));
    audio.preload = 'metadata';
    audio.playbackRate = vel;
    if (meta.blocchi === blocks.length && meta.inizi && meta.inizi.length === blocks.length) inizi = meta.inizi;

    var tSalvato = parseFloat(mem(CHIAVE + '-t'));
    var primoPlay = true;

    function indiceDa(t) {
      if (!inizi) return -1;
      var i = 0;
      while (i + 1 < inizi.length && inizi[i + 1] <= t + 0.05) i++;
      return i;
    }
    function vaiA(i) {
      if (!inizi) return;
      i = Math.max(0, Math.min(inizi.length - 1, i));
      audio.currentTime = inizi[i]; segna(i);
      if (audio.paused) audio.play();
    }
    vaiAAudio = vaiA;

    audio.addEventListener('play', function () {
      if (primoPlay) {
        primoPlay = false;
        if (tSalvato > 0 && tSalvato < (meta.durata || 1e9) - 2 && audio.currentTime < 1) audio.currentTime = tSalvato;
        else if (inizi && idx > 0 && audio.currentTime < 1) audio.currentTime = inizi[idx];
      }
      audio.playbackRate = vel;
      stato = 'parla'; aggiorna();
    });
    audio.addEventListener('pause', function () { if (stato !== 'fermo') { stato = 'pausa'; aggiorna(); } });
    audio.addEventListener('timeupdate', function () {
      mem(CHIAVE + '-t', String(audio.currentTime));
      var i = indiceDa(audio.currentTime);
      if (i >= 0) segna(i);
    });
    audio.addEventListener('ended', function () {
      stato = 'fermo'; idx = 0; mem(CHIAVE, '0'); mem(CHIAVE + '-t', '0');
      evidenzia(-1); aggiorna();
    });

    if ('mediaSession' in navigator) {
      try {
        navigator.mediaSession.metadata = new MediaMetadata({
          title: document.title, artist: 'Diario di Barovia', album: 'Curse of Strahd'
        });
        var ms = navigator.mediaSession;
        ms.setActionHandler('play', function () { audio.play(); });
        ms.setActionHandler('pause', function () { audio.pause(); });
        ms.setActionHandler('previoustrack', function () { inizi ? vaiA(idx - 1) : (audio.currentTime -= 15); });
        ms.setActionHandler('nexttrack', function () { inizi ? vaiA(idx + 1) : (audio.currentTime += 15); });
        ms.setActionHandler('seekbackward', function () { audio.currentTime = Math.max(0, audio.currentTime - 15); });
        ms.setActionHandler('seekforward', function () { audio.currentTime += 15; });
      } catch (e) {}
    }
    aggiorna();
  }
  var vaiAAudio = function () {};

  /* ===================== modalità voce del browser ===================== */
  function scegliVoce() {
    var v = synth.getVoices().filter(function (x) { return /^it/i.test(x.lang); });
    var pref = v.filter(function (x) { return /google|natural|online|enhanced|premium|alice|luca|federica/i.test(x.name); });
    voce = pref[0] || v[0] || null;
  }
  if (synth) {
    scegliVoce();
    if ('onvoiceschanged' in synth) synth.onvoiceschanged = scegliVoce;
  }

  function tieniAcceso() {
    if (!('wakeLock' in navigator) || lock) return;
    navigator.wakeLock.request('screen').then(function (l) {
      lock = l; l.addEventListener('release', function () { lock = null; });
    }).catch(function () {});
  }
  function lasciaSpegnere() { if (lock) { lock.release().catch(function () {}); lock = null; } }

  function leggi(i) {
    if (i < 0) i = 0;
    if (i >= blocks.length) { idx = 0; mem(CHIAVE, '0'); fermaVoce(); return; }
    segna(i);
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
  function vaiAVoce(i) { giro++; synth.cancel(); stato = 'parla'; tieniAcceso(); aggiorna(); leggi(i); }
  function fermaVoce() { giro++; synth.cancel(); stato = 'fermo'; evidenzia(-1); lasciaSpegnere(); aggiorna(); }

  /* ===================== comandi comuni ===================== */
  bPlay.addEventListener('click', function () {
    if (modo === 'audio') { audio.paused ? audio.play() : audio.pause(); return; }
    if (stato === 'parla') { stato = 'pausa'; giro++; synth.cancel(); lasciaSpegnere(); aggiorna(); }
    else vaiAVoce(idx);
  });
  bStop.addEventListener('click', function () {
    idx = 0; mem(CHIAVE, '0'); mem(CHIAVE + '-t', '0');
    if (modo === 'audio') { stato = 'fermo'; audio.pause(); audio.currentTime = 0; evidenzia(-1); aggiorna(); }
    else fermaVoce();
  });
  bPrev.addEventListener('click', function () { modo === 'audio' ? vaiAAudio(idx - 1) : vaiAVoce(idx - 1); });
  bNext.addEventListener('click', function () { modo === 'audio' ? vaiAAudio(idx + 1) : vaiAVoce(idx + 1); });
  sVel.addEventListener('change', function () {
    vel = parseFloat(sVel.value) || 1;
    mem('diario-velocita', String(vel));
    if (modo === 'audio') audio.playbackRate = vel;
    else if (stato === 'parla') vaiAVoce(idx);
  });

  /* doppio tocco su un paragrafo: la lettura parte da lì */
  article.addEventListener('dblclick', function (e) {
    for (var i = 0; i < blocks.length; i++) {
      if (blocks[i].el.contains(e.target)) {
        if (modo === 'audio') { if (inizi) vaiAAudio(i); } else if (modo) vaiAVoce(i);
        return;
      }
    }
  });

  document.addEventListener('visibilitychange', function () {
    if (modo !== 'voce' || document.visibilityState !== 'visible' || stato !== 'parla') return;
    tieniAcceso();
    if (!synth.speaking) vaiAVoce(idx);
  });
  window.addEventListener('pagehide', function () { if (synth) synth.cancel(); });

  aggiorna();

  /* c'è l'MP3 di questa puntata? */
  if (window.fetch && NOME) {
    fetch('audio/' + NOME + '.json', { cache: 'no-cache' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (meta) { if (meta && stato === 'fermo') avviaAudio(meta); })
      .catch(function () {});
  }
})();
