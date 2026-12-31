// Solo la lingua. Il menu è HTML (popover) e funziona senza script: qui si ricorda la scelta e, alla prima visita
// della home, si apre la lingua del browser. Caricato in <head> senza defer: il cambio avviene prima di disegnare.
(function () {
  var root = document.documentElement, KEY = 'lang';
  function stored() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function store(lang) { try { localStorage.setItem(KEY, lang); } catch (e) { /* navigazione privata: nessun ricordo */ } }

  document.addEventListener('click', function (event) {
    var link = event.target.closest && event.target.closest('.lang-menu a');
    if (link) store(link.hreflang);
  });

  // data-langs c'è solo nelle pagine alla radice: le lingue che hanno una cartella propria.
  if (!root.dataset.langs) return;
  var others = root.dataset.langs.split(' ');
  // I vecchi link avevano la lingua nel frammento (support.html#it, privacy.html#de).
  var old = /^#(?:[a-z]+-)?([a-z]{2})$/.exec(location.hash);
  if (old && others.indexOf(old[1]) > -1) { location.replace(old[1] + '/' + root.dataset.page); return; }
  // Chi arriva da un'altra pagina del sito ha già la lingua che vuole.
  if (root.dataset.page !== 'index.html' || document.referrer.indexOf(location.origin + '/') === 0) return;
  var wanted = stored();
  if (!wanted) {
    var known = others.concat(root.lang);
    wanted = (navigator.languages || [navigator.language || '']).map(function (l) { return l.slice(0, 2).toLowerCase(); })
      .filter(function (l) { return known.indexOf(l) > -1; })[0] || 'en';
  }
  if (others.indexOf(wanted) > -1) location.replace(wanted + '/index.html' + location.search + location.hash);
})();
