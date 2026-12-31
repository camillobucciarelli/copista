# Sito di Copista

Sorgente di https://copista.camillobucciarelli.dev. Pagine statiche, nessuna dipendenza: `build.py` (Python 3, solo libreria standard) mette i
frammenti di `content/<lingua>/` nella cornice comune `layout.html`.

```bash
tool/ci/site.sh                            # -> build/site
python3 tool/ci/site_check.py build/site   # link, lingue, risorse esterne
python3 -m http.server 4173 --directory build/site
```

I siti di Postino, Custode e Copista hanno la stessa struttura: testata (Funzioni, Guide, Privacy, Supporto, lingua,
Scarica), piè di pagina, `guides/`, `support.html`, `privacy.html`, `download.html`. `build.py` è identico in Postino e
Copista: una modifica va fatta in tutti e due.

## Regole

- **Ogni link interno nomina un file `.html`**: R2 non serve l'indice di una cartella. Nei frammenti si scrive
  `"@/download.html"` (dalla radice della lingua), `"~/img/x.png"` (dalla radice del sito) e `"@guide:<slug>"`.
- **Il download non passa mai da GitHub**: i pulsanti portano a `download.html`, che nomina i file sul nostro dominio. Su
  GitHub si va solo per il codice sorgente, la licenza e le segnalazioni.
- **Nessuna richiesta a terzi e nessuno stile nel testo HTML.** L'unico script è `site.js`: ricorda la lingua scelta (nel
  browser) e alla prima visita della home apre quella del browser. Il menu della lingua funziona anche senza.
- **Stesso percorso in ogni lingua**: inglese alla radice, le altre in `it/`, `es/`, `fr/`, `de/`, `pt/`. Il menu porta alla stessa pagina.
- **Le etichette dell'app si prendono dall'app**: `@ui:<chiave>` diventa il testo tradotto dell'interfaccia. Una chiave che
  non esiste ferma la compilazione.
- **Una pagina `beta/` si collega solo dopo la prima beta**: prima risponde 404.

## Aggiungere una guida

1. In `site.json`, nell'elenco `guides`, aggiungi lo slug (inglese, uguale in ogni lingua) con titolo, riassunto e, se il
   titolo è lungo, un titolo breve per l'indice.
2. Scrivi `content/<lingua>/guides/<slug>.html` per ogni lingua. Classi disponibili, uguali nei tre siti: `lead`,
   `pills` e `pill`, `steps` (ogni `<li>`: un `<p>` con il titolo e un `<p>` con il testo), `callout`, `callout callout-warn`,
   `chip`, `facts`, `keys`, `link-list`.
3. Compila e controlla.
