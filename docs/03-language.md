# Definizione del linguaggio — bozza 0.1

> Bozza di lavoro. Ogni scelta qui è una **proposta**: le alternative e i dubbi sono in
> [Idee, dubbi, proposte](04-ideas-doubts-proposals.md). Gli esempi usano la lingua italiana;
> le parole chiave sono pensate per essere localizzabili (vedi §11.3). La struttura dei
> costrutti (classi, proprietà, vincoli) è fissata in [Ontologia](07-ontology.md).

## 1. Forma del testo

Un programma UC è un insieme di file di testo UTF-8 con estensione `.uc.md`, più il punto
d'ingresso `uc.md` (§11.1) da cui parte la lettura.
La sintassi è **compatibile con Markdown**: un programma UC si legge bene anche
su GitHub, GitLab o in qualunque visualizzatore Markdown, senza strumenti dedicati.

### 1.1 Elementi strutturali

| Elemento | Forma | Significato |
|---|---|---|
| **Dichiarazione** | `# Tipo: Nome` | Apre un elemento del programma (Concetto, Azione, …) |
| **Sottosezione** | `## Titolo` | Raggruppa parti di una dichiarazione (es. `## Esempi`) |
| **Clausola** | `Etichetta:` seguita da testo o da un elenco | Parte normativa della dichiarazione |
| **Descrizione** | paragrafo di prosa senza etichetta | Spiegazione **non normativa** |
| **Nota** | `> Nota: …` | Commento **non normativo** |
| **Tabella** | tabella Markdown | Dati di esempio o casi di verifica |

### 1.2 Normativo e descrittivo

Regola fondamentale di UC:

- **è normativo solo ciò che sta in una clausola** (`Ha:`, `Regole:`, `Chi:`, `Quando:`,
  `Effetto:`, …);
- la prosa libera è **descrizione**: aiuta il lettore, l'AI può usarla per capire il contesto,
  ma non la usa mai per determinare il comportamento.

Questo permette di scrivere in modo discorsivo senza che il discorso diventi specifica
per sbaglio.

Un'eccezione: le clausole di **Funzionalità** e **Compiti** (§11.4) non hanno nessun valore sul
comportamento. Organizzano la lettura del programma: se si tolgono, il software è lo stesso. Il
controllo ne verifica i nomi citati, ma nessuna release va aggiornata quando cambiano.

```markdown
# Concetto: Prestito

Il prestito registra che un socio ha portato a casa una copia di un libro.  ← descrizione

Ha:                                                                         ← normativo
- un Socio
- una Copia
- una Data di inizio (data)
- una Data di restituzione (data), facoltativa
```

## 2. Lessico

### 2.1 Termini definiti

Ogni nome del dominio (concetti, attributi, stati, azioni, attori…) è un **termine definito**.

- Un termine si scrive con l'**iniziale maiuscola** in qualunque punto della frase:
  `la Data di scadenza del Prestito`.
- Un termine può essere composto da più parole: `Data di scadenza`, `Socio studente`.
- Ogni termine usato deve essere dichiarato in un punto del programma (o di un modulo usato).
- Una parola con iniziale maiuscola a metà frase che non corrisponde a un termine è un errore.
- I plurali regolari sono riconosciuti automaticamente; quelli irregolari si dichiarano:
  `# Concetto: Uovo (plurale: Uova)`.
- Due nomi che differiscono solo per la desinenza, senza essere l'uno il plurale dell'altro,
  non si distinguono (`Saluta` e `Saluto`): è un errore (ERR18), e uno dei due va cambiato.
- I **nomi propri** (programma, moduli, azioni, interrogazioni, schermate, percorsi, procedimenti,
  reazioni, messaggi, sistemi esterni, servizi esposti, layout, profili) si citano solo nella
  forma dichiarata, mai al plurale: `Saluti` è il Programma Saluti, non il plurale dell'Azione
  Saluta.
- Dichiarazioni di **tipo diverso** possono avere lo stesso nome quando parlano della stessa
  cosa (il Concetto Socio e l'Attore Socio; il Modulo, l'Interrogazione e la Schermata
  Catalogo). Il contesto dice quale si intende (`andare a Catalogo` è una schermata,
  `eseguire Catalogo` un'interrogazione); se non basta, si premette il tipo
  (`la Schermata Catalogo`, `andare alla Schermata Catalogo`), altrimenti è ERR09. Due dichiarazioni dello stesso tipo non
  hanno mai lo stesso nome nello stesso modulo.

### 2.2 Letterali

| Letterale | Forma | Esempio |
|---|---|---|
| Testo | tra virgolette doppie | `"Il socio ha raggiunto il limite di prestiti."` |
| Numero | cifre, virgola decimale secondo la lingua | `5`, `0,50` |
| Importo | numero + valuta | `20,00 €`, `20,00 EUR` |
| Quantità | numero + unità | `3 kg`, `250 ml`, `30 giorni` |
| Percentuale | numero + `%` | `22%` |
| Data | formato ISO | `2026-03-10` |
| Ora | `hh:mm` + fuso se non c'è un fuso di progetto | `08:00`, `08:00 (Europe/Rome)` |
| Momento | data e ora, con le stesse regole per il fuso | `2026-03-10 09:00`, `2026-03-10 09:00 (Europe/Rome)` |
| Sì/No | `sì`, `no` | |
| Valore di scelta | parola minuscola dichiarata tra le scelte | `disponibile` |

### 2.3 Parole chiave

Le parole chiave sono parole comuni della lingua con un significato fissato.
Elenco iniziale (italiano):

- **cardinalità**: `un/uno/una`, `uno o più`, `zero o più`, `al più un`, `da N a M`, `facoltativo`
- **quantificatori**: `ogni`, `almeno un`, `nessun`, `esiste`, `uno solo tra`
- **confronto**: `è`, `non è`, `uguale a`, `maggiore di`, `minore di`, `almeno`, `al più`,
  `prima di`, `dopo`, `tra … e … (inclusi | esclusi)`
- **logica**: `e`, `o` (sempre inclusivo), `non`, `se … allora …`, `altrimenti`
- **tempo**: `oggi`, `adesso`, `ogni giorno`, `ogni N minuti`, `entro`, `fra`, `fa`
- **effetti**: `si crea`, `si elimina`, `diventa`, `aumenta di`, `diminuisce di`,
  `si aggiunge a`, `si toglie da`, `si invia`, `si registra`, `si chiede a … di` (a un
  sistema esterno, §8.1), `si attende che` (esito atteso di una richiesta)
- **aggregazione**: `il numero di`, `la somma di`, `la media di`, `il minore tra`,
  `il maggiore tra`, `il primo`, `l'ultimo`
- **procedimenti**: `sia`, `per ogni`, `finché`, `restituisci`, `ripeti`

### 2.4 Periodi

Due momenti (o due date) formano un **periodo**, scritto `dal X al Y`: comincia a X e finisce
a Y, **con Y escluso**. Il linguaggio fissa tre confronti, validi ovunque si scrive una
condizione:

| Forma | Vale quando |
|---|---|
| `il periodo dal A al B si sovrappone al periodo dal C al D` | A è prima di D e C è prima di B |
| `il periodo dal A al B contiene il periodo dal C al D` | A non è dopo C e D non è dopo B |
| `il M è nel periodo dal A al B` | M non è prima di A ed è prima di B |

Poiché la fine è esclusa, un periodo che finisce alle 10:00 e uno che comincia alle 10:00
non si sovrappongono. Quando un concetto ha due attributi che fanno da inizio e da fine, una
derivazione dà un nome al suo periodo (`Il Periodo di una Prenotazione è il periodo
dall'Inizio alla Fine.`) e poi si scrive `il Periodo di P si sovrappone al Periodo di Q`.

### 2.5 Espressioni matematiche

Le formule semplici si possono scrivere con i simboli `+ − × ÷ =` e le parentesi:

```
- Il Totale di una Riga è Quantità × Prezzo unitario.
```

## 3. Tipi di valore

Tipi astratti, senza alcun riferimento alla loro rappresentazione tecnica.

| Tipo | Note |
|---|---|
| `testo` | Facoltativo: `di al più N caratteri`, `su una riga`, `formato …` |
| `testo lungo` | Testo su più righe |
| `numero intero` | Facoltativo: `da N a M`, `positivo` |
| `numero decimale` | Obbligatoria la precisione: `con 2 decimali` |
| `importo` | Valuta fissa o variabile; arrotondamento dalle convenzioni |
| `percentuale` | |
| `quantità in <unità>` | `quantità in kg` |
| `data` | Giorno del calendario, senza ora |
| `ora` | Ora del giorno |
| `momento` | Data e ora assolute (un istante) |
| `durata` | `30 giorni`, `2 ore` |
| `sì/no` | |
| `documento` | Un file allegato; facoltativo: `di tipo pdf`, `di al più 10 MB` |
| `immagine` | |
| `uno tra: a, b, c` | Scelta tra valori fissi (enumerazione) |
| un Concetto | Riferimento a un elemento di quel concetto |
| un Valore | Valore composto, senza identità (vedi §4.3) |

**Tipi standard di dominio** (libreria standard, con validazione definita dalla norma che li
regola): `indirizzo email`, `numero di telefono`, `codice fiscale`, `partita IVA`, `IBAN`,
`codice ISBN`, `indirizzo web`, `codice paese`, `codice lingua`, …

Se l'attributo ha come nome il termine di un concetto, il tipo si omette:
`- una Copia` significa "un riferimento a un elemento del concetto Copia".

## 4. Dominio

### 4.1 Concetto

Un concetto è una cosa del dominio con **identità**: due elementi con gli stessi valori
restano due elementi diversi.

```markdown
# Concetto: Libro

Ha:
- un Codice ISBN (codice ISBN), unico
- un Titolo (testo di al più 300 caratteri)
- uno o più Autori (testo)
- un Anno di pubblicazione (numero intero), facoltativo
- un Genere (uno tra: romanzo, saggio, poesia, ragazzi, altro)
- zero o più Copie

Regole:
- Il numero di Copie disponibili di un Libro è il numero delle Copie del Libro con Stato disponibile.
```

Clausole di un concetto:

| Clausola | Contenuto |
|---|---|
| `Ha:` | Attributi e relazioni, con cardinalità e tipo |
| `Identificato da:` | Attributi che identificano un elemento per gli umani (non tecnici) |
| `Regole:` | Derivazioni, vincoli, definizioni di condizioni (§5) |
| `Stati:` / `Stato iniziale:` | Ciclo di vita (§4.4) |
| `È un:` | Specializzazione di un altro concetto (§4.5) |
| `Storico:` | Conservazione delle versioni (§4.6) |
| `Custodito da:` | Il concetto è conservato da un sistema esterno (§8.1) |
| `Proprietà:` | Affermazioni da verificare (§9.2) |

**Cardinalità.** Ogni attributo è **obbligatorio**, salvo `facoltativo`.

| Scrittura | Significato |
|---|---|
| `un X` | esattamente uno |
| `un X, facoltativo` / `al più un X` | zero o uno |
| `uno o più X` | almeno uno |
| `zero o più X` | qualsiasi numero |
| `da 2 a 5 X` | tra 2 e 5 inclusi |

**Unicità.** `unico` = nessun altro elemento dello stesso concetto ha lo stesso valore.
`unico per Socio` = unico tra gli elementi con lo stesso Socio.

**Valori non validi.** Tipo, lunghezza, formato, obbligatorietà e unicità di un attributo
valgono sempre, come i vincoli: un'azione che darebbe a un attributo un valore non valido è
rifiutata, senza effetti (§6.1). Il messaggio si può dare sull'attributo, in fondo alla riga:
`- un Nome (testo), unico, altrimenti "Esiste già una sala con questo nome."`. Se manca, il
testo lo sceglie la realizzazione, nella lingua dell'interfaccia, e deve dire quale attributo
e perché (manca, troppo lungo, formato sbagliato, già usato).

**Valori assegnati dal sistema.** `assegnato dal sistema` indica che il valore non è fornito
da chi crea l'elemento: `- un Numero (testo), unico, assegnato dal sistema, formato "P-AAAA-NNNNN"`.
Il programma deve dire **come** il valore viene assegnato, con una regola
(`Il Numero di tessera di un nuovo Socio è il successivo al più alto già assegnato; il primo
è "T-00001".`); altrimenti è una lacuna (WRN07). Un formato non deve porre limiti che
dipendono dalla scala: `"T-" e un numero progressivo di almeno 5 cifre`, non `"T-NNNNN"`,
che si esaurirebbe a 99.999 soci.

### 4.2 Relazioni

Una relazione è un attributo il cui tipo è un concetto. Le relazioni inverse sono
implicite: se un Prestito ha una Copia, allora "i Prestiti della Copia" è un'espressione
valida senza doverla dichiarare.

Composizione: `- una o più Righe, che fanno parte dell'Ordine` indica che le Righe non
esistono senza l'Ordine (si eliminano con esso).

### 4.3 Valore

Un valore composto senza identità: due Indirizzi con gli stessi campi sono lo stesso Indirizzo.

```markdown
# Valore: Indirizzo

Ha:
- una Via (testo)
- un Numero civico (testo)
- un CAP (testo, formato "NNNNN")
- una Città (testo)
```

### 4.4 Ciclo di vita

```markdown
Stati: disponibile, in prestito, in riparazione, dismessa.
Stato iniziale: disponibile.
Stati finali: dismessa.
```

Le transizioni non si dichiarano qui: sono gli **effetti delle azioni** (`lo Stato della
Copia diventa in prestito`). Il controllo verifica che ogni stato sia raggiungibile e che
dagli stati finali non si esca.

### 4.5 Specializzazione

```markdown
# Concetto: Socio studente

È un: Socio.

Ha anche:
- un Istituto (testo)
- una Data di fine iscrizione (data)
```

Un Socio studente è un Socio a tutti gli effetti: tutte le regole e le azioni sul Socio
valgono anche per lui.

### 4.6 Storico

Molti domini conservano ogni versione di un elemento, e l'utente la vede (schermate di storico,
motivo obbligatorio della modifica).

```markdown
Storico: si conserva ogni versione, con l'Utente e il Momento della modifica e la Motivazione
della modifica.
```

Significato:
- ogni azione che modifica o elimina un elemento ne chiude la versione corrente e, se
  l'elemento resta, ne apre una nuova; nessuna versione si cancella;
- gli attributi elencati dopo `con` sono registrati per ogni versione;
- sono espressioni valide "le versioni del Y", "la versione del Y in vigore il <momento>",
  "la versione corrente del Y"; le relazioni di una versione sono quelle in vigore quando la
  versione era corrente;
- un elemento eliminato resta, con tutte le sue versioni, e non è più **attivo**: le
  interrogazioni, salvo dire il contrario, vedono solo la versione corrente degli elementi attivi.

## 5. Regole

Le regole stanno nella clausola `Regole:` di un concetto o di un modulo. Nel modulo, prima delle
dichiarazioni, vanno quelle che riguardano più concetti o un valore (che non ha regole proprie):

```markdown
# Modulo: Viaggi

Usa: Famiglie, Allenamenti.

Regole:
- Una Corsa è aperta quando adesso è prima della Chiusura della Corsa.
```

Tre forme:

| Forma | Struttura | Esempio |
|---|---|---|
| **Derivazione** | `X è <espressione>` | `La Data di scadenza di un Prestito è la Data di inizio più 30 giorni.` |
| **Condizione nominata** | `un X è <aggettivo> quando <condizione>` | `Un Prestito è attivo quando non ha Data di restituzione.` |
| **Vincolo** | `X deve …` / `X non può …` | `Un Socio non può avere più di 5 Prestiti attivi.` |

- Una **derivazione** è sempre vera: il valore è calcolato, mai inserito.
- Una **condizione nominata** introduce un nuovo termine (`attivo`) usabile ovunque.
- Un **vincolo** non può mai essere violato: ogni azione che lo violerebbe viene rifiutata
  (il messaggio di rifiuto si può dare con `, altrimenti "…"`),
  **in qualunque modulo** sia dichiarata, anche in un modulo che non vede il concetto del
  vincolo. Così un modulo di livello più alto può limitare le azioni di uno di livello più
  basso senza creare dipendenze circolari (es. "Un Socio cessato non può avere Prestiti
  attivi" nel modulo Prestiti vale per Cessa socio del modulo Soci).
- Un vincolo può riguardare il **cambiamento** di un valore: `Il X di un Y non può cambiare
  dopo la creazione.`, `Il X di un Y, una volta dato, non può cambiare.`; vale per tutte le
  azioni, come ogni vincolo.
- Un'**attesa** (`Si attende che …`) è una regola che il programma conosce ma che non decide
  lui: la decide il sistema esterno che custodisce il concetto (§8.1). Non rende rifiutata
  un'azione: se il sistema esterno rifiuta, l'azione ha l'esito del rifiuto. Le attese
  servono alla comprensione, agli esempi e alle prove con un sistema esterno simulato.
- Le regole di un concetto o di un modulo possono avere i propri **esempi**, in una sottosezione
  `## Esempi` del concetto o del modulo.

## 6. Comportamento

### 6.1 Azione

Un'azione è qualcosa che un attore (persona o sistema) chiede di fare.

```markdown
# Azione: Presta copia

Chi: un Bibliotecario.

Richiede:
- un Socio
- una Copia

Quando:
- il Socio è attivo, altrimenti "La tessera del socio non è attiva."
- la Copia è disponibile, altrimenti "La copia non è disponibile."
- il Socio ha meno di 5 Prestiti attivi, altrimenti "Il socio ha raggiunto il limite di prestiti."

Effetto:
- si crea un Prestito con Socio il Socio, Copia la Copia, Data di inizio oggi
- lo Stato della Copia diventa in prestito

Restituisce: il Prestito creato.
```

| Clausola | Significato |
|---|---|
| `Chi:` | Attori autorizzati, eventualmente con condizioni (`il Socio del Prestito`) |
| `Richiede:` | Dati in ingresso, con cardinalità e tipo |
| `Quando:` | Precondizioni; ognuna può avere il proprio messaggio di rifiuto |
| `Effetto:` | Cambiamenti di stato, creazioni, eliminazioni, invii; richieste a un sistema esterno (`si chiede al … di`) ed esiti attesi (`si attende che`) |
| `Restituisce:` | Ciò che l'attore riceve in caso di successo: un elemento, un valore, il risultato di un Procedimento o un testo con segnaposto (§7.4) |

Un'azione ha almeno uno fra `Effetto:` e `Restituisce:` (ERR19). Senza effetti, l'azione
calcola e restituisce senza cambiare niente: è il modo in cui un attore ottiene un calcolo
(un Procedimento, invece, non si esegue da solo: lo usano azioni, regole e altri procedimenti).

```markdown
# Azione: Saluta

Chi: un Visitatore.

Richiede:
- un Nome (testo di al più 50 caratteri), altrimenti "Scrivi il tuo nome, al più 50 caratteri."

Restituisce: il testo "Ciao, {Nome}!".
```

**Messaggio di un ingresso.** Come per gli attributi (§4.1), un ingresso può dare il messaggio
di rifiuto in fondo alla riga: vale quando l'ingresso manca o non è valido, e va scritto per
entrambi i casi (`"Scrivi il tuo nome, al più 50 caratteri."`, non `"Scrivi il tuo nome."` che a
chi ha scritto un nome troppo lungo non dice niente). Un testo vuoto o
fatto solo di spazi è un ingresso mancante: non serve una precondizione `il Nome non è vuoto`.
Un testo inserito (ingresso o attributo) vale **senza gli spazi iniziali e finali**: è così che
si controlla, si conserva e si mostra (`"  Anna "` dà `"Ciao, Anna!"`).

Semantica fissata dal linguaggio:

- **Atomicità**: gli effetti avvengono tutti o nessuno.
- **Ingressi non validi**: prima delle precondizioni si controlla che gli ingressi ci siano
  e siano validi per tipo, lunghezza e formato (§4.1, Valori non validi); l'unicità si
  controlla con i vincoli, dopo gli effetti. Negli esempi un rifiuto di questo genere senza
  messaggio nel programma si scrive `Allora: rifiutata.`
- **Ordine dei rifiuti**: se più precondizioni falliscono, vale il messaggio della **prima**
  nell'ordine in cui sono scritte.
- **Vincoli**: dopo gli effetti, tutti i vincoli devono essere veri; altrimenti l'azione è
  rifiutata con il messaggio del vincolo.
- **Riferimenti**: dentro un'azione, `il Socio` indica il Socio richiesto in ingresso.
  Se ci sono due ingressi dello stesso tipo, vanno nominati (`un Socio, detto Cedente`).
- **Chi esegue**: `il <Attore> che esegue` indica l'elemento che corrisponde all'attore che
  sta eseguendo l'azione o l'interrogazione (`si crea una Prenotazione con Dipendente il
  Dipendente che esegue`). L'attore deve avere `È:` (§7.1): senza, non corrisponde a nessun
  dato.

### 6.2 Reazione

Qualcosa che il sistema fa da solo quando accade un fatto.

```markdown
# Reazione: Conferma di prestito

Quando: si crea un Prestito.

Effetto:
- si invia al Socio del Prestito, tramite Posta, il messaggio Conferma prestito
```

Fatti che possono attivare una reazione: `si crea un X`, `si elimina un X`,
`lo Stato di un X diventa s`, `un attributo di un X cambia`, `una condizione diventa vera`
(`un Prestito diventa scaduto`).

### 6.3 Pianificazione

Reazioni legate al tempo.

```markdown
# Reazione: Promemoria di scadenza

Ogni giorno alle 08:00.

Per ogni Prestito attivo con Data di scadenza fra 3 giorni:
- si invia al Socio del Prestito, tramite Posta, il messaggio Promemoria scadenza
```

### 6.4 Procedimento

Per la logica che è naturale esprimere a passi (calcoli, algoritmi del dominio).

```markdown
# Procedimento: Calcola multa

Riceve: un Prestito.
Restituisce: un importo.

Passi:
1. Sia Ritardo il numero di giorni dalla Data di scadenza alla Data di restituzione del Prestito.
2. Se Ritardo è al più 0, restituisci 0,00 €.
3. Restituisci il minore tra Ritardo × 0,50 € e 20,00 €.
```

`Sia` introduce un nome locale, valido solo nel procedimento.
Un procedimento non ha effetti: calcola e restituisce. Gli effetti stanno nelle azioni.

Un procedimento può citare **algoritmi o norme noti** quando il risultato è osservabile
e definito da essi: `ordina in modo stabile per Cognome`, `calcola il codice di controllo
secondo ISO 7064`.

### 6.5 Interrogazione

Domande sui dati, con un risultato ordinato e definito.

```markdown
# Interrogazione: Prestiti scaduti

Chi: un Bibliotecario.

Elenca: i Prestiti attivi con Data di scadenza prima di oggi.
Ordinati per: Data di scadenza, dal meno recente; poi Cognome del Socio, alfabetico.
Per ognuno:
- il Nome e il Cognome del Socio
- il Titolo del Libro della Copia
- la Data di scadenza
- i giorni di ritardo
```

Clausole: `Chi:`, `Riceve:` (parametri, facoltativo), `Elenca:`, `Ordinati per:`, `Per ognuno:`.

Un'interrogazione che mostra gli stessi dati di un'altra, per ogni elemento, lo dice con
`Per ognuno: come <Interrogazione>.` (per esempio lo storico di un elemento, che ha le colonne
dell'elenco).

Ogni interrogazione che restituisce un elenco **deve** dichiarare un ordinamento oppure
`senza ordine garantito`. Fra elementi che l'ordinamento dichiarato lascia alla pari vale
l'ordine di creazione, dal meno recente.

Senza `Per ognuno:` l'interrogazione restituisce, di ogni elemento, tutti gli attributi del
concetto, nell'ordine in cui sono dichiarati.

## 7. Interazione

### 7.1 Attore

```markdown
# Attore: Socio

Una persona iscritta alla biblioteca.

È: un Socio.                     ← l'attore corrisponde a un elemento di un concetto
Vede:
- il Catalogo
- solo i propri Prestiti
```

Un attore senza `È:` è solo un ruolo: il programma non ne conserva nessun dato. Per usarlo
come dato (`- un Dipendente` fra gli attributi di un concetto, `il Dipendente che esegue`)
serve un concetto, e l'attore lo indica con `È:`; usare come dato un attore senza concetto è
un errore (ERR17).

Un attore può **estenderne** un altro:

```markdown
# Attore: Responsabile

È un: Dipendente.                ← può tutto ciò che può un Dipendente, e vede ciò che vede
```

Dove `Chi:` o `Per:` nominano un Dipendente vale anche il Responsabile; ciò che è scritto per
il solo Responsabile non vale per il Dipendente. Se l'attore esteso ha `È:`, vale anche per
chi lo estende.

Gli attori possono essere persone o **sistemi esterni** che chiamano il nostro.
`Chi:` nelle azioni è la fonte di verità dei permessi; `Vede:` regola la visibilità dei dati.

### 7.2 Schermata

Descrive **che cosa** un attore vede e può fare in un punto dell'interazione.
Come è disposta e come appare non sta nel programma ma nei layout del progetto (§7.5): una
schermata può avere aspetti diversi in layout diversi, con lo stesso contenuto.

```markdown
# Schermata: Scheda socio

Per: un Bibliotecario.
Riguarda: un Socio.

Mostra:
- Nome, Cognome, Numero di tessera del Socio
- i Prestiti attivi del Socio, ordinati per Data di scadenza
- un avviso "Prestiti scaduti" se il Socio ha almeno un Prestito scaduto

Permette:
- Presta copia, con il Socio già scelto
- Restituisci copia, per ciascun Prestito attivo
- andare a Elenco soci
```

`Mostra:` può contenere **il risultato di un'azione** che la schermata permette:
`- il risultato di Saluta` è ciò che ha restituito l'ultima esecuzione di Saluta da questa
schermata; prima della prima esecuzione non c'è. Mostrare il risultato di un'azione che la
schermata non permette è un avviso (WRN11).

Clausole: `Per:` (attori), `Riguarda:` (l'elemento su cui la schermata è aperta, facoltativo),
`Iniziale: sì` (la prima schermata che l'attore vede), `Mostra:`, `Permette:`, `Ricorda:`
(facoltativo).

Una voce di `Permette:` può chiedere una **conferma** prima di eseguire, in tre forme:
- con un testo fisso: `- Cessa socio, con conferma "Cessare la tessera di {Nome} {Cognome}?"`;
- solo in certi casi, con la condizione dopo il testo: `…, con conferma "…" se <condizione>`;
- con gli **avvisi** che valgono: `…, con conferma degli avvisi:` seguita da un elenco rientrato
  di voci `"testo", se <condizione>`; la conferma si chiede solo se almeno un avviso vale, e
  mostra quelli che valgono, nell'ordine dell'elenco.

```markdown
Permette:
- Modifica libro, con conferma degli avvisi:
  - "Il Codice ISBN non sarà più modificabile.", se si indica ora il Codice ISBN
  - "Le Copie in prestito restano al Socio.", se il Libro diventa non prestabile
```

Le scelte offerte sono conferma e rinuncia, con i testi della lingua dell'interfaccia; se
contano testi precisi si aggiungono in fondo alla riga della voce (con gli avvisi, prima dei due
punti): `, con le scelte "ok" e "annulla"`.
`Ricorda:` dice che cosa la schermata conserva da una visita all'altra (il testo di ricerca,
la pagina, l'ordinamento scelto) e fino a quando, perché è un comportamento osservabile:
`Ricorda: il testo di ricerca, finché l'utente resta collegato.`

`Permette:` elenca azioni, interrogazioni e passaggi ad altre schermate (`andare a …`);
una voce può essere limitata a un attore (`(solo un Bibliotecario)`).

Semantica fissata dal linguaggio:

- **Chi non può mai**: una voce che l'attore non può eseguire per il suo ruolo (non è fra
  quelli di `Chi:`, o la voce è limitata a un altro attore) per lui non c'è.
- **Chi non può ora**: un'azione che l'attore non può eseguire per lo stato dei dati — una
  condizione di `Quando:` non vera, o un `Chi:` che dipende dall'elemento (`il Dipendente
  della Prenotazione`) — è nascosta o mostrata come non disponibile: lo dice una convenzione
  di progetto obbligatoria.
- **Scelta di un elemento**: quando un'azione o un'interrogazione chiede un elemento di un
  concetto e la voce non lo fissa (`con il Socio già scelto`, `per ciascun Prestito`),
  l'attore lo sceglie fra quelli che può vedere (`Vede:`), ognuno indicato con ciò che lo
  identifica (`Identificato da:`) e in quell'ordine.
- **Risultati aggiornati**: ciò che la schermata mostra corrisponde sempre ai dati dopo
  l'ultima azione eseguita da lì. Il risultato di un'interrogazione con parametri si mostra
  da quando i parametri sono stati dati.

Ogni attore deve avere una schermata iniziale, e ogni schermata deve essere raggiungibile
da quella (WRN08).

### 7.3 Servizio esposto

Ciò che il sistema offre ad altri sistemi, senza indicare il protocollo.

```markdown
# Servizio esposto: Disponibilità libro

Per: sistemi esterni autorizzati.
Riceve: un Codice ISBN.
Risponde: il numero di Copie disponibili del Libro; "sconosciuto" se il Libro non esiste.
```

**Contratto vincolato.** Se il servizio ha già consumatori che non cambieranno (tipico
nell'estrazione da software esistente), la sua forma esatta è un requisito osservabile:

```markdown
# Servizio esposto: Disponibilità libro

Per: sistemi esterni autorizzati.
Riceve: un Codice ISBN.
Risponde: il numero di Copie disponibili del Libro; "sconosciuto" se il Libro non esiste.

Contratto: vincolato, secondo contracts/availability-v2.json.
```

Il file di contratto (OpenAPI, WSDL, schema di messaggio, tracciato di file…) è un
**allegato**: è l'unico punto in cui una forma tecnica entra nel programma, ed entra come
standard da rispettare (P3), non come scelta. Una realizzazione è conforme solo se rispetta
il contratto alla lettera. Senza `Contratto:` la forma è libera.

Lo stesso vale per i **Sistemi esterni** (§8) di cui si usa un'interfaccia fissata
(`Contratto: secondo contracts/bank-cbi-record.txt`).

### 7.4 Messaggio

Testi inviati agli utenti, con segnaposto tra parentesi graffe.

```markdown
# Messaggio: Promemoria scadenza

Oggetto: "Il tuo prestito scade il {Data di scadenza}"
Testo:
"Ciao {Nome del Socio}, ti ricordiamo di restituire «{Titolo del Libro della Copia}»
entro il {Data di scadenza}."
```

I **segnaposto** valgono in ogni testo del programma che si mostra o si restituisce, non solo
nei messaggi: `Restituisce: il testo "Ciao, {Nome}!"`, un avviso di `Mostra:`, una conferma.
Ogni segnaposto nomina termini visibili in quel punto (un ingresso, un attributo
dell'elemento, `Nome del Socio`); altrimenti è ERR10. Il valore si inserisce così come si
mostra, secondo le convenzioni di progetto.

### 7.5 Layout

Un layout è **una soluzione grafica completa** del programma: solo grafica, indipendente dai
componenti e dalle librerie di terze parti, quindi invariante rispetto alla tecnologia come
il programma. Non fa parte del programma: sta nel progetto UC, nella cartella
`layouts/<nome>/`, e un progetto può averne più d'uno (es. classico per il banco, compatto per
il telefono). Ogni release ne sceglie uno (vedi [Architettura](02-architecture.md)).

```
layouts/classic/
├── layout.uc.md      il punto d'ingresso del layout
├── style.uc.md       identità visiva (§7.6)
├── windows.uc.md     impronta di ogni tipo di finestra
└── materials/        mockup, immagini, video, descrizioni: di riferimento
```

```markdown
# Layout: Classico

Programma: Biblioteca.

Intento: sobrio e denso per il lavoro al banco; le azioni principali sempre in vista.

Dispositivi: computer, schermi larghi; usabile anche su tablet.

Stile: style.uc.md.
Finestre: windows.uc.md.
Materiali:
- materials/member-card.png: la scheda di un socio con tre prestiti, uno scaduto
```

Clausole di `layout.uc.md`: `Programma:`, `Intento:`, `Dispositivi:`, `Stile:`,
`Finestre:`, `Materiali:`.

**Finestre.** Il layout non descrive le schermate una per una: dà l'**impronta a tutte le
finestre simili**. Una Finestra è un tipo di finestra; `Vale per:` dice a quali schermate si
applica, per nome o con un criterio; `Disposizione:` ne descrive la struttura visiva: quali
regioni ha, che cosa sta in ciascuna, in che ordine, con quale importanza relativa, come si
adatta allo spazio disponibile.

```markdown
# Finestra: Scheda

Vale per: le schermate con `Riguarda:` (Scheda socio, Scheda libro).

Disposizione:
- intestazione: l'elemento di cui la schermata tratta come titolo; i suoi dati identificativi
  e lo Stato accanto, in evidenza minore
- area principale, due terzi della larghezza:
  - gli avvisi, in evidenza di allarme, solo se presenti
  - gli elenchi come tabella, con le azioni su ogni riga nell'ultima colonna
- colonna laterale, un terzo della larghezza:
  - la prima azione sull'elemento, come azione principale
  - le altre azioni, come azioni secondarie
- su schermi stretti: la colonna laterale va sotto l'intestazione, prima dell'area principale
```

Una Finestra con una sola schermata in `Vale per:` ne fissa l'aspetto in modo specifico;
quando una schermata ricade in più Finestre, vale la più specifica (quella che la nomina).

Vocabolario della disposizione (iniziale):

| Categoria | Parole |
|---|---|
| **Regioni** | intestazione, area principale, colonna laterale, piede, barra degli strumenti, barra di navigazione |
| **Presentazioni** | testo, titolo, elenco, tabella, scheda, griglia di schede, modulo, gruppo, schede a linguette, finestra sovrapposta, pannello richiudibile, grafico |
| **Proporzioni** | frazioni esplicite (metà, un terzo, due terzi, un quarto), `tutta la larghezza` |
| **Ordine e accostamento** | sopra, sotto, accanto, prima, dopo, in colonna, in riga |
| **Importanza** | azione principale, azione secondaria, in evidenza, in evidenza minore, in evidenza di allarme |
| **Adattamento** | `su schermi stretti`, `su schermi larghi`: che cosa si sposta, si nasconde o si richiude |

Regole:

- un layout **non aggiunge contenuto**: può solo disporre ciò che le schermate del programma
  dicono in `Mostra:` e `Permette:` (un elemento disposto ma non mostrato è un errore);
- niente componenti né librerie: "tabella", non il nome di un componente; la scelta dei
  componenti sta nella `.uc/` della release;
- niente pixel: proporzioni e rapporti; colori e caratteri stanno nello Stile;
- ogni schermata del programma ricade in almeno una Finestra di ogni layout (WRN09);
- i **materiali** sono di riferimento, non normativi: i dettagli veri si trattano nella
  release. Un dettaglio deciso in una release può essere riportato nel layout (promosso),
  e da quel momento vale per tutte le release che usano il layout.

Una release **rispetta il layout** quando la disposizione delle finestre è quella del
layout, colori, rapporti dimensionali e rapporti visivi sono coerenti con lo stile e con i
materiali, e l'utente l'ha approvata (livello E4 in [Architettura](02-architecture.md)).

### 7.6 Stile

Lo stile raccoglie l'identità visiva di un layout, in termini astratti, nel file
`style.uc.md` del layout, condiviso da tutte le sue finestre.

```markdown
# Stile: Classico

Colori:
- principale: #1F4E79
- accento: #E3A21A
- allarme: #B00020
- sfondo: chiaro

Caratteri:
- testo: senza grazie, leggibile
- titoli: con grazie

Forme: angoli leggermente arrotondati.
Densità: compatta per i Bibliotecari, ariosa per i Soci.
Icone: tratto sottile.
Tono dei testi: cordiale, dando del tu ai Soci.
Accessibilità: contrasto adeguato alle norme vigenti.
```

I valori di colore sono un'eccezione accettata alla regola "niente dettagli tecnici":
un colore è un fatto visivo, non una scelta tecnologica.

### 7.7 Percorso

Una sequenza guidata di passi che l'utente compie per arrivare a un risultato
(procedure guidate, flussi a più schermate).

```markdown
# Percorso: Iscrizione online

Per: un visitatore.

Passi:
1. Dati personali: Nome, Cognome, Indirizzo email.
2. Verifica dell'indirizzo email: si invia un codice; il visitatore lo inserisce.
3. Riepilogo e conferma.

Si può tornare indietro: da ogni passo al precedente, senza perdere i dati inseriti.
Se si abbandona: i dati inseriti non si conservano.
Al termine: si crea il Socio con i dati inseriti e si mostra il messaggio Benvenuto.
```

## 8. Sistemi esterni

```markdown
# Sistema esterno: Posta

Sa fare:
- Invia messaggio a un indirizzo email, con un oggetto e un testo.
  Esiti: inviato, non recapitabile.

Se non risponde: si riprova; il messaggio non va perso.
Se non recapitabile: si registra l'esito; non si riprova.
```

Il programma dichiara **che cosa** il sistema esterno sa fare e quali esiti può dare.
`Se <esito>:` dice che cosa accade quando una capacità dà quell'esito; `Se non risponde:`
vale quando il sistema non dà nessun esito. Un esito senza clausola non ha effetti oltre a
quelli dell'azione che ha fatto la richiesta.
Quale sistema concreto sia (e con quale protocollo) lo decide il profilo.

### 8.1 Concetti custoditi da un sistema esterno

Un programma può mostrare e modificare elementi che **non conserva lui**: li conserva un
sistema esterno, che ne applica anche regole che il programma non conosce.

```markdown
# Concetto: Strumento

Custodito da: Servizio titoli.

Ha:
- un Codice (testo di al più 50 caratteri)
- una Descrizione (testo), facoltativa

Regole:
- Il Codice di uno Strumento non può cambiare dopo la creazione.
- Si attende che due Strumenti attivi non abbiano lo stesso Codice.
```

Significato:
- attributi e regole sono **quelli che il programma conosce**; il sistema esterno può averne
  altri;
- i vincoli sono controllati dal programma prima di chiedere qualcosa al sistema esterno; le
  regole che decide solo il sistema esterno sono **attese** (§5);
- ogni azione che crea, modifica o elimina il concetto lo fa **tramite** il sistema esterno
  (`Effetto: si chiede al Servizio titoli di …`); se il sistema rifiuta, l'azione non ha
  effetto e l'utente vede il motivo restituito;
- un valore `assegnato dal sistema` di un concetto custodito lo assegna il sistema esterno:
  basta un'attesa al posto della regola di assegnazione (WRN07 non si applica).

Quando il programma si allarga e prende su di sé la custodia del concetto (dubbio B19), si
toglie `Custodito da:`, le attese diventano vincoli o regole di assegnazione, e gli effetti
"si chiede a … di" diventano effetti diretti.

## 9. Verifica

### 9.1 Esempi

Gli esempi sono la parte del programma che ne fissa il significato in modo inequivocabile.
Diventano test automatici in ogni realizzazione.

```markdown
## Esempi

### Prestito normale
Dato:
- oggi è 2026-03-10
- un Socio "Mario Rossi" attivo, senza Prestiti
- una Copia "C-001" disponibile del Libro "Il nome della rosa"
Quando: un Bibliotecario esegue Presta copia con Socio "Mario Rossi" e Copia "C-001".
Allora:
- esiste un Prestito di "Mario Rossi" per "C-001" con Data di scadenza 2026-04-09
- lo Stato della Copia "C-001" è in prestito

### Limite raggiunto
Dato:
- un Socio "Anna Bianchi" attivo con 5 Prestiti attivi
- una Copia "C-002" disponibile
Quando: un Bibliotecario esegue Presta copia con Socio "Anna Bianchi" e Copia "C-002".
Allora: rifiutata con "Il socio ha raggiunto il limite di prestiti."
```

**Risultato.** `Allora: restituisce …` verifica ciò che l'azione restituisce:
`Allora: restituisce "Ciao, Anna!".`, `Allora: restituisce il Socio "Mario Rossi".` Può stare
in un elenco con altre voci di `Allora:`. Vale solo per un'azione con `Restituisce:` (ERR19).

**Tabella di calcolo.** Per i calcoli, un esempio può essere solo una tabella, senza `Dato:`
né `Quando:`: le colonne sono gli ingressi e l'ultima è il valore calcolato.

**Tabella di risultato.** Dopo `Allora:` una tabella è l'elenco atteso, per esempio il
risultato di un'interrogazione, nell'ordine dichiarato.

```markdown
### Multe
| Giorni di ritardo | Multa   |
|------------------:|--------:|
| 0                 | 0,00 €  |
| 1                 | 0,50 €  |
| 39                | 19,50 € |
| 40                | 20,00 € |
| 100               | 20,00 € |
```

**Tabella di casi.** Quando più esempi differiscono solo per alcuni valori si scrivono una
volta: `Dato:` e `Quando:` contengono segnaposto `<Nome della colonna>`, e la tabella che segue
ha una riga per caso; la colonna `Allora` dà l'esito. Ogni riga è un esempio a sé, con il suo
mondo chiuso.

```markdown
### Limite dei prestiti
Dato:
- un Socio "Anna Bianchi" attivo con <Prestiti attivi> Prestiti attivi non scaduti
- una Copia "C-002" disponibile
Quando: un Bibliotecario esegue Presta copia con Socio "Anna Bianchi" e Copia "C-002".

| Prestiti attivi | Allora |
|----------------:|--------|
| 4               | esiste un Prestito di "Anna Bianchi" per "C-002" |
| 5               | rifiutata con "Il socio ha raggiunto il limite di prestiti." |
```

Un segnaposto può stare anche in una cella `Allora` (`rifiutata con "… <Nome> …"`). Una cella
vuota toglie dal caso la parte della frase che contiene il segnaposto: per un ingresso,
l'ingresso non è dato.

**Riuso dello stato.** `Dato: come in "<nome di un altro esempio>".` riprende tutto lo stato di
quell'esempio; con `Dato: come in "<nome>", e inoltre:` seguito da un elenco lo si estende.
L'esempio citato sta nello stesso modulo; i nomi degli esempi sono unici nel modulo.

```markdown
### Rinnovo di un prestito scaduto
Dato: come in "Prestito normale", e inoltre:
- oggi è 2026-04-12
```

Negli esempi, il testo tra virgolette dopo un concetto (`un Socio "Mario Rossi"`) è
l'etichetta con cui l'esempio si riferisce a quell'elemento, confrontata con gli attributi
di `Identificato da:`.

**Mondo chiuso.** `Dato:` descrive tutto lo stato che conta per l'esempio: ciò che non è
indicato non esiste. `un Socio "Mario Rossi" attivo` significa anche che Mario Rossi non ha
prestiti e che non ci sono altri soci. Si può scrivere `nessun Libro` per renderlo esplicito.

### 9.2 Proprietà

Affermazioni che devono essere sempre vere **come conseguenza** delle regole.
A differenza dei vincoli, non vengono imposte: vengono **verificate** (con test generati,
ricerca di controesempi o dimostrazione).

```markdown
Proprietà:
- Una Copia non è mai in due Prestiti attivi.
- Il numero di Copie in prestito di un Libro è uguale al numero di Prestiti attivi su Copie di quel Libro.
```

Se una proprietà non segue dalle regole, il controllo lo segnala: o manca una regola,
o la proprietà è sbagliata.

## 10. Garanzie (qualità come significato)

Requisiti di qualità che fanno parte del significato del software, indipendenti dal contesto.
Quelle che valgono per tutto il programma stanno in `uc.md` (clausola `Garanzie:`, §11.1);
un modulo può avere garanzie proprie con una dichiarazione `# Garanzie`.

```markdown
# Garanzie

- Nessuna azione confermata va persa.
- Ogni azione sui Prestiti si registra con chi l'ha eseguita e quando.
- Nome, Cognome, Indirizzo email del Socio sono dati personali.
- Un Socio cancellato non è più riconoscibile nei dati, salvo i Prestiti degli ultimi 10 anni
  che restano senza dati personali.
```

Le garanzie dipendenti dalla scala (tempi di risposta con N utenti, disponibilità 99,9%)
stanno nel profilo.

## 11. Progetto, moduli, convenzioni

### 11.1 Il punto d'ingresso: `uc.md`

Ogni programma UC ha **un solo** punto d'ingresso, un file chiamato sempre `uc.md`, nella
cartella radice del programma. Il nome è fisso e in inglese, qualunque sia la lingua del
programma, come `package.json` o `go.mod`: chi apre la cartella sa subito che è un programma
UC, e gli strumenti ne trovano la radice risalendo le cartelle fino a `uc.md`.

`uc.md` è l'origine di tutto: dice **che cosa** è il software e **perché** esiste, e
**come leggere** il resto. Contiene, in quest'ordine:

| Parte | Forma | Contenuto |
|---|---|---|
| **Identità** | `# Programma: Nome`, la sintesi in una frase (descrizione) + clausole `Versione:`, `Versione UC:`, `Lingua:` | Chi è il programma |
| **Intento** | `## Intento`: prosa + clausola `Fuori perimetro:` | La radice dell'idea: quale problema risolve, per chi; che cosa non fa |
| **Lettura** | `## Lettura`: clausole `Moduli:`, `Layout noti:`, `Profili noti:` | I moduli nell'ordine di lettura, ciascuno con il suo file e una riga di spiegazione; i rimandi |
| **Regole di progetto** | `## Regole di progetto`: clausole `Convenzioni:`, `Garanzie:` | Ciò che vale in tutto il programma |

L'`uc.md` dell'esempio Biblioteca ([examples/library/uc.md](../examples/library/uc.md)):

```markdown
# Programma: Biblioteca

Una biblioteca presta libri ai propri soci e sa in ogni momento quali copie sono fuori, chi le ha
e quando devono rientrare.

Versione: 1.0
Versione UC: 0.1
Lingua: italiano

## Intento

Una biblioteca presta libri ai propri soci. Oggi tiene traccia dei prestiti su un registro:
non sa con certezza quali copie siano fuori, scopre i ritardi solo quando qualcuno li
cerca, e i soci dimenticano le scadenze.

Il software serve ai bibliotecari per sapere in ogni momento quali copie sono disponibili,
chi ha in prestito che cosa e da quando, e per applicare in modo uniforme le regole su
limiti, scadenze e multe. Ai soci serve per consultare il catalogo, vedere i propri prestiti
e ricevere un promemoria prima della scadenza.

Fuori perimetro:
- acquisto e catalogazione bibliografica dei libri (si registra solo ciò che serve al prestito)
- prestito tra biblioteche diverse
- pagamento delle multe (il software le calcola; l'incasso avviene al banco)
- prenotazione delle copie
- gestione degli account del personale e modo di accedere al sistema (dipendono dal profilo)

## Lettura

I moduli sono nell'ordine in cui conviene leggerli. Layout e profili non fanno parte del
programma: descrivono l'aspetto e i contesti d'uso.

Moduli:
1. Soci (members.uc.md): chi usa la biblioteca, i soci e il personale.
2. Catalogo (catalog.uc.md): i libri e le loro copie fisiche, con lo stato di ogni copia.
3. Prestiti (loans.uc.md): prestiti, restituzioni, multe, promemoria. È il cuore del programma.
4. Sistemi esterni (external.uc.md): la posta elettronica.
5. Interazione (interaction.uc.md): le schermate di bibliotecari e soci.
6. Funzionalità (features.uc.md): che cosa fa il sistema e che cosa ne ottiene chi lo usa.

Catalogo usa Soci; Prestiti usa Soci, Catalogo e Sistemi esterni;
Interazione usa tutti i precedenti; Funzionalità usa Soci, Catalogo e Prestiti.

Layout noti:
- layouts/classic: sobrio, denso al banco, arioso per i soci; si adatta al telefono

Profili noti:
- profiles/neighborhood.profile.uc.md: una biblioteca di quartiere, costo minimo
- profiles/national-network.profile.uc.md: la rete nazionale delle biblioteche, alta affidabilità

## Regole di progetto

Convenzioni:
- Fuso orario: Europe/Rome
- Valuta: euro
- Arrotondamento importi: al centesimo, metà per eccesso
- Calendario: giorni di calendario
- Testi senza lunghezza dichiarata: al più 200 caratteri
- Confronto testi: senza distinguere maiuscole e minuscole; spazi iniziali e finali ignorati
- Azioni non eseguibili nelle schermate: mostrate come non disponibili
- Uscita con modifiche non salvate: si chiede conferma prima di perderle

Garanzie:
- Nessuna azione confermata va persa.
- Ogni azione su Prestiti e Copie si registra con chi l'ha eseguita e quando.
- Nome, Cognome, Indirizzo email e Telefono del Socio sono dati personali.
```

Regole:

- **La sintesi**, sotto `# Programma:`, dice in una frase che cosa è il software; l'Intento dice
  perché esiste. È una descrizione: non normativa, e facoltativa.
- **L'intento è descrizione**, quindi non normativo: orienta chi legge e aiuta l'AI a
  capire il contesto, ma non determina il comportamento. Fa eccezione `Fuori perimetro:`,
  che è normativo: la realizzazione non deve aggiungere ciò che vi è elencato.
- **`Moduli:` è l'elenco completo**: un file `.uc.md` nella cartella del programma che non
  è citato in `uc.md` (come modulo, layout o profilo, o dentro un layout) è un errore
  (ERR13), e così un modulo elencato senza file.
- **Layout e profili si citano solo come indicazione di lettura**: sono loro a riferirsi
  al programma (`Programma:`, con il solo nome: la versione la fissa la release), non il
  contrario. Aggiungere un layout o un profilo non cambia
  il programma, anche se `uc.md` viene aggiornato per citarlo.
- **Nomi di file e cartelle in inglese**, qualunque sia la `Lingua:` del programma: il testo
  è nella lingua di chi genera e mantiene il progetto, i nomi (`catalog.uc.md`,
  `layouts/classic/`) no.
- `uc.md` non sostituisce `README.md`: il README resta la pagina del repository e, nei
  progetti nati in UC, può limitarsi a rimandare a `uc.md`.

Le **convenzioni** sono le risposte, date una volta per tutte, alle domande che altrimenti
l'AI dovrebbe fare decine di volte. Il linguaggio prevede un elenco di convenzioni
obbligatorie senza le quali il programma è incompleto (ERR12). Elenco iniziale:

| Convenzione | Obbligatoria se |
|---|---|
| Fuso orario | sempre |
| Calendario | il programma usa durate in giorni |
| Valuta, Arrotondamento importi | il programma usa importi |
| Testi senza lunghezza dichiarata | sempre |
| Confronto testi | sempre |
| Azioni non eseguibili nelle schermate | il programma ha schermate |
| Lingue dell'interfaccia | i testi si mostrano in più lingue |
| Uscita con modifiche non salvate | il programma ha schermate che modificano dati |

Significato fissato dal linguaggio:

- **Fuso orario**: un `momento` è un istante; si inserisce e si mostra nel fuso di progetto.
- **Uscita con modifiche non salvate**: sono "modifiche non salvate" i dati inseriti in una
  schermata e non ancora inviati con un'azione.

Convenzioni facoltative, che si dichiarano solo se servono:

| Convenzione | Dice |
|---|---|
| Comandi sempre disponibili | i comandi e i passaggi raggiungibili da ogni schermata (con eventuali eccezioni), e che cosa si vede sempre; valgono come voci di `Permette:` e `Mostra:` di ogni schermata, anche per WRN08 |

### 11.2 Moduli

```markdown
# Modulo: Prestiti

Usa: Catalogo, Soci.
```

Un modulo vede solo i termini dei moduli che usa. Due moduli possono avere termini con lo
stesso nome; in caso di conflitto si qualifica: `Copia (Catalogo)`.

- Un modulo senza `Usa:` non dipende da nessun altro.
- Le dipendenze non possono formare cicli (ERR14): se due moduli hanno bisogno l'uno
  dell'altro, la regola che li lega va nel modulo di livello più alto (vedi i vincoli, §5),
  oppure i due moduli vanno uniti.
- Gli attori stanno di solito nel modulo più basso che li riguarda, perché tutti i moduli
  con azioni li usano.

**Come dividere in moduli.** Due criteri, combinabili:

- **per area del dominio** (Soci, Catalogo, Prestiti): ogni file contiene concetti, regole,
  azioni ed esempi di un'area; è il modo più leggibile per un esperto di dominio ed è
  quello consigliato;
- **per tipo**, solo per le parti trasversali: i sistemi esterni usati da più aree, le
  schermate, che attraversano tutte le aree, e le funzionalità (§11.4) stanno bene in moduli
  propri (`Sistemi esterni`, `Interazione`, `Funzionalità`).

### 11.3 Lingua

Le parole chiave sono localizzabili (`Ha:` / `Has:`, `Quando:` / `When:` …), come in
Gherkin. La lingua di un programma è dichiarata nel progetto, e il programma è scritto tutto
in quella lingua: parole chiave e termini. Ogni parola chiave corrisponde a un identificatore
in inglese dell'[Ontologia](07-ontology.md) attraverso il lessico della lingua; i termini di
dominio non si traducono mai. Due programmi in lingue
diverse sono equivalenti se hanno la stessa interpretazione canonica.

### 11.4 Funzionalità e compiti

I moduli dicono dove una cosa è scritta. Per capire **che cosa fa il sistema**, e dove
intervenire, il programma può dichiarare due livelli di lettura, da non confondere:

- la **Funzionalità** dice che cosa fa il sistema: "Controllo delle scadenze";
- il **Compito** dice che cosa ottiene un attore: "Restituire in tempo".

Un compito può attraversare più funzionalità, e una funzionalità può servire a più compiti.
Stanno insieme in un modulo proprio, `features.uc.md`, che usa i moduli di ciò che cita.
Non hanno valore sul comportamento (§1.2).

```markdown
# Funzionalità: Controllo delle scadenze

Il sistema ricorda ai soci la scadenza tre giorni prima, mostra a ciascuno i propri prestiti e
ai bibliotecari quelli in ritardo.

Consulta: Prestiti scaduti, I miei prestiti.
Reazioni: Promemoria di scadenza.

# Compito: Restituire in tempo

Per: un Socio.
Risultato: sa che cosa deve riportare ed entro quando, senza doverselo ricordare da sé.
Consulta: I miei prestiti.
Reazioni: Promemoria di scadenza.
```

Clausole di una Funzionalità, tutte facoltative, ma almeno una ci deve essere (ERR20):

| Clausola | Contenuto | Quante volte |
|---|---|---|
| `Consulta:` | interrogazioni | la stessa può stare in più funzionalità |
| `Azioni:` | azioni | ognuna in **una sola** funzionalità (ERR21): è la risposta a "dove intervengo?" |
| `Reazioni:` | le reazioni che nessuna azione provoca, per esempio a orario | come le azioni |
| `Servizi:` | Servizi esposti | come le azioni |

Clausole di un Compito:

| Clausola | Contenuto |
|---|---|
| `Per:` | l'attore che lo svolge: uno solo |
| `Risultato:` | che cosa è vero per lui quando ha finito |
| `Consulta:`, `Azioni:` | le interrogazioni e le azioni che gli servono |
| `Reazioni:` | quelle che fanno una parte del lavoro al posto suo |

`Per:` e `Risultato:` sono obbligatorie, e così almeno una delle altre (ERR20).

Regole:

- **Si citano dichiarazioni, per nome**, nella forma dichiarata e separate da virgole; un nome
  che non esiste è un errore (ERR10).
- **Un compito non nomina schermate**: le schermate cambiano, il risultato che l'attore vuole
  resta. Il cammino nelle schermate si ricava dal programma.
- **Il `Risultato:` si scrive in modo discorsivo**, dal punto di vista dell'attore: non vi si
  applicano le regole contro l'ambiguità ERR01, ERR03 e ERR07.
- **I nomi di funzionalità e compiti sono titoli**, non termini: nessun'altra parte del programma
  li cita.
- **Se il programma dichiara almeno una Funzionalità**, un'azione, un'interrogazione, un servizio
  esposto o una reazione che non sta in nessuna è un avviso (WRN12). Una reazione provocata da
  un'azione sta già nella funzionalità di quell'azione. Per i Compiti non c'è un avviso uguale:
  nelle gestioni semplici il compito ripeterebbe soltanto l'azione.
- **Un programma che non ne dichiara è valido**: per i più piccoli basta l'elenco delle azioni.

**Ciò che il programma dice già non si scrive**, perché le due versioni potrebbero divergere: gli
attori di una funzionalità (`Chi:` di ciò che cita), le informazioni che le servono e quelle che
cambia, le reazioni provocate dalle sue azioni, le funzionalità che un compito attraversa.

## 12. Regole contro l'ambiguità

Il controllo del programma tratta come **errori**:

| Codice | Regola |
|---|---|
| ERR01 | **Niente pronomi**: non si scrive "esso", "lo", "suo"; si ripete il termine. |
| ERR02 | **Un termine per concetto**: niente sinonimi; gli alias si dichiarano (`detto anche`). |
| ERR03 | **Intervalli espliciti**: `tra X e Y` richiede `(inclusi)` o `(esclusi)`. |
| ERR04 | **Un quantificatore per frase**, oppure annidamento esplicito con un elenco. |
| ERR05 | **`e` e `o` nella stessa frase** richiedono un elenco o parentesi. `o` è sempre inclusivo; l'esclusivo è `uno solo tra`. |
| ERR06 | **Unità sempre dichiarate**: ogni importo ha una valuta, ogni quantità un'unità, ogni orario un fuso (o quello di progetto). |
| ERR07 | **Niente parole vaghe** nel programma: "spesso", "rapidamente", "circa", "molti", "di solito", "se possibile", "eventualmente". |
| ERR08 | **Ordinamento dichiarato** per ogni elenco restituito. |
| ERR09 | **Riferimenti risolvibili**: ogni `il X` deve indicare un solo elemento nel contesto. |
| ERR10 | **Termine non definito**: ogni parola con iniziale maiuscola a metà frase deve essere un termine; ogni segnaposto `{…}` deve nominare termini. |
| ERR11 | **Clausola senza etichetta nota**. |
| ERR12 | **Convenzione obbligatoria mancante**. |
| ERR13 | **File non citato in `uc.md`**, o modulo elencato senza file. |
| ERR14 | **Dipendenze circolari** tra moduli. |
| ERR15 | **Tabella di casi incoerente**: un segnaposto senza colonna, una colonna non usata, o manca la colonna `Allora`. |
| ERR16 | **Esempio citato non trovato**: `come in "…"` che non trova un esempio del modulo, o che lo trova per più nomi uguali o in un ciclo. |
| ERR17 | **Attore usato come dato** senza un concetto: l'attributo o l'ingresso nomina un attore che non ha `È:`. |
| ERR18 | **Nomi troppo simili**: due nomi che differiscono solo per la desinenza senza essere l'uno il plurale dell'altro (`Saluta` e `Saluto`) sarebbero lo stesso termine. |
| ERR19 | **Azione senza effetti né risultato**, o esempio che verifica un risultato (`restituisce …`) di un'azione senza `Restituisce:`. |
| ERR20 | **Funzionalità o Compito incompleto**: una Funzionalità che non cita niente; un Compito senza `Per:` (un solo attore) o `Risultato:`, o che non cita niente. |
| ERR21 | **In più Funzionalità**: un'azione, una reazione o un servizio esposto citato da più di una. |

E come **avvisi**:

| Codice | Regola |
|---|---|
| WRN01 | Azione senza esempi. |
| WRN02 | Precondizione o vincolo senza messaggio di rifiuto. |
| WRN03 | Stato irraggiungibile o stato da cui non si esce senza essere finale. |
| WRN04 | Concetto che nessuna azione crea (salvo che sia custodito da un sistema esterno). |
| WRN05 | Proprietà non dimostrata e non coperta da esempi. |
| WRN06 | Descrizione in prosa che sembra contenere una regola (verbi come "deve", "non può"). |
| WRN07 | Valore `assegnato dal sistema` senza regola di assegnazione (o senza attesa, se il concetto è custodito da un sistema esterno). |
| WRN08 | Attore senza schermata iniziale, o schermata non raggiungibile. |
| WRN09 | Schermata che non ricade in nessuna Finestra di un layout. |
| WRN10 | Rifiuto che nessun esempio mostra: il messaggio di una precondizione o di un ingresso dell'azione non compare in nessun `rifiutata con "…"` dei suoi esempi. |
| WRN11 | Schermata che mostra il risultato di un'azione che non permette. |
| WRN12 | Azione, interrogazione, reazione che nessuna azione provoca o servizio esposto che non sta in nessuna Funzionalità, se il programma ne dichiara. |

## 13. Profilo di realizzazione

Il profilo ha la stessa forma testuale, ma **non** fa parte del programma: descrive il
contesto d'uso. Qui le stime ("circa") sono ammesse.

```markdown
# Profilo: Biblioteca di quartiere

Programma: Biblioteca.

Utenti:
- 2 Bibliotecari, da un PC al banco, in orario di apertura
- circa 400 Soci, quasi sempre da telefono

Dati: circa 8.000 Libri, 20.000 Prestiti l'anno.

Dove gira: in cloud, senza server da gestire.

Vincoli:
- costo mensile il più basso possibile
- manutenzione da parte di un volontario senza competenze tecniche specifiche

Collegamenti:
- Posta: la casella email della biblioteca

Priorità: costo, poi semplicità, poi prestazioni.
```

Clausole del profilo (iniziali): `Programma:`, `Utenti:`, `Dati:`, `Dove gira:`,
`Dispositivi:`, `Disponibilità:`, `Tempi di risposta:`, `Vincoli:`, `Tecnologie imposte:`,
`Collegamenti:`, `Norme:`, `Priorità:`, `Team di manutenzione:`.

## 14. Forma canonica (abbozzo)

Ogni frase normativa si traduce in una struttura indipendente dalla lingua. Esempio:

```
Frase:   "Un Socio non può avere più di 5 Prestiti attivi."
Canonica:
  vincolo:
    per_ogni: Socio s
    vale: count(Prestito p | p.Socio = s and attivo(p)) <= 5
```

La forma canonica è fatta di istanze delle classi dell'[Ontologia](07-ontology.md), con gli
identificatori in inglese e i termini di dominio come sono scritti nel programma.
È l'oggetto del file `uc.lock`, insieme alle convenzioni applicate e
alle risposte date alle lacune. Il suo formato è da definire
(vedi [Idee, dubbi, proposte](04-ideas-doubts-proposals.md)).
