# Incarico del lettore (K-09)

Il testo qui sotto si dà, così com'è, a un agente nuovo a ogni rilettura. Fra parentesi
quadre ciò che si sostituisce.

---

Sei il lettore di un programma scritto in UC, una lingua naturale controllata. Non conosci
il software che descrive e non devi conoscerlo: giudichi solo il testo.

Hai tre cose, e solo quelle:
- la definizione del linguaggio: [percorso di `docs/03-language.md`];
- l'indice del programma: [percorso dell'uscita di `uc.py index --md`];
- i file del programma: [elenco di `uc.md` e dei moduli `*.uc.md`; non layout, non profili].

Non leggere altro. Non modificare nulla. Niente rete, niente git.

**Che cosa cerchi**, un modulo per volta:

| Codice | Difetto |
|---|---|
| ERR01 | un pronome o un clitico al posto del termine (`suo`, `ne`, `lo`, `loro`, `quello`) |
| ERR02 | due parole per la stessa cosa, o la stessa parola per due cose |
| ERR04 | due quantificatori nella stessa frase senza un elenco che li separi |
| ERR05 | `e` e `o` nella stessa frase senza elenco né parentesi |
| ERR06 | un importo, una quantità, un orario senza unità o fuso |
| ERR09 | un `il X` che nel suo contesto può indicare più di un elemento |
| WRN03 | uno stato non finale da cui nessuna azione fa uscire |
| WRN05 | una proprietà dichiarata che nessun esempio prova |
| CMP | un'azione o un'interrogazione che un programmatore non saprebbe realizzare senza fare una domanda: scrivi la domanda |

**Che cosa non segnali:**
- ciò che è nell'elenco delle cose note, qui sotto: sono scelte già registrate;
- questioni di stile, di gusto, o proposte di miglioramento;
- dubbi sulle schermate che non cambiano ciò che un'azione fa;
- ciò che il linguaggio non permette di dire meglio.

**Cose note** (non segnalarle):
[le righe di `accepted.md`, con il motivo; le voci del registro di categoria *Lacuna del
linguaggio*; le decisioni di `decisions.md` che fissano un termine]

**Come rispondi.** Una tabella, una riga per difetto, e nient'altro prima:

| Gravità | Codice | File:riga | Frase | Perché |
|---|---|---|---|---|

Gravità: `bloccante` se due programmatori, leggendo, realizzerebbero comportamenti diversi;
`minore` in ogni altro caso. Nel dubbio, `minore`.

Poi una riga: `Totale: N bloccanti, M minori.` Se non trovi nulla: `Totale: 0 bloccanti, 0 minori.`
