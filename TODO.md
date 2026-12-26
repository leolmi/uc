# TODO

## Ideazione e primo approccio

- [x] `uc-new` parte dall'idea: testo o percorso dei materiali, copiati in `draft/`.
- [x] `uc-new` parte dai compiti (`draft/tasks.md`) e li ripercorre sul programma (B21).
- [ ] Provare il nuovo ordine di `uc-new` con un'intervista intera. Provato solo il passo 8, su
      `examples/carpool/`: sette voci in `draft/tasks.md`, tutte risolte nella 0.2.
- [x] Funzionalità e Compiti nel linguaggio (03 §11.4, B22 e B21) al posto di `draft/map.md`: strumenti,
      mappa (`uc map`), skill, `features.uc.md` in `examples/carpool/` e `examples/library/`.
- [x] Rigenerazione automatica della mappa: la fa l'hook, se `uc-map.html` esiste.
- [x] Lacune delle schermate di `examples/library/` trovate dai compiti (elenco in B22): Biblioteca 1.1.
- [ ] Resto di B21: `Dipendenze:` nel compito, `Compiti:` nel profilo, invecchiamento delle schermate.
- [ ] Mockup generato dal programma UC, da confrontare con i materiali di `draft/`.
- [ ] Flusso del primo utente (hello world): installazione → `uc-new` → `uc-realize` →
      modifica con `uc-evolve` → secondo profilo. Esempio in `examples/hello/`.
      Provati `uc-realize` (release `examples/hello-local/`) e `uc-evolve` (0.1 → 0.2, su una
      copia) e il secondo profilo (release `examples/hello-web/`, pagina statica, non
      pubblicata). Provati `uc-new` da zero (`examples/carpool/`) e la sua release
      (`examples/carpool-cloud/`). Provata l'installazione da zero da GitHub (2026-12-24).
      Inciampi sotto.
- [x] Convenzioni obbligatorie: `uc-new` propone valori predefiniti da accettare in blocco.
- [x] Profili pronti per iniziare (`skills/uc-realize/profiles/`: personale locale, piccolo gruppo).
- [x] `uc-realize` senza layout: dirlo all'utente invece di chiederlo.

## Inciampi del flusso (prova su `examples/hello/`)

- [x] Profili e layout citano il programma senza versione (`Programma: Saluti.`); la
      differenza non mette "da rivedere" chi usa il programma se cambiano solo `Versione:`,
      `Versione UC:`, `Layout noti:`, `Profili noti:`.
- [x] "Saluti" (programma, modulo) e "Saluta" (azione) fusi da `a>i`: i nomi propri (azioni,
      moduli, schermate…) si citano solo nella forma dichiarata (03 §2.1); il riferimento porta
      la forma scritta (`as`) e l'indice ne tiene conto.
- [x] Secondo profilo di hello scritto apposta: `profiles/public-web.profile.uc.md` (dal
      browser, senza accesso).
- [x] Il messaggio dell'ingresso vale per mancante e non valido: va scritto per entrambi
      (03 §6.1); hello ora dice "Scrivi il tuo nome, al più 50 caratteri.".
- [x] Spazi intorno al Nome (L-01): un testo inserito vale senza spazi iniziali e finali
      (03 §6.1); esempio "Spazi intorno al nome" in hello.
- [x] hello è ora 0.2: `examples/hello-local/` portata con `uc-evolve` (L-01 chiusa).
- [x] File con BOM (PowerShell, editor Windows) non riconosciuti: ora si leggono con `utf-8-sig`.

## Inciampi di `uc-new` (prova su `examples/carpool/`)

- [x] Plugin installato rimasto indietro con la stessa versione 0.1.0: `plugin.json` non ha più
      `version`, così ogni commit è una versione nuova (README, "Per aggiornarlo"). Provato
      l'aggiornamento da 0.1.0.
- [x] `Regole:` (con `## Esempi`) in un modulo: ora in 07 e negli strumenti, per le regole su
      più concetti o su un Valore.
- [x] Schermata con il nome al plurale di un concetto (Schermata Allenamenti, Concetto
      Allenamento): raggiungibile (WRN08), e `andare alla Schermata Allenamenti` è riconosciuto.
- [x] Aggiramenti tolti da `examples/carpool/`: regole sulla Corsa nel modulo Viaggi, Schermata
      Allenamenti.
- [ ] **Da completare, sospesa il 2026-12-24:** `examples/carpool-cloud/` (realizza la 0.1; il programma è alla 0.2, da portare con `uc-evolve`; profilo
      `small-team`). Codice e prove fatti (81 su 81), non pubblicata. Restano: approvazione
      dell'aspetto; L-01 (Modifica allenamento che cambia il Giorno); prova su Cloudflare.

## Lacune del linguaggio (emerse da `examples/hello/`)

- [x] Azione senza `Effetto:`: valida se ha `Restituisce:` (ERR19).
- [x] Segnaposto `{…}` in ogni testo mostrato o restituito, controllati (ERR10).
- [x] Negli esempi `Allora: restituisce …` (ERR19 se l'azione non restituisce).
- [x] `Mostra: il risultato di <Azione>` (WRN11 se la schermata non la permette).
- [x] Testo vuoto = ingresso mancante; messaggio sull'ingresso (`, altrimenti "…"`), WRN10.

## Strumenti

- [x] Nomi diversi con la stessa chiave (Saluta/Saluto) unificati in silenzio: ora ERR18.
