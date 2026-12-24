# Copista

App per la barra dei menu di macOS. Tiene lo storico dei testi copiati.

[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/camillobucciarelli)

## Compilazione

```bash
./build.sh
open build/macos/Build/Products/Release-store/Copista.app
```

Requisito: Xcode Command Line Tools. `./build.sh` compila la variante `store` (macOS 11 o successivo); `./build.sh site` la variante del DMG, con gli aggiornamenti di [Sparkle](https://sparkle-project.org) (macOS 12 o successivo). Le due varianti sono in sandbox.

## Lingue

Italiano, inglese, spagnolo, francese, tedesco, portoghese (Brasile). L'app usa la lingua di macOS; se la lingua non è disponibile, usa l'inglese.
I testi sono in `Resources/<lingua>.lproj/`. Per una nuova lingua, copiare `en.lproj` e tradurre i valori.

Il sito (`site/`) ha le stesse lingue, una cartella per lingua (`it/`, `es/`…; l'inglese è alla radice). I vecchi link con la lingua nel frammento (`support.html#it`) funzionano ancora.
I testi della scheda del Mac App Store sono in `store/<locale>/` (sottotitolo, descrizione, parole chiave, testo promozionale, novità). Vanno copiati a mano in App Store Connect.

## Uso

| Azione | Risultato |
|---|---|
| `Cmd+V` | Incolla l'ultimo elemento (comportamento di sistema) |
| `Cmd+Shift+V` | Apre / chiude la lista |
| `↑` `↓` | Sceglie un elemento |
| `Invio` o clic | Copia l'elemento scelto negli appunti e chiude la lista; poi `Cmd+V` lo incolla nell'app di prima. Con l'opzione "Incolla automaticamente" del menu (spenta all'inizio, richiede un permesso) incolla da solo |
| `⌘`-clic, `⇧`-clic, `⇧`+`↑` `↓` | Seleziona più elementi |
| `Invio` con più elementi | Copia gli elementi come un solo testo, uno per riga, nell'ordine della lista. Il testo unito non entra nello storico |
| `⌫` | Elimina gli elementi selezionati |
| Icona cestino | Elimina l'elemento della riga |
| `Esc` | Chiude la lista |
| Icona nella barra | Pulizia dello storico, sospensione, uscita |

## Apertura al login

Impostazioni › Generali › "Apri al login". All'inizio è spenta. Richiede macOS 13 o successivo:
su macOS 11 e 12 la voce non compare.

Lo stato è quello di macOS: la stessa opzione è in Impostazioni di Sistema › Generali › Elementi login.
Se lì Copista è stato spento, solo l'utente può riaccenderlo da lì; Copista apre quel pannello.

## Ricezione da Android

Voce di menu "Ricevi testo da Android". All'inizio è spenta.

Quando invii un testo da Android al Mac, il testo arriva in Download come file `text-0.txt`
(oppure `text-0 2.txt`, `text-0 3.txt`… se il primo esiste già). Con la funzione attiva, Copista:

1. legge il file;
2. mette il testo negli appunti e in cima allo storico (`Cmd+V` lo incolla);
3. elimina il file in modo definitivo (non va nel Cestino).

| Caso | Risultato |
|---|---|
| File vuoto | Il file è eliminato, nessun elemento nuovo |
| File non UTF-8 o più grande di 1 MB | Il file resta, nessun elemento nuovo |
| "Sospendi registrazione" attivo | Il file resta; Copista lo legge alla ripresa |
| File già presente all'avvio | Copista lo legge |

Limite: il file non porta il segnale "riservato" dei password manager. Una password inviata
da Android entra nello storico in chiaro. Eliminare l'elemento a mano dalla lista.

## Permessi

- **Cartella Download**: necessario per "Ricevi testo da Android". macOS lo chiede alla prima attivazione.

## Dati

- Storico: `~/Library/Containers/dev.camillobucciarelli.copista/Data/Library/Application Support/Copista/history.json` (testo in chiaro, max 100 elementi).
- Lo zip fino alla 1.2.0 non era in sandbox: al primo avvio la variante `site` sposta storico e preferenze nel container (`container-migration.plist`), se il container non esiste già.
- Gli elementi marcati come riservati dai password manager non sono registrati.

## Release

Solo a mano: Actions › Release › Run workflow, con il canale `beta` o `release`. Il workflow chiama [`release.yml` di officina](https://github.com/camillobucciarelli/officina#release-releaseyml), con un file identico in tutte le app: controlla che ci sia tutto, crea il tag, pubblica il DMG notarizzato (R2 e GitHub Release), carica il pkg su App Store Connect e aggiorna le pagine download del sito. Segreti, environment `app-store` e ripresa di una release fallita sono descritti lì.

- Variabile del repository: `PLATFORMS` = `macos`.
- La versione è `CFBundleShortVersionString` in `Info.plist`: va alzata prima della prima beta di una nuova versione. `CFBundleVersion` è solo il minimo del contatore e non si tocca: il numero di build lo dà il tag.
- `SUPublicEDKey` in `Info.plist` deve corrispondere al segreto `SPARKLE_ED_PRIVATE_KEY`; se manca o è diversa, il job `site` fallisce prima di pubblicare, ma il tag c'è già. La coppia si crea una volta sola, dalla radice del repo, su un Mac (la chiave privata resta nel portachiavi: conservarne una copia, senza non si possono più aggiornare le app installate):

  ```bash
  ./build.sh site # scarica gli strumenti di Sparkle
  bin=build/macos/SourcePackages/artifacts/sparkle/Sparkle/bin
  "$bin/generate_keys" --account copista
  sed -i '' "s|<!-- SUPublicEDKey.*-->|<key>SUPublicEDKey</key><string>$("$bin/generate_keys" --account copista -p)</string>|" Info.plist
  "$bin/generate_keys" --account copista -x sparkle.key
  gh secret set SPARKLE_ED_PRIVATE_KEY < sparkle.key && rm sparkle.key
  ```
- Sparkle è fissato in `build.sh` (versione e sha256): dependabot non lo aggiorna.

Prova locale senza firma: `BUILD=1 tool/ci/release.sh macos site` (oppure `store`).

## Sito

Il sito (home, guide, download, supporto, privacy) è in `site/` e si compila con `tool/ci/site.sh`; regole e guide nuove in [site/README.md](site/README.md). Il workflow `Site`, [quello di officina](https://github.com/camillobucciarelli/officina#sito-siteyml), carica il risultato in un bucket Cloudflare R2 dietro un dominio personalizzato, a ogni push su `main` che cambia `site/` e a mano con `workflow_dispatch`.

- Le pagine `download.html` e `beta/download.html`, in ogni lingua, contengono segnaposto (`__VERSION__`): escono solo con una release del loro canale o con un avvio a mano di `Site`, non con un push. Tutto il sito porta a `download.html`: prima della prima versione stabile risponde 404. Nessuna pagina collega la beta.
- Secret del repository: `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_ACCOUNT_ID`, `R2_BUCKET`.
- R2 non serve l'indice di cartella: ogni link nomina il file (`index.html`, `support.html`, `privacy.html`). La radice `/` funziona solo con una Transform Rule di Cloudflare impostata a mano (Rewrite URL: path `/` → `/index.html`).

Prima configurazione (bucket, dominio, secret, primo upload): `tool/site_setup.sh`, una procedura guidata.

## Licenza

Copyright (C) 2026 Camillo Bucciarelli

Questo programma è software libero: puoi ridistribuirlo e/o modificarlo secondo i termini della GNU Affero General Public License pubblicata dalla Free Software Foundation, nella versione 3 della licenza oppure (a tua scelta) in una versione successiva (`AGPL-3.0-or-later`). Vedi [LICENSE](LICENSE).

I permessi aggiuntivi previsti dalla sezione 7 della licenza, per la distribuzione sugli store, sono in [LICENSE-EXCEPTIONS.txt](LICENSE-EXCEPTIONS.txt).
