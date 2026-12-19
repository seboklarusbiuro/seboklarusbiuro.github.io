// Seboklarus 2.0 – mały skrypt. Strona działa bez niego; tu są tylko udogodnienia.
(function () {
  var pl = document.documentElement.lang === 'pl';

  // stare adresy /?lang=en i /#en – tylko jawny wybór, bez zgadywania po języku przeglądarki
  if (document.body.dataset.strona === 'glowna-pl' && (location.hash === '#en' || /[?&]lang=en\b/.test(location.search))) {
    var q = location.search.replace(/([?&])lang=en(&|$)/, '$1').replace(/[?&]$/, '');
    location.replace('/en/' + q);
    return;
  }

  // wejście z reklamy (?utm_campaign=…) – przyciski Google Play niosą tę kampanię dalej, też na kolejnych podstronach
  try {
    var p = new URLSearchParams(location.search), kamp = p.get('utm_campaign');
    if (kamp) sessionStorage.setItem('utm', 'utm_source=' + (p.get('utm_source') || 'facebook') + '&utm_campaign=' + kamp);
    var utm = sessionStorage.getItem('utm');
    if (utm) document.querySelectorAll('a[data-play]').forEach(function (a) {
      a.href = a.href.replace(/&referrer=.*$/, '') + '&referrer=' + encodeURIComponent(utm);
    });
  } catch (e) {}

  // przełącznik języka zachowuje ?ref=… (źródło wejścia dla GoatCounter)
  if (location.search) document.querySelectorAll('a[hreflang]').forEach(function (a) { a.href = a.getAttribute('href') + location.search; });

  // zwiastun: iframe dopiero po kliknięciu, bez JS zwykły link do YouTube
  var film = document.querySelector('.film[data-yt]');
  if (film) film.addEventListener('click', function (e) {
    e.preventDefault();
    var f = document.createElement('iframe');
    f.src = 'https://www.youtube-nocookie.com/embed/' + film.dataset.yt + '?autoplay=1';
    f.title = film.dataset.tytul; f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; f.allowFullscreen = true;
    var div = document.createElement('div'); div.className = 'film'; div.appendChild(f);
    film.replaceWith(div); f.focus();
  });

  // galeria: powiększenie w oknie, Escape zamyka, focus wraca na miniaturę
  var dlg = document.getElementById('powiekszenie');
  if (dlg && dlg.showModal) {
    var duzy = dlg.querySelector('img'), skad = null;
    document.querySelectorAll('.galeria a').forEach(function (a) {
      a.addEventListener('click', function (e) {
        e.preventDefault(); skad = a;
        duzy.src = a.href; duzy.alt = a.querySelector('img').alt; dlg.showModal();
      });
    });
    dlg.querySelector('button').addEventListener('click', function () { dlg.close(); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener('close', function () { if (skad) skad.focus(); });
  }

  // formularz kontaktowy (Web3Forms)
  var form = document.getElementById('formularz');
  if (form) {
    var wynik = document.getElementById('wynik'), b = form.querySelector('button');
    var bezKlucza = /^(KLUCZ|UKRYTY)/.test(form.access_key.value);
    if (bezKlucza) { b.disabled = true; wynik.textContent = pl ? 'Formularz jest chwilowo wyłączony.' : 'The form is temporarily disabled.'; }
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (bezKlucza || b.disabled) return;
      if (!form.message.value.trim()) { wynik.textContent = pl ? 'Wpisz wiadomość.' : 'Please write a message.'; form.message.focus(); return; }
      b.disabled = true; wynik.textContent = pl ? 'Wysyłam…' : 'Sending…';
      fetch('https://api.web3forms.com/submit', {
        method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        body: JSON.stringify(Object.fromEntries(new FormData(form)))
      }).then(function (r) { return r.json(); }).then(function (d) {
        if (!d.success) throw new Error(d.message);
        form.reset(); wynik.textContent = pl ? 'Dzięki! Wiadomość wysłana.' : 'Thanks! Message sent.';
      }).catch(function () {
        wynik.textContent = pl ? 'Nie udało się wysłać. Spróbuj za chwilę.' : 'Could not send. Please try again later.';
      }).finally(function () { b.disabled = false; });
    });
  }
})();

// muzyka: tylko odsłuch – bez menu „Zapisz dźwięk jako…” pod prawym przyciskiem
document.querySelectorAll('audio').forEach(function (a) { a.addEventListener('contextmenu', function (e) { e.preventDefault(); }); });
