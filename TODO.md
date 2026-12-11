# TODO

## Ideazione e primo approccio

- [x] `uc-new` parte dall'idea: testo o percorso dei materiali, copiati in `draft/`.
- [ ] Mockup generato dal programma UC, da confrontare con i materiali di `draft/`.
- [ ] Flusso del primo utente (hello world): installazione → `uc-new` → `uc-realize` →
      modifica con `uc-evolve` → secondo profilo. Esempio in `examples/hello/`.
      Provati `uc-realize` (release `examples/hello-local/`) e `uc-evolve` (0.1 → 0.2, su una
      copia). Restano: installazione, `uc-new` da zero, secondo profilo. Inciampi sotto.
- [x] Convenzioni obbligatorie: `uc-new` propone valori predefiniti da accettare in blocco.
- [x] Profili pronti per iniziare (`skills/uc-realize/profiles/`: personale locale, piccolo gruppo).
- [x] `uc-realize` senza layout: dirlo all'utente invece di chiederlo.

## Inciampi del flusso (prova su `examples/hello/`)

- [ ] `Programma: Saluti 0.1` nel profilo va aggiornato a ogni versione, e la differenza lo
      segnala come cambiato. Il profilo dovrebbe citare il programma senza versione?
- [ ] "Saluti" (programma, modulo) e "Saluta" (azione) hanno la stessa chiave per il plurale
      `a>i`: l'indice li fonde, e la differenza mette fra i "da rivedere" il profilo e il
      programma. Nessun ERR18 perché `a>i` li considera singolare e plurale.
- [ ] Il profilo pronto `small-team` chiede un accesso per persona; hello ha fuori perimetro
      "riconoscere chi usa il programma". Il secondo profilo di hello va scelto o scritto apposta.
- [ ] Il messaggio dell'ingresso (`, altrimenti "…"`) vale anche per il valore non valido: in
      hello un Nome di 51 caratteri dà "Scrivi il tuo nome.". Corretto ma strano da leggere.
- [ ] Spazi intorno al Nome nel saluto: il programma non lo dice (L-01 della release).
- [x] File con BOM (PowerShell, editor Windows) non riconosciuti: ora si leggono con `utf-8-sig`.

## Lacune del linguaggio (emerse da `examples/hello/`)

- [x] Azione senza `Effetto:`: valida se ha `Restituisce:` (ERR19).
- [x] Segnaposto `{…}` in ogni testo mostrato o restituito, controllati (ERR10).
- [x] Negli esempi `Allora: restituisce …` (ERR19 se l'azione non restituisce).
- [x] `Mostra: il risultato di <Azione>` (WRN11 se la schermata non la permette).
- [x] Testo vuoto = ingresso mancante; messaggio sull'ingresso (`, altrimenti "…"`), WRN10.

## Strumenti

- [x] Nomi diversi con la stessa chiave (Saluta/Saluto) unificati in silenzio: ora ERR18.
