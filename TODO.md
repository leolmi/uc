# TODO

## Ideazione e primo approccio

- [x] `uc-new` parte dall'idea: testo o percorso dei materiali, copiati in `draft/`.
- [ ] Mockup generato dal programma UC, da confrontare con i materiali di `draft/`.
- [ ] Flusso del primo utente (hello world): installazione → `uc-new` → `uc-realize` →
      modifica con `uc-evolve` → secondo profilo. Esempio in `examples/hello/`.
- [ ] Convenzioni obbligatorie: `uc-new` propone valori predefiniti da accettare in blocco.
- [ ] Profili pronti per iniziare (es. "personale, locale"), senza scriverli con l'utente.
- [ ] `uc-realize` senza layout: dirlo all'utente invece di chiederlo.

## Lacune del linguaggio (emerse da `examples/hello/`)

- [ ] Azione senza `Effetto:` (calcola e restituisce): è valida? Oppure un Procedimento
      eseguibile da un attore?
- [ ] Testo con segnaposto in `Restituisce:` (`il testo "Ciao, {Nome}!"`): oggi i segnaposto
      sono definiti solo nei Messaggi (§7.4).
- [ ] Negli esempi, `Allora: restituisce "…"` per verificare il risultato di un'azione.
- [ ] Schermata che mostra ciò che un'azione ha restituito (oggi testo libero).
- [ ] Ingresso testo vuoto: ingresso mancante (§6.1) o precondizione? Chiarire.

## Strumenti

- [x] Nomi diversi con la stessa chiave (Saluta/Saluto) unificati in silenzio: ora ERR18.
