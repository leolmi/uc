# Regole di consolidamento

Come si corregge ogni difetto che il controllo o la rilettura trovano in un programma
estratto, **senza chiedere all'utente**. In un'estrazione la risposta a ogni domanda è
nell'originale: si torna lì, non si inventa e non si chiede.

## K-01 — La correzione viene dalla fonte

Ogni correzione cita il punto dell'originale che la giustifica (in `traceability.md`), con la
provenienza. L'ordine delle fonti è quello di `rules/naming.md` per i termini e di
`rules/mappings.md` per il comportamento; fra strati in disaccordo vale la riconciliazione
(passo 7 della skill).

## K-02 — Mai togliere per far tacere

Un difetto non si risolve cancellando la frase, la clausola o l'elemento che lo causa, né
spostando una regola nella descrizione (dove non è normativa). `consolidate.py` conta gli
elementi: se uno sparisce l'esito è `regressed`. Un elemento si toglie solo se la fonte dice
che non esiste (doppione, codice morto: `rules/accidental.md`), e lo si scrive in
`coverage.md`.

Una frase che il linguaggio non sa esprimere (K-07) **resta nella clausola in cui è**: non si
sposta nella descrizione per far tacere l'avviso; l'avviso si motiva.

**Rinomine.** Un elemento si rinomina quando il suo nome è la causa del difetto (lo stesso
nome per un concetto, una schermata e un modulo: ERR02). Il nome nuovo si sceglie con
`rules/naming.md`; la rinomina si dichiara in `extraction/consolidation/renames.md`, una riga
`| Classe:Nome vecchio | Classe:Nome nuovo | motivo |`, così lo strumento non la conta come
elemento sparito, e si porta in glossario, tracciabilità e copertura.

## K-03 — Quando la fonte non risponde

Si sceglie la formulazione **più prudente** fra quelle che il linguaggio ammette (colonna
"Se la fonte non risponde" qui sotto), la si segna *dedotta*, si apre una voce nel registro
(`register.md`) e una decisione in `decisions.md` con autore `skill`. Non ci si ferma.

## K-04 — Avvisi motivati

Un **avviso** che descrive fedelmente l'originale non è un difetto: si motiva in
`extraction/consolidation/accepted.md`, una riga per avviso:

```
| Codice | File | Elemento | Messaggio | Motivo | Fonte |
```

Codice, file, elemento e messaggio come li stampa il controllo (`--json`); il motivo è uno di
quelli ammessi nella tabella qui sotto; la fonte è il punto dell'originale. Un **errore** non
si motiva mai. Una motivazione senza motivo o senza fonte è rifiutata dallo strumento.

Una riga copre tutti i difetti con quel messaggio in quell'elemento **che ci sono quando la
si scrive**: se in seguito ne compaiono altri sotto la stessa riga, lo strumento dà
`regressed`. Si guarda quello nuovo: o si corregge, o la riga vale anche per lui e lo si
conferma salvando il passo.

## K-05 — Correzioni per codice

| Codice | Causa tipica in un'estrazione | Correzione | Se la fonte non risponde |
|---|---|---|---|
| ERR01 pronome | frase scritta di getto | ripetere il termine (`del Soggetto`, non `suo`) | — |
| ERR03 intervallo | `tra X e Y` copiato dall'interfaccia | leggere il confronto nel codice (`<`, `<=`) e scrivere `(inclusi)` o `(esclusi)` | `(inclusi)`, registro |
| ERR07 parola vaga | testo preso da un manuale | sostituire con il valore o la condizione che il codice applica | togliere la parola solo se la frase resta vera senza; registro |
| ERR08 ordinamento | interrogazione senza `Ordinati per:` | l'ordinamento predefinito dell'elenco (parametro della chiamata, ordinamento iniziale della griglia) | `Ordinati per: senza ordine garantito.`, registro |
| ERR10 termine non definito | vedi K-06 | vedi K-06 | vedi K-06 |
| ERR11 etichetta ignota | etichetta inventata o refuso | l'etichetta dell'ontologia (`docs/07-ontology.md`) per quella classe | il contenuto passa nella clausola nota più vicina; se nessuna lo esprime, K-07 |
| ERR12 convenzione mancante | convenzione mai cercata | il valore applicato dall'originale: configurazione, formati di date e numeri, lunghezze predefinite, comportamento dei comandi disattivati | il valore dell'ambiente dell'originale descritto in `origin.md`; decisione `skill`, registro |
| ERR13 file non citato | modulo aggiunto dopo | citarlo in `Moduli:` nell'ordine di lettura (O-01…) | — |
| ERR14 dipendenza circolare | regola messa nel modulo sbagliato | spostare la regola nel modulo più alto (vincolo dichiarato dove si conoscono entrambi i concetti) | — |
| ERR15 tabella di casi | colonne e segnaposto non allineati | allineare alla frase `Quando:` | — |
| ERR16 esempio citato | nome cambiato | il nome attuale dell'esempio | — |
| ERR17 attore come dato | attore senza concetto | se l'originale conserva dati di chi usa (utenti, profili): concetto e `È:`; altrimenti togliere l'uso come dato | K-07 |
| ERR12, quando l'originale non applica nessun valore | nessun limite di lunghezza, nessun fuso fissato | scrivere ciò che l'originale fa davvero: `Testi senza lunghezza dichiarata: senza limite`, `Fuso orario: quello del dispositivo` | il valore dell'ambiente dell'originale; decisione `skill`, registro |
| WRN01 azione senza esempi | esempi mai scritti | K-08 | K-08 |
| WRN02 senza messaggio | il messaggio non è stato cercato | il testo che l'originale mostra (file dei testi, modelli, validatori, risposte d'errore), alla lettera | motivare: `l'originale non mostra testo` (comando disattivato o campo bloccato) oppure `messaggio del servizio, sorgenti mancanti` |
| WRN03 stato irraggiungibile | manca l'azione che lo assegna | cercare chi scrive quel valore (azione, reazione, servizio esterno) e dichiararlo | motivare: `assegnato da un sistema esterno` (con l'attesa scritta nel programma) |
| WRN04 concetto mai creato | manca l'azione di creazione | cercarla (pagina di inserimento, importazione, servizio) | motivare: `dato di installazione` oppure `custodito da un sistema esterno` (meglio: dichiararlo custodito, §8.1) |
| WRN06 regola in prosa | regola lasciata nella descrizione | portarla in `Regole:` nella forma canonica, lasciando la descrizione senza verbi di obbligo | — |
| WRN07 assegnato dal sistema | manca la regola di assegnazione | la regola letta nel codice, o l'attesa se lo assegna un servizio esterno | attesa (`Si attende che …`), registro |
| WRN08 attore senza schermata, schermata irraggiungibile | manca `Iniziale:` o un passaggio | la pagina d'ingresso e i collegamenti dell'originale (rotte, menu) | motivare: `raggiunta solo da un indirizzo diretto` |
| WRN09 schermata senza finestra | layout incompleto | aggiungerla a `Vale per:` della finestra che le somiglia, o dichiarare la sua finestra | — |
| WRN10 rifiuto senza esempio | esempio mai scritto | K-08 | K-08 |
| INT01 forma ignota | frase libera | riscriverla in una forma di `rules/canonical-forms.md` | K-07 |
| FMT01, FMT02 | ordine | riordinare secondo `rules/ordering.md` | — |

## K-05b — Casi che non hanno un codice

| Caso | Che cosa si scrive |
|---|---|
| Una condizione che l'originale **non controlla** prima di chiamare il servizio (il servizio può rifiutare) | non è una precondizione: è un'**attesa** nell'effetto (`si attende che …`, F-49), con l'esito del rifiuto; se i sorgenti del servizio mancano, registro |
| Un termine fissato da una forma canonica (per esempio F-46) che coincide con un'etichetta dell'interfaccia usata per altro | vince la forma canonica; l'altro uso prende il nome successivo nell'ordine di `rules/naming.md`; decisione `skill` |
| Dove vanno gli esempi | sotto l'azione che provano; sotto il concetto solo gli esempi di una regola che nessuna azione sola prova |
| Il testo del programma contraddice una decisione o una voce del registro | vale il registro (è la decisione più recente e motivata): si allinea il programma |

## K-06 — Termine non definito (ERR10)

Nell'ordine, la prima che vale:

1. **È un sinonimo** di un termine che esiste (il glossario o l'interfaccia lo mostrano): si
   sostituisce con il termine, e il sinonimo va nel glossario come scartato. Se l'originale lo
   usa davvero nell'interfaccia, lo si dichiara `detto anche`.
2. **È una parte** di un concetto che esiste (colonna, campo, proprietà negli inventari): si
   aggiunge l'attributo al concetto, con tipo e cardinalità letti nella fonte.
3. **È un concetto** a sé (tabella, entità, elenco di valori con più di un attributo negli
   inventari): si dichiara il concetto, o il Valore, secondo `rules/mappings.md`.
4. **È un valore di scelta o uno stato**: va in minuscolo, dichiarato fra le scelte o gli stati.
5. **È una condizione** (un aggettivo che il codice calcola): si scrive la condizione nominata.
6. **È il nome di una cosa dell'interfaccia** che non è un termine (una linguetta, un riquadro,
   un titolo): si scrive in minuscolo o fra virgolette.
7. **Nessuna delle precedenti**: K-03, dichiarandolo come attributo di testo del concetto di
   cui parla la frase, *dedotto*.

## K-07 — Ciò che il linguaggio non sa dire

Se nessuna forma del linguaggio esprime il comportamento, non lo si forza in una forma
sbagliata e non lo si toglie: resta nella descrizione dell'elemento (non normativa), con una
voce nel registro di categoria *Lacuna del linguaggio*, e l'avviso si motiva con
`lacuna del linguaggio`. Le lacune si elencano nel rapporto finale: sono il materiale per far
crescere il linguaggio.

## K-08 — Esempi senza utente

Ogni azione ha un esempio del caso normale e uno per ogni rifiuto con messaggio. Fonti, in
ordine:

1. i **test** dell'originale (provenienza *letto*);
2. i **dati di prova** dell'originale e le risposte salvate di un servizio simulato
   (*osservato (simulato)*: danno i valori, non il comportamento);
3. un caso **costruito dalla regola**: i dati si scelgono in modo che la condizione letta nel
   codice sia vera (o falsa, per il rifiuto) senza dubbio, e l'esito è quello che il codice
   produce, letto e non immaginato (*ricostruito*).

Negli esempi non entrano mai dati reali di persone o aziende: i valori presi dall'originale si
sostituiscono con valori di fantasia della stessa forma. Un esito che non si riesce a leggere
nella fonte non si scrive: l'esempio non si fa e l'avviso si motiva con
`esito non determinabile dai sorgenti`.

## K-09 — Rilettura assistita

Ciò che lo strumento non vede (ERR02 sinonimi, ERR04 quantificatori, ERR05 `e`/`o`, ERR06
unità, ERR09 riferimenti, WRN03 stati senza uscita, WRN05 proprietà non provate) lo trova un
**lettore separato**: un agente che ha solo il linguaggio, l'indice e il testo del programma,
non i sorgenti né il resto dell'estrazione. Il suo incarico è `templates/reader-prompt.md`,
sempre lo stesso: che cosa cerca, che cosa non segnala, le **cose note** (avvisi motivati,
lacune del linguaggio, termini fissati da una decisione) e la forma della risposta, con la
gravità di ogni difetto. Non corregge.

È **bloccante** un difetto per cui due programmatori, leggendo, realizzerebbero comportamenti
diversi; **minore** ogni altro. Le correzioni le fa chi ha i sorgenti, con K-01…K-08. La
rilettura si ripete finché un lettore nuovo non trova bloccanti, e al più sei volte: un
lettore severo trova sempre qualcosa, e ogni correzione può aprire una domanda nuova, quindi
"nessun difetto" non è un traguardo raggiungibile, "nessun bloccante" sì.

Un difetto che il lettore trova e che lo strumento avrebbe potuto vedere (un pronome, un
termine usato per due cose) è anche una segnalazione per lo strumento: va nel rapporto finale.
