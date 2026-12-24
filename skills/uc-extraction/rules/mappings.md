# Regole di corrispondenza

> Stato: provvisorie (versione 0.1), nate dal primo caso reale. Ogni regola ha un codice
> stabile (C-nn) da citare in `decisions.md`, nel registro e nella tracciabilità.

## Strato 1 — Dati e regole di business

| Codice | Se nell'originale c'è… | In UC diventa… |
|---|---|---|
| C-01 | Una tabella con chiave primaria propria, a cui l'utente si riferisce come "una cosa" (ha un elenco, un dettaglio, un nome nell'interfaccia) | Un **Concetto** |
| C-02 | Una chiave primaria tecnica (numero da sequenza, UUID) mai mostrata all'utente | Niente: accidentale (A-01). L'identità del concetto è implicita |
| C-03 | Una chiave tecnica mostrata all'utente (numero di pratica, codice) | Attributo `assegnato dal sistema`, con regola di assegnazione (WRN07) |
| C-04 | Una tabella di collegamento **senza** colonne proprie | Una relazione `zero o più` sul concetto più importante dei due; inversa implicita |
| C-05 | Una tabella di collegamento **con** colonne proprie (date, motivi, stati) | Un **Concetto** a sé, che ha i due concetti collegati come attributi |
| C-06 | Colonna `NOT NULL` / `@Basic(optional=false)` / `nullable=false` | Attributo obbligatorio (default UC) |
| C-07 | Colonna ammessa vuota | Attributo `facoltativo` |
| C-08 | `UNIQUE`, indice unico, chiave alternativa | `unico`, oppure `unico per X` se l'unicità è composta |
| C-09 | `CHECK (col IN (…))` su una colonna che **le azioni cambiano nel tempo** (attivo/inattivo, aperta/chiusa) | **Stati** del concetto; i valori diventano parole (C-11) |
| C-10 | `CHECK (col IN (…))` su una colonna scelta dall'utente e che non evolve | `(uno tra: …)` |
| C-11 | Codici di una sola lettera o numerici con significato | Parole minuscole della lingua del programma, prese dall'etichetta dell'interfaccia; se manca, dal commento del database. Il codice originale va nella tracciabilità |
| C-12 | Chiave esterna verso un'altra tabella-concetto | Attributo con tipo il concetto (`- un Libro`) |
| C-13 | Chiave esterna verso la stessa tabella con indicatore di riga attiva (es. `PARENT_ID` + `ACTIVE_*`) | Clausola **`Storico:`** del concetto (`03-language.md` §4.6), con gli attributi registrati per versione; l'indicatore di riga attiva non diventa un attributo |
| C-14 | Colonna o getter calcolato, vista che calcola un valore | **Derivazione** nelle Regole |
| C-15 | Vista che seleziona o unisce per mostrare un elenco | **Interrogazione** (non un concetto) |
| C-16 | Commento di colonna con un formato ("AAAAMMGG", "aaaa-mm-gg, hh:mm UTC") | Il tipo UC corrispondente (`data`, `momento`); il formato di memorizzazione è accidentale (A-04) |
| C-17 | Valore di default nel database o nell'interfaccia | Regola: `X di un nuovo Y è …`, solo se osservabile dall'utente |
| C-18 | Validazione nel codice (`if … throw`), annotazioni di vincolo (`@NotNull`, `@Size`, `@Pattern`), `required`/`length` nei metadati dell'interfaccia | Vincolo o precondizione; se le fonti divergono → registro (Regola divergente) |
| C-18b | Campo disabilitato nell'interfaccia quando ha già un valore, o dopo la creazione, o in certi stati | Vincolo di immutabilità (F-26, F-27); l'avviso mostrato prima del salvataggio è una conferma dell'azione (strato 2) |
| C-18c | Controllo di coerenza tra date (`a > b`, `a >= b`) | Vincolo F-30; il testo del messaggio è quello mostrato, anche se non corrisponde al confronto (→ registro) |
| C-19 | Lunghezza di colonna (`varchar2(50)`) | `testo di al più N caratteri` **solo** se l'interfaccia o una validazione la impone all'utente; altrimenti convenzione di progetto (A-05) |

## Strato 2 — Comportamento

| Codice | Se nell'originale c'è… | In UC diventa… |
|---|---|---|
| C-30 | Un endpoint o un metodo di servizio che modifica dati, invocato da un'azione dell'utente | Un'**Azione**, con il nome dell'azione come la vede l'utente (pulsante, voce di menu), non quello tecnico |
| C-31 | Più chiamate tecniche per un solo gesto dell'utente | Una sola Azione |
| C-32 | Un endpoint di sola lettura che restituisce elenchi o dettagli | **Interrogazione**; filtri → `Riceve:`; ordinamento di default → `Ordinati per:` |
| C-32b | Una lettura il cui risultato non si mostra come dato ma **decide che cosa l'interfaccia offre**: voci di menu, funzioni o permessi, elenchi di valori ammessi, parametri di configurazione, testi | Mai accidentale. Una capacità del **Sistema esterno** (o un'Interrogazione, se il backend è nel perimetro) con la regola che ne dipende scritta dove agisce (quali voci, quali azioni, quali valori). Se l'originale mostra ciò che arriva e il programma lo fissa (voci o valori elencati), la differenza va nel registro come attesa da verificare (K-03) |
| C-33 | Paginazione, dimensione di pagina | Accidentale (A-06), salvo che il numero di elementi sia un requisito |
| C-34 | Confini di transazione | Confini dell'Azione (atomicità) |
| C-35 | Messaggio d'errore restituito all'utente | Messaggio di rifiuto `altrimenti "…"`, nella lingua del programma, con il testo **esatto** mostrato all'utente (dalle traduzioni, se ci sono) |
| C-36 | Job pianificato, trigger, listener di eventi | **Reazione** |
| C-37 | Colonne e tabelle di audit (chi e quando ha inserito/modificato) | Una **Garanzia** di progetto; in più un attributo `assegnato dal sistema` solo se l'utente lo vede |
| C-38 | Colonna di versione per la concorrenza ottimistica (`VERSION`, `@Version`) | Accidentale (A-02): la semantica UC delle azioni già garantisce coerenza |

## Strato 3 — Verso l'esterno

| Codice | Se nell'originale c'è… | In UC diventa… |
|---|---|---|
| C-50 | Endpoint usato **solo** dal frontend dello stesso software | Nessun Servizio esposto: è interno alla realizzazione |
| C-51 | Endpoint usato da altri sistemi | **Servizio esposto**; `Contratto: vincolato` se i consumatori non cambieranno |
| C-52 | Chiamata a un sistema esterno, provider di autenticazione del cliente, invio di posta, file prodotti per terzi | **Sistema esterno** con capacità ed esiti; il sistema concreto va nel profilo "così com'è" |
| C-52b | Backend fuori perimetro (estrazione per fasi, o servizio di un altro gruppo) | I concetti che conserva hanno `Custodito da:` (Linguaggio §8.1); le sue regole note diventano attese (F-28) |
| C-53 | Varianti di configurazione per ambiente (dev/test/prod, provider di prova) | Profilo; nel programma solo la capacità astratta |

## Strato 4 — Verso l'interno

| Codice | Se nell'originale c'è… | In UC diventa… |
|---|---|---|
| C-70 | Ruolo, profilo, gruppo di utenti | **Attore** |
| C-71 | Permesso per funzione (anche se è un dato nel database) | `Chi:` delle azioni e `Per:` delle schermate; la tabella dei permessi è la fonte, il codice la conferma |
| C-72 | Route o pagina | **Schermata**; la pagina di arrivo dopo l'accesso → `Iniziale: sì` |
| C-72b | Barra o menu comune a tutte le pagine (home, impostazioni, uscita, utente collegato) | Convenzione di progetto `Comandi sempre disponibili` (Linguaggio §11.1), non voci ripetute in ogni schermata |
| C-73 | Guardia che chiede conferma prima di uscire con modifiche non salvate | Convenzione di progetto `Uscita con modifiche non salvate` (Linguaggio §11.1), una sola volta, non per schermata |
| C-74 | Campi di un modulo, colonne di una griglia (anche se generati da metadati) | `Mostra:` e `Richiede:` dell'azione collegata; l'ordine dei campi conta (O-22) |
| C-75 | Filtri di una griglia | `Riceve:` dell'interrogazione collegata |
| C-76 | Conferma prima di un'azione ("Sei sicuro…?") | Voce di `Permette:` con `, con conferma "…"`, con `se …` se è chiesta solo in certi casi; se il testo si compone di avvisi che dipendono dai dati, `, con conferma degli avvisi:` (Linguaggio §7.2). Le scelte si scrivono (`con le scelte …`) solo se non sono conferma e rinuncia |
| C-77 | Testi tradotti in più lingue | Convenzione di progetto `Lingue dell'interfaccia` (Linguaggio §11.1); i testi dei messaggi nella lingua del programma |
| C-78 | Stato dell'interfaccia ricordato (pagina, filtro, ordinamento della griglia) | `Ricorda:` della schermata (Linguaggio §7.2), perché osservabile |

## Strato 5 — Layout

| Codice | Se nell'originale c'è… | In UC diventa… |
|---|---|---|
| C-90 | Ordine dei campi e delle colonne | Ordine degli elementi in `Mostra:` (strato 4, O-22); l'ordine visivo nella `Disposizione:` della Finestra |
| C-90b | Pagine costruite con lo stesso schema (stesso componente di elenco, di dettaglio, di finestra sovrapposta) | Una sola **Finestra** del layout `original`, con `Vale per:` che elenca le schermate |
| C-91 | Larghezze in pixel, classi di griglia CSS | Proporzioni solo se evidenti (metà, un terzo); i pixel sono accidentali (A-07) |
| C-92 | Campi nascosti nella griglia ma presenti nel dettaglio | Distinzione tra elenco e dettaglio nella Disposizione della Finestra |
| C-93 | Colori, caratteri, logo | **Stile** del layout `original` |
| C-94 | Libreria di componenti grafici, tema del framework | `.uc/` dell'originale (corrispondenza layout → componenti); mai nel layout |
| C-95 | Schermate catturate dell'applicazione in esecuzione | `layouts/original/materials/`, di riferimento |
