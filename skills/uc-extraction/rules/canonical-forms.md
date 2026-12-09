# Forme canoniche di frase

> Stato: provvisorie (0.1). Ogni frase normativa prodotta dall'estrazione usa **una** di
> queste forme; se nessuna va bene, si aggiunge una forma qui prima di usarla.
> `X`, `Y` sono termini; `v` un valore; `"…"` un messaggio.

## Attributi (`Ha:`)

| Codice | Forma |
|---|---|
| F-01 | `- un X (tipo)` |
| F-02 | `- un X (tipo), facoltativo` |
| F-03 | `- un X (tipo), unico` / `, unico per Y` |
| F-04 | `- un X (tipo), assegnato dal sistema` |
| F-05 | `- uno o più X (tipo)` / `- zero o più X` |
| F-06 | `- un X (uno tra: a, b, c)` |
| F-07 | `- un X (testo di al più N caratteri)` |

Ordine dei qualificatori dopo la parentesi: `facoltativo`, `unico`, `assegnato dal sistema`.
L'articolo concorda con il termine (`un`, `una`, `uno`).

## Regole

| Codice | Forma |
|---|---|
| F-20 | Derivazione: `Il X di un Y è <espressione>.` |
| F-21 | Condizione nominata: `Un Y è <aggettivo> quando <condizione>.` |
| F-22 | Vincolo negativo: `Un Y non può <predicato>, altrimenti "…".` |
| F-23 | Vincolo positivo: `Un Y deve <predicato>, altrimenti "…".` |
| F-24 | Valore iniziale: `Il X di un nuovo Y è v.` |
| F-25 | Assegnazione progressiva: `Il X di un nuovo Y è il successivo al più alto già assegnato; il primo è "…".` |
| F-26 | Valore fissato alla creazione: `Il X di un Y non può cambiare dopo la creazione.` |
| F-27 | Valore fissato una volta dato: `Il X di un Y, una volta dato, non può cambiare.` / `…, una volta che il Y è s, non può cambiare.` |
| F-28 | Attesa su un concetto custodito da un sistema esterno (B18): `Si attende che <affermazione>.` |
| F-29 | Vincolo condizionato: `Se un Y è <aggettivo>, <vincolo F-22 o F-23 senza il soggetto ripetuto>.` |
| F-30 | Confronto tra momenti: `La X di un Y, se data, deve essere dopo la Z, altrimenti "…".` (stretto) / `… non può essere prima della Z …` (largo) |

| F-31 | Periodo di un concetto: `Il Periodo di un Y è il periodo dalla X alla Z.` (fine esclusa) |
| F-32 | Niente sovrapposizioni: `Due Y <aggettivo> della stessa W non possono avere Periodi che si sovrappongono, altrimenti "…".` |

## Azioni

| Codice | Forma |
|---|---|
| F-40 | Precondizione: `- <condizione>, altrimenti "…"` |
| F-41 | Creazione: `- si crea un Y con A il/la …, B …` |
| F-42 | Cambio di valore: `- il X del Y diventa v` |
| F-43 | Cambio di stato: `- lo Stato del Y diventa s` |
| F-44 | Eliminazione: `- si elimina il Y` |
| F-45 | Invio: `- si invia a <destinatario>, tramite <Sistema esterno>, il messaggio M` |
| F-46 | Permesso per funzione: `Chi: un Utente con la Funzione <funzione>.` |
| F-47 | Richiesta a un sistema esterno (concetto custodito): `- si chiede al <Sistema esterno> di <Capacità> con …` |
| F-48 | Ingresso "tutti i dati": `- i dati di un Y` = ogni attributo di Y non `assegnato dal sistema`, con la sua cardinalità; si elencano a parte solo le relazioni e gli ingressi in più |
| F-49 | Esito atteso di una richiesta: `- si attende che <affermazione>` (voce di `Effetto:`) |
| F-50 | Chi esegue: `il <Attore> che esegue` (`- si crea un Y con A il <Attore> che esegue`; `Chi: il <Attore> del Y.` per "solo chi l'ha fatto") |

## Condizioni

| Codice | Forma |
|---|---|
| F-60 | `il Y è s` (stato) / `il Y non è s` |
| F-61 | `il X del Y è v` / `è vuoto` / `non è vuoto` |
| F-62 | `il Y ha almeno un Z <qualità>` / `non ha Z <qualità>` |
| F-63 | `il X del Y è prima di / dopo <data>` |
| F-64 | `il Periodo del Y si sovrappone al periodo dal A al B` / `nessun Z <qualità> ha un Periodo che si sovrappone al periodo dal A al B` |

Le condizioni composte si scrivono come elenco, una condizione per voce (ERR05).
