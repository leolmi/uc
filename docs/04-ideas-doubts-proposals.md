# Idee, dubbi, proposte

Raccolta aperta. Ogni voce ha un identificativo stabile per poterla citare nelle discussioni.
Formato: **questione**, opzioni, proposta attuale (se c'è), stato.

Stati: `idea` (spunto non ancora valutato), `aperta`, `proposta` (c'è un'ipotesi da
validare), `decisa`.

---

## A. Fondamenta

### A1 — Quanto formale dev'essere la grammatica? · `aperta`
Il dilemma centrale di UC. Una grammatica chiusa (ogni frase segue uno schema) è
interpretabile in modo deterministico ma rischia di diventare COBOL: verbosa e rigida.
Una grammatica aperta (linguaggio naturale con poche regole) è piacevole ma ambigua.

Opzioni:
1. **Grammatica chiusa** per tutto: parser deterministico, nessuna AI per capire il programma.
2. **Struttura chiusa, frasi semi-aperte**: dichiarazioni, clausole ed elenchi sono rigidi;
   le singole frasi sono libere entro le regole anti-ambiguità, interpretate dall'AI e
   **confermate** tramite parafrasi canonica.
3. **Tutto aperto** con un'AI che chiede chiarimenti.

Proposta: **opzione 2**. La struttura si analizza senza AI (strumenti semplici, veloci,
affidabili); le frasi le interpreta l'AI, ma l'interpretazione è resa esplicita e congelata
in `uc.lock`. Col tempo, le forme di frase più frequenti possono diventare schemi chiusi.

### A2 — L'AI è non deterministica: come garantire "esattamente lo stesso software"? · `proposta`
Due generazioni dallo stesso programma possono produrre codice diverso.

Proposta: la garanzia non sta nel codice ma in tre cose:
- l'**interpretazione congelata** (`uc.lock`): il significato non cambia tra una generazione
  e l'altra;
- gli **esempi** e le **proprietà**: ogni realizzazione deve superarli;
- i **livelli di equivalenza** dichiarati (E1–E5, vedi [Architettura](02-architecture.md)).

Conseguenza: un programma con pochi esempi garantisce poco. Serve una misura di
**copertura del significato** (quante regole, rami, stati sono toccati da almeno un esempio).

### A3 — Che cosa resta fuori dal programma? · `aperta`
Il confine tra "cosa" (programma) e "come" (profilo/realizzazione) non è sempre netto.
Casi grigi:
- **tempi di risposta**: "il calcolo del preventivo deve essere istantaneo" è un requisito
  di dominio o di contesto?
- **aspetto grafico**: risolto da C10: marchio, colori e disposizione stanno nei layout del
  progetto, fuori dal programma;
- **lingue dell'interfaccia**: proposta, una convenzione di progetto (`Lingue
  dell'interfaccia:`, [Linguaggio §11.1](03-language.md)), perché i testi dei messaggi
  fanno parte del programma;
- **offline**: "il bibliotecario deve poter prestare anche senza rete" cambia il significato
  (vedi C4).

Criterio proposto: sta nel programma ciò che **resterebbe vero in qualunque contesto d'uso**.
Se una frase è vera solo per un certo cliente, una certa scala o un certo luogo, va nel profilo.

### A4 — UC descrive un sistema o un'intera organizzazione? · `aperta`
Un programma UC può descrivere anche processi in cui il software è solo una parte
(passi manuali, approvazioni su carta). Utile per il contesto, ma rischia di confondere
ciò che il software deve fare. Possibile soluzione: marcare le azioni `fuori dal sistema`.

### A5 — Nome del linguaggio · `aperta`
"Uman-Code" (UC). Varianti: "Human-Code" (più internazionale), "UmanCode".
Da decidere prima di qualunque pubblicazione.

---

## B. Linguaggio

### B1 — Riconoscimento dei termini: maiuscola o marcatura esplicita? · `proposta`
La regola "iniziale maiuscola = termine" funziona a metà frase ma è ambigua a inizio
frase ("Socio" all'inizio di una frase è il termine o solo la maiuscola grammaticale?).
Opzioni: maiuscola + vocabolario (il controllo conosce i termini); marcatura esplicita
(`[Socio]`, `*Socio*`); entrambe, con la marcatura usata solo in caso di conflitto.
Proposta: maiuscola + vocabolario; marcatura solo quando serve.

### B2 — Lingua naturale: una o tante? · `proposta`
Parole chiave localizzate (come Gherkin) e forma canonica unica.
Dubbi: le regole grammaticali (articoli, genere, plurali) cambiano tra lingue; il controllo
deterministico va scritto per ogni lingua. Iniziare con **italiano e inglese**.
Idea: un programma scritto in italiano può essere **tradotto automaticamente** in inglese
verificando che la forma canonica non cambi.

### B3 — Morfologia italiana · `aperta`
Articoli (il/lo/la/l'/i/gli/le), plurali irregolari, preposizioni articolate
("del", "dello", "della"), concordanze di genere negli aggettivi di stato
("disponibile" vs "dismessa"). Va deciso quanto il controllo deterministico debba capire
e quanto delegare all'AI. Proposta minima: dichiarare il genere dei concetti
(`# Concetto: Copia (femminile, plurale: Copie)`) solo se il controllo ne ha bisogno.

### B4 — Formule: linguaggio naturale o notazione matematica? · `proposta`
`Il Totale è la somma degli Importi delle Righe` vs `Totale = Σ Righe.Importo`.
Proposta: linguaggio naturale come forma principale, simboli `+ − × ÷ =` ammessi per
le formule semplici. Niente sommatorie o notazioni avanzate (illeggibili per i non tecnici).

### B5 — Ereditarietà sì o no? · `aperta`
`È un:` è comoda ma porta i problemi noti (gerarchie profonde, override).
Alternative: solo **ruoli** ("un Socio può essere anche Studente"), composizione.
Proposta: ammettere `È un:` a un solo livello nella 0.1; valutare con esempi reali.

### B6 — Elenchi, insiemi, ordinamento · `proposta`
`zero o più Copie` è un insieme (senza ordine) o un elenco (ordinato)?
Proposta: per default è un **insieme**; si scrive `un elenco ordinato di` quando l'ordine
conta (es. le tappe di un percorso). Ogni interrogazione dichiara il proprio ordinamento (ERR08).

### B7 — Testi: lunghezza, confronto, normalizzazione · `aperta`
"Mario" e "mario" sono uguali? E "Müller" e "Mueller"? Gli spazi in fondo contano?
Il confronto dei testi è una fonte classica di differenze tra stack.
Proposta: convenzioni di progetto obbligatorie (`Confronto testi: senza distinguere
maiuscole, spazi esterni ignorati`), sovrascrivibili per singolo attributo.

### B8 — Numeri e arrotondamenti · `proposta`
Altra fonte classica di differenze: virgola mobile, arrotondamenti bancari, divisioni.
Proposta: nessun tipo "numero" generico; `numero decimale` richiede la precisione;
ogni progetto dichiara il metodo di arrotondamento; i calcoli intermedi sono **esatti**
(la realizzazione deve usare aritmetica decimale) e si arrotonda solo dove dichiarato.

### B9 — Tempo · `proposta`
Fusi orari, ora legale, "fra 30 giorni" (calendario o lavorativi?), "fine mese",
"ogni giorno alle 02:30" nel giorno del cambio d'ora.
Proposta: fuso di progetto obbligatorio; `giorni` = di calendario; `giorni lavorativi`
richiede un Calendario dichiarato; le pianificazioni nel giorno del cambio d'ora seguono
una convenzione fissata dal linguaggio (da scrivere).

### B10 — Identità e "assegnato dal sistema" · `aperta`
Gli identificativi tecnici non devono comparire nel programma, ma spesso gli utenti vedono
numeri di pratica, codici, protocolli. Proposta: compaiono solo se **visibili agli utenti**,
con un formato dichiarato. Dubbio: la sequenza deve essere senza buchi? (Requisito tipico
per le fatture, costoso in un sistema distribuito: deve essere dichiarato esplicitamente.)

### B11 — Concorrenza · `aperta`
Due bibliotecari prestano la stessa copia nello stesso istante. Le regole (Copia
disponibile) lo vietano già: la semantica dell'azione atomica basta? E per le prenotazioni
di posti, le aste, i contatori?
Proposta: il linguaggio garantisce che ogni azione veda uno stato coerente e che i vincoli
valgano sempre (**serializzabilità** come semantica di riferimento). Il profilo può
chiedere di rilassarla solo con una dichiarazione esplicita nel programma (vedi C4).

### B12 — Cancellazione · `aperta`
"Si elimina un X" significa sparire o essere archiviato? Che ne è delle relazioni
(i Prestiti di un Socio eliminato)? Proposta: `si elimina` vieta l'eliminazione se ci sono
elementi che lo referenziano, salvo regole esplicite (`con tutti i suoi…`, `restano senza…`).
La conservazione per obbligo di legge va nelle Garanzie.

### B13 — Errori imprevisti · `proposta`
Il programma descrive rifiuti previsti; i guasti tecnici (rete, disco) non sono suoi.
Proposta: il programma dichiara solo **che cosa si garantisce** (nessuna perdita, nessuna
doppia esecuzione); come si ottiene è realizzazione. Ogni azione è, per default,
**idempotente rispetto ai tentativi ripetuti** dello stesso attore (da valutare: costoso?).

### B14 — Dati iniziali e configurazione · `aperta`
Valori come "5 prestiti al massimo" o "0,50 € al giorno" sono regole fisse o parametri
modificabili da un amministratore? Proposta: `Parametro: Limite prestiti = 5,
modificabile da un Amministratore`. I dati iniziali (tabelle di riferimento, utenti iniziali)
in file dedicati.

### B15 — Forma del file: `.uc.md` o `.uc`? · `proposta`
`.uc.md` si vede bene ovunque (GitHub, editor) ma eredita le ambiguità del Markdown
(diversi dialetti, indentazione). `.uc` è più pulito ma richiede strumenti.
Proposta: `.uc.md` con un sottoinsieme rigoroso di Markdown (CommonMark), definito nella
specifica.

### B16 — Riferimenti agli esempi · `aperta`
Negli esempi, `un Socio "Mario Rossi"` usa l'etichetta per identificare l'elemento.
Funziona se `Identificato da:` è chiaro; se due attributi compongono l'etichetta, come si
separano? Proposta alternativa: dichiarazione esplicita a tabella dei dati dell'esempio.

### B17 — Storico delle versioni · `decisa`
Molti gestionali conservano ogni versione di un elemento: la riga originale, le modifiche
successive come nuove righe collegate all'originale, un indicatore di versione attiva, chi ha
modificato, quando e perché. Agli utenti è visibile (schermate di storico, motivo obbligatorio
della modifica). UC 0.1 non ha un costrutto per dirlo.
Opzioni:
1. una clausola del concetto: `Storico: si conserva ogni versione, con chi, quando e il Motivo
   della modifica`, che rende disponibili espressioni come "la versione del Y in vigore il …";
2. un concetto esplicito `Versione di Y`, con le azioni che ne creano una nuova;
3. una garanzia di progetto, se lo storico non è mai mostrato.
Decisa (2026-12-09, primo caso reale): opzione 1, clausola `Storico:` (`03-language.md` §4.6).

### B18 — Concetti custoditi da un sistema esterno · `decisa`
Un programma può mostrare e modificare elementi che **non conserva lui**: li custodisce un
sistema esterno, che ne applica anche le regole (caso tipico: un'interfaccia sopra un servizio
di un altro gruppo, o la prima fase di un'estrazione che si limita al frontend). UC 0.1 sa
dire che un sistema esterno "sa fare" qualcosa, ma non che un concetto è suo.
Proposta: una clausola del concetto, `Custodito da: <Sistema esterno>`. Significato:
- gli attributi e le regole scritti nel concetto sono **quelli che il programma conosce e
  controlla** (per esempio prima di inviare); il sistema esterno può averne altri;
- ogni azione che crea, modifica o elimina il concetto si compie **tramite** il sistema
  esterno, con i suoi esiti (`Effetto: si chiede a <Sistema> di …`); se il sistema rifiuta,
  l'azione non ha effetto e l'utente vede il motivo restituito;
- le regole che il programma conosce ma che decide solo il sistema esterno si scrivono come
  **attese** (`Si attende che …`), non come vincoli: un rifiuto del sistema esterno è un esito,
  non una violazione del programma.
Decisa (2026-12-09, primo caso reale): `03-language.md` §8.1 e §5 (attese).

### B19 — Un perimetro che cresce · `aperta`
Un programma estratto per fasi parte con un perimetro piccolo (solo l'interfaccia, con il resto
come sistema esterno) e poi lo allarga. Il passaggio dovrebbe consistere nel **togliere**
`Custodito da:` da un concetto e nel trasformare gli effetti "si chiede a … di" in effetti
diretti, aggiungendo le regole che prima erano solo attese. Domande:
- le schermate e i percorsi restano invariati? (dovrebbero, se descrivono il cosa);
- il contratto del sistema esterno diventa un **Servizio esposto** vincolato, se altri lo usano?
- come si verifica che il programma allargato si comporti come prima per l'utente?
  (gli esempi della fase precedente devono restare validi).

---

### B20 — Ontologia esplicita e lingue · `decisa`
La struttura del linguaggio è fissata in [Ontologia](07-ontology.md). Tre livelli di nome:
identificatori dell'ontologia in inglese (forma canonica, strumenti, diagnostica), parole
chiave nella lingua del programma tramite un lessico, termini di dominio mai tradotti. Un
programma è scritto in una sola lingua; la mescolanza resta confinata alla forma canonica,
dove la leggono gli strumenti.

### B21 — Compiti degli utenti e invecchiamento delle schermate · `aperta`
**Adottata in parte** (2026-12-25): la dichiarazione `# Compito:` con `Per:`, `Risultato:`,
`Consulta:`, `Azioni:` e `Reazioni:` è nel [Linguaggio §11.4](03-language.md), insieme alle
Funzionalità (B22). Restano aperti, perché mai provati: `Dipendenze:` nel compito, `Compiti:` nel
profilo, il segnale di invecchiamento.

Le schermate e i percorsi invecchiano prima delle regole: si dividono, si spostano parti in
finestre dedicate, si nascondono controlli che affollano. Di solito il compito dell'utente, in
grande, resta lo stesso; cambiano i **sottocompiti**, che si complicano e si ridistribuiscono
quando aumentano le variabili, cambiano le correlazioni o entrano in gioco altri servizi.
Oggi una Schermata dice che cosa mostra e permette, non a quale compito serve; `Percorso`
(§7.7 di [Linguaggio](03-language.md)) descrive solo le sequenze guidate. Manca quindi un
criterio scritto per dire che una schermata è diventata scomoda.

Tre livelli, dal più stabile al più mutevole:
1. **Compito**: il risultato che l'utente vuole. Si scrive nel programma.
2. **Sottocompiti**: che cosa l'utente deve sapere, decidere o fornire, e che cosa dipende da
   che cosa. Si ricavano in gran parte da `Richiede:`, `Quando:` e dai Sistemi esterni; si
   scrivono solo le dipendenze che non si deducono.
3. **Distribuzione**: in quali schermate, passi e finestre stanno. Sono le Schermate e i
   Percorsi del programma e le Finestre del layout.

Proposta: una dichiarazione `# Compito:`, che **non nomina schermate** e perciò sopravvive
alle loro revisioni. È **divisa in due** (deciso dall'autore, 2026-12-24), secondo il criterio
di A3: nel programma ciò che vale ovunque, nel profilo quanto spesso e in che condizioni il
compito si svolge, che cambia da un cliente all'altro. Sintassi da validare, sull'esempio
Biblioteca. Nel programma:

```markdown
# Compito: Prestare una copia

Per: un Bibliotecario.
Risultato: il Socio esce con la Copia e il Prestito è registrato.
Azioni: Presta copia.
Dipendenze:
- la Copia si sceglie dopo aver visto se il Socio può prendere in prestito
```

Un compito può non avere azioni: chi vuole solo sapere qualcosa cita le interrogazioni con
`Consulta:` (emerso da carpool, "Sapere come viaggia mio figlio"). `Azioni:` e `Consulta:` sono
entrambe facoltative, ma ne serve almeno una. Il rapporto con le Funzionalità è in B22.

Nel profilo "Rete nazionale delle biblioteche":

```markdown
Compiti:
- Prestare una copia: molte volte al giorno, al banco, con il Socio davanti e altri in attesa
```

Nel profilo "Biblioteca di quartiere" la stessa voce può dire `poche decine di volte al giorno,
al banco, di rado con altri in attesa`: stesso compito, stesse schermate, comodità diversa.

Dal programma gli strumenti ricaverebbero:
- **i sottocompiti**: due decisioni (quale Socio, quale Copia) e che cosa serve sapere per non
  farsi rifiutare: lo Stato del Socio, i suoi Prestiti scaduti e quanti ne ha attivi, lo Stato
  della Copia;
- **il cammino nelle schermate** (di Biblioteca 1.0): Banco → Elenco soci → Scheda socio → Presta copia,
  cioè due passaggi di schermata prima dell'azione. La Scheda socio mostra tutto ciò che serve
  sul Socio; lo Stato della Copia non si vede in nessun punto del cammino;
- **il segnale di invecchiamento**, dalla differenza fra due versioni. Se Presta copia
  chiedesse anche una Sede di riconsegna e una verifica a un Sistema esterno: "Prestare
  una copia passa da 2 a 3 decisioni e attende un sistema esterno; le sue schermate non sono
  cambiate: da rivedere".

Dal profilo viene il **peso**: lo stesso segnale conta di più per un compito ripetuto molte
volte al giorno con altri in attesa che per uno annuale. Un compito che il profilo non cita ha
peso normale. Il profilo pesa i compiti, non ne aggiunge e non ne cambia il risultato.

Il segnale non dice se un'interfaccia è comoda né come rifarla: indica dove riguardare. La
comodità si scopre con l'uso, e il motivo di una revisione andrebbe conservato ("divisa perché
al banco si sbagliava pulsante").

Domande:
- se due profili chiedono distribuzioni diverse, basta un layout diverso? Il layout dispone ciò
  che una Schermata contiene, ma non può dividere o unire Schermate, che stanno nel programma;
- frequenza e condizioni d'uso, nel profilo, sono testo libero o un vocabolario chiuso, usabile dai controlli?
- il segnale scatta a ogni aumento o oltre una soglia? Come si dice "rivista, va bene così"?
- dove si conserva il motivo di una revisione: in una nota del programma o nel `change.md`
  della release?
- un'azione permessa da una schermata ma che non serve a nessun Compito merita un avviso? **No**
  (deciso dall'autore, 2026-12-25): nelle gestioni semplici il compito ripeterebbe l'azione. La
  copertura la controllano le Funzionalità (WRN12);
- nell'estrazione, i Compiti si possono dedurre dal codice o si chiedono agli utenti?

Collegato: il mockup generato dal programma (`TODO.md`), su cui provare i Compiti prima di
realizzare, e la Simulazione (sezione E).

### B22 — Funzionalità: che cosa fa il sistema · `decisa`
Adottata il 2026-12-25: [Linguaggio §11.4](03-language.md), [Ontologia §3](07-ontology.md).

Chi apre un programma UC trova l'intento, i moduli e poi subito azioni e concetti. Manca il
livello di mezzo: l'elenco di ciò che il sistema fa, da cui scendere ai dettagli e capire dove
intervenire. Il prototipo della mappa (`uc map`, su `examples/carpool/`) ha mostrato che servono
due livelli diversi, da non confondere:
- la **Funzionalità** dice che cosa fa il sistema: "Sottoscrizione dei guidatori";
- il **Compito** (B21) dice che cosa ottiene un attore: "Trovare un passaggio per mio figlio".

Un compito può attraversare più funzionalità, e una funzionalità può servire a più compiti.

Alternative scartate:
- *il Modulo è la funzionalità*: il modulo dice dove una cosa è scritta, e segue il dominio. In
  carpool il modulo Viaggi, da solo, contiene quattro funzionalità su sei;
- *si ricavano dalle azioni*: gli strumenti sanno raggruppare le azioni che toccano gli stessi
  concetti, ma non dare al gruppo un nome e un senso.

Proposta: tre cose da scrivere, il resto si ricava.

**1. La sintesi**: il paragrafo di descrizione sotto `# Programma:`, una frase. Non serve un
costrutto nuovo: ogni dichiarazione può già avere una descrizione. L'Intento resta il perché.

```markdown
# Programma: Passaggi

Un gruppo di famiglie organizza da sé, settimana per settimana, i passaggi in auto dei figli
agli allenamenti.

Versione: 0.2
```

**2. Le funzionalità**: una dichiarazione `# Funzionalità:`, in un modulo proprio
(`features.uc.md`) che usa tutti gli altri, come Interazione.

```markdown
# Funzionalità: Sottoscrizione dei guidatori

Un genitore si offre di guidare in una corsa e dice quanti figli può portare. Può correggere i
posti o ritirarsi.

Azioni: Offri auto, Cambia posti, Ritira auto.

# Funzionalità: Orari del giro e alternanza dei guidatori

Chi guida fissa a che ora passa da ciascun figlio. Il conteggio delle corse guidate da ogni
famiglia aiuta ad alternarsi, senza assegnare i turni.

Consulta: Turni.
Azioni: Fissa orario.
```

| Clausola | Contenuto | Quante volte |
|---|---|---|
| `Consulta:` | interrogazioni | una stessa interrogazione può stare in più funzionalità |
| `Azioni:` | azioni | ogni azione sta in **una sola** funzionalità: è la risposta a "dove intervengo?" |
| `Reazioni:` | solo quelle che nessuna azione provoca, per esempio a orario | come le azioni |
| `Servizi:` | Servizi esposti ad altri sistemi (emerso da Biblioteca) | come le azioni |

Sono tutte facoltative, ma ne serve almeno una: in Biblioteca "Consultazione del catalogo" e
"Controllo delle scadenze" non hanno azioni.

**3. I compiti**: la dichiarazione di B21, con in più `Consulta:` e `Reazioni:` (quelle che fanno
una parte del lavoro al posto dell'attore). Stanno nello stesso modulo.

**Che cosa non si scrive**, perché il programma lo dice già:

| Si ricava | Da |
|---|---|
| gli attori di una funzionalità | `Chi:` delle sue azioni e interrogazioni |
| gli ingressi: le informazioni che le servono | `Richiede:`, `Quando:`, `Effetto:`, le regole che possono rifiutare, le condizioni con un nome |
| le uscite: ciò che crea, cambia o elimina, e chi avvisa | `Effetto:`, anche delle reazioni provocate |
| le reazioni provocate da un'azione | `Quando:` della reazione |
| le funzionalità che un compito attraversa | le azioni e le interrogazioni in comune |

Scriverli vorrebbe dire dire due volte la stessa cosa, con il rischio che le due versioni
divergano.

**Valore normativo**: nessuno sul comportamento. Funzionalità e compiti organizzano la lettura:
se si tolgono, il software è lo stesso. Spostare un'azione da una funzionalità a un'altra non
chiede quindi di aggiornare le release. È un'eccezione alla regola del
[Linguaggio §1.2](03-language.md) (è normativo ciò che sta in una clausola), scritta lì.

**Controlli**:
- un nome citato che non esiste è un errore, come ogni altro termine (ERR10);
- un'azione in due funzionalità è un errore (ERR21), e così una dichiarazione che non cita niente
  (ERR20);
- se il programma dichiara almeno una Funzionalità, è un avviso ogni azione, interrogazione,
  reazione o servizio esposto che non sta in nessuna (WRN12); per i Compiti nessun avviso;
- un programma che non ne dichiara è valido: per i più piccoli basta l'elenco delle azioni, e la
  mappa usa i moduli.

Domande:
- in un programma grande le funzionalità possono essere decine: serve un raggruppamento, o basta
  un file di funzionalità per area?
- una funzionalità che il perimetro esclude solo in parte ("alternanza", ma senza assegnare i
  turni) deve rimandare alla voce di `Fuori perimetro:`?
- nell'estrazione le funzionalità si possono proporre dal menu del software originale?

**Prova su Biblioteca** (2026-12-25, ora in `examples/library/features.uc.md`): 5 funzionalità e 9 compiti
(7 del Bibliotecario, 2 del Socio) coprono tutte le azioni, le interrogazioni e la reazione.
- *Regge*: ogni azione sta in una sola funzionalità senza forzature; i moduli Catalogo e Prestiti si
  dividono in due funzionalità ciascuno; la reazione a orario ha trovato posto da sé.
- *Mancava `Servizi:`*: Disponibilità libro, che serve ad altri sistemi, non aveva dove stare.
- *Mancava `Reazioni:` nei compiti*: "Restituire in tempo" del Socio si regge per metà sul
  Promemoria di scadenza, che il compito non poteva citare.
- *I compiti trovano le lacune del programma*, le funzionalità no. Scrivendo il risultato e
  seguendo il cammino si vedeva che (lacune corrette nella versione 1.1 dell'esempio):
  - "Riprendere una copia": dalla Copia non si risaliva a chi ce l'ha, bisognava sapere già il
    Socio. Ora c'è la Schermata Restituzione, con l'interrogazione Cerca copia;
  - "Sollecitare chi è in ritardo": nessuna schermata mostrava Telefono o Indirizzo email del
    Socio. Ora li mostra la Scheda socio;
  - "Prestare una copia": lo Stato della Copia non si vedeva nel cammino (già notato in B21). Ora
    la Scheda socio usa Cerca copia;
  - "Riprendere una copia", di nuovo: nessuna schermata mostrava la Multa. Ora la mostrano
    Restituzione e Scheda socio.
- *Rischio*: per le gestioni semplici il compito ripete l'azione ("Iscrivere un socio" e Iscrivi
  socio). Il valore sta nel `Risultato:`; se non aggiunge nulla, il compito è superfluo. Per questo
  l'avviso sulle azioni scoperte vale solo per le Funzionalità.

## C. Realizzazione

### C1 — Come sceglie lo stack l'AI? · `proposta`
La scelta deve essere **spiegabile** e **riproducibile**: dato lo stesso profilo,
la stessa scelta. Proposta: l'AI produce un documento di decisioni (una per riga:
decisione, alternative scartate, punto del profilo che la motiva). Le decisioni vengono
anch'esse congelate, nella `.uc/` della release (C10), e cambiano solo se cambiano il
profilo o il layout, o se l'autore lo chiede.

### C2 — Tecnologie imposte · `decisa`
Se il cliente impone una tecnologia (es. "deve usare il database aziendale esistente"),
è un vincolo del profilo, non del programma. Il programma resta invariato.

### C3 — Interfaccia grafica · `decisa`
Le Schermate dicono cosa si vede e cosa si può fare. Requisito: anche il **layout atteso**
deve essere esprimibile (ed estraibile da software esistente).
Decisione: il **contenuto** (`Mostra:`, `Permette:`) sta nel programma; disposizione, stile e
materiali stanno nei **layout** del progetto, più d'uno (C10, [Linguaggio §7.5](03-language.md)).
Dubbi residui: quanto deve essere ricco il vocabolario della disposizione; come trattare
componenti visivi complessi (calendari, mappe, editor grafici, cruscotti).

### C4 — Il profilo può cambiare il significato? · `aperta`
Esempio dal profilo "rete nazionale": funzionamento offline per 8 ore. Due sedi offline
possono far superare a un Socio il limite di 5 prestiti. Il profilo ha introdotto un
comportamento che il programma non prevedeva.
Proposta: l'AI deve **segnalare** ogni punto in cui il profilo indebolisce una regola del
programma; l'autore deve allora aggiungere al programma come si gestisce il caso
(`anche in assenza di collegamento: si accetta e si segnala al rientro`). Il programma
diventa più ricco ma resta invariante: la regola vale per ogni profilo, anche se in alcuni
profili il caso non si presenta mai.

### C5 — Aggiornamento incrementale o rigenerazione? · `aperta`
Rigenerare tutto a ogni modifica è semplice ma costoso e rischioso con dati in produzione.
Aggiornare in modo incrementale è efficiente ma accumula deriva.
Proposta: entrambe; la rigenerazione completa periodica serve come **prova di completezza**
del programma (se la rigenerazione supera tutti gli esempi, il programma è sufficiente).

### C6 — Migrazione dei dati · `proposta`
Il modello dei dati del programma è lo **schema canonico**: ogni realizzazione deve saper
esportare e importare i dati in una forma canonica derivata dal programma.
Questo rende possibile cambiare stack senza perdere dati, ed è una verifica del livello di
equivalenza E2.

### C7 — Codice scritto a mano dentro la realizzazione · `aperta`
Ci saranno parti che l'AI non sa generare bene (ottimizzazioni, integrazioni bizzarre).
Se si modifica a mano la realizzazione, la si perde alla rigenerazione.
Opzioni: vietarlo; ammettere **estensioni** dichiarate nel profilo, legate a un punto
preciso del programma, conservate tra rigenerazioni; riportare ogni modifica nel
programma.

### C8 — Prestazioni e algoritmi · `aperta`
Un programma UC dice *che cosa* calcolare. Per software in cui il *come* è il prodotto
(motori di ricerca, compressione, grafica, giochi, calcolo scientifico), UC basta?
Ipotesi: UC copre bene i **sistemi informativi e i processi**; per i domini algoritmici
il Procedimento diventa la parte principale e il vantaggio si riduce. Da verificare su
esempi.

### C9 — Sicurezza · `proposta`
Nel programma: chi può fare cosa (`Chi:`), chi vede cosa (`Vede:`), quali dati sono
personali o riservati, cosa va registrato. Nel profilo: come ci si autentica, norme da
rispettare. Nella realizzazione: tutto il resto, applicato per default (le buone pratiche
non si chiedono, si fanno).

---

### C10 — Layout e release · `decisa`
Idea dell'autore (2026-12-09), applicata ad [Architettura](02-architecture.md),
[Linguaggio §7.5–7.6](03-language.md) ed esempio Biblioteca.

- **Principio**: lo sviluppatore lavora solo sul progetto UC (programma e layout); le
  modifiche arrivano di riflesso alle release coinvolte (vedi C5).
- **Progetto UC** con il nome del software (`mio-progetto`); **release** con nel nome la
  specifica che le individua (`mio-progetto-<specifica>`). In estrazione l'originale è la
  prima release e il progetto UC prende il suffisso `.uc`.
- **Layout** in `layouts/<nome>/`, più d'uno per progetto: solo grafica, indipendente dai
  componenti. Dà l'impronta a tutte le finestre simili (`# Finestra:` con `Vale per:` e
  `Disposizione:`), più lo stile e i materiali. `Disposizione:` esce dalle Schermate,
  lo stile dalla radice del programma.
- **Materiali** di riferimento: i dettagli veri si trattano nella release, che può
  promuoverli nel layout perché valgano per tutte.
- **Release** con una cartella `.uc/` persistita: versioni di programma, profilo e layout;
  scelte architetturali e verticali (ADR); corrispondenza layout → componenti; dettagli
  grafici non promossi; approvazione dell'aspetto.
- **Rispetto del layout** (E4): disposizione delle finestre come nel layout; colori,
  rapporti dimensionali e rapporti visivi coerenti con
  il riferimento, e approvazione dell'utente.
- **Nomi di file e cartelle in inglese**; il testo nella lingua di chi genera e mantiene il
  progetto.

## D. Estrazione da software esistente

### D1 — Essenziale vs accidentale · `aperta`
Nel codice esistente convivono il comportamento voluto, i vincoli della vecchia tecnologia,
i bug, le funzioni morte. L'estrazione deve distinguerli, ma spesso non può.
Proposta: l'estrazione produce il programma + un **registro dei comportamenti incerti**
che un umano decide uno per uno (conservare / correggere / eliminare).

### D2 — Riprodurre anche i bug? · `decisa`
Un difetto probabile non si riproduce: il programma descrive il comportamento corretto, il
registro conserva la voce ("corretto nel programma") e la verifica la tratta come differenza
attesa. Si riproduce solo se un umano lo riclassifica come **comportamento storico** (altri
sistemi ne dipendono): allora diventa una regola esplicita, marcata
`> Nota: comportamento storico`. Vedi [Estrazione](06-extraction.md) e il principio 8 della
skill.

### D3 — Verifica dell'estrazione · `proposta`
Confronto a scatola nera: stessi ingressi al vecchio e al nuovo sistema, stesse uscite.
Gli esempi del programma estratto si generano anche dal traffico reale (anonimizzato).

### D4 — Dimensioni · `aperta`
Un gestionale di 2 milioni di righe produce un programma UC di quante pagine?
Se il programma è troppo lungo per essere letto, il principio P1 cade. Ipotesi da
verificare: il codice applicativo contiene una gran parte di "come" che sparisce;
ci si aspetta un rapporto di almeno 10:1. Da misurare.

### D5 — Fedeltà del layout estratto · `decisa`
L'estrazione produce sempre il layout `original` (Finestre, stile e, come materiali, le
schermate catturate: costano poco e servono per verificare). Conservare o ammodernare
l'aspetto è una scelta della release, non dell'estrazione: una release che deve sembrare
l'originale sceglie `original`, e la verifica E4 la confronta con i suoi materiali, fino
all'approvazione dell'utente; un ammodernamento è un altro layout del progetto (C10).

### D6 — Servizi esposti con consumatori esistenti · `proposta`
Se altri sistemi chiamano il software, la forma dei servizi non può cambiare.
Proposta: `Contratto: vincolato` con il contratto tecnico allegato ([Linguaggio §7.3](03-language.md)).
Dubbio: come sapere se un servizio ha consumatori? Dai log di accesso, dall'inventario
delle integrazioni, chiedendo. In assenza di prove: vincolato per prudenza, segnalato
nel registro.

### D7 — Tracciabilità · `decisa`
Ogni elemento del programma estratto deve riportare ai punti del codice da cui deriva, e
ogni parte del codice deve essere ricondotta a un elemento o classificata accidentale.
Serve per la revisione umana, per la copertura e per indagare le differenze in verifica.
La mappa sta in un file a parte, `extraction/traceability.md`, per non sporcare il
programma.

### D8 — Logica nel database e fuori dal codice · `aperta`
Trigger, stored procedure, viste, job del database, regole nei fogli di configurazione,
script manuali eseguiti periodicamente: sono parte del software anche se non stanno nel
repository. L'estrazione deve poterli ricevere come fonti; l'inventario iniziale deve
chiedere esplicitamente dove sono.

### D9 — Estrazione senza codice sorgente · `proposta`
Caso secondario: il punto di partenza primario è un progetto di cui abbiamo i sorgenti.
Senza sorgenti serve un passo zero di ricostruzione del codice con strumenti di reverse
engineering (vedi [Estrazione, Senza sorgenti](06-extraction.md#senza-sorgenti-caso-secondario));
gli strati 4 e 5 e i servizi esposti si ricavano anche navigando l'applicazione in
esecuzione e dal traffico.

### D10 — Una skill di estrazione UC · `decisa`
Struttura ispirata alle skill di reverse engineering: un file principale breve con il
metodo, guide per tecnologia caricate solo quando servono, script deterministici di
inventario, un modello per registro e mappa di tracciabilità.
Realizzata in `skills/uc-extraction/` (regole provvisorie 0.1, guide Java/Spring/JPA,
SQL/Oracle, Angular, script di inventario deterministici). Le regole crescono con i casi reali:
ogni scelta nuova diventa una regola con codice stabile.
Dubbio: gli script di inventario vanno scritti per ogni stack, ed è il costo principale;
dove esistono, si riusano strumenti già pronti (parser di schema, analizzatori di route,
generatori di OpenAPI).

---

## E. Idee sparse

- **Parafrasi inversa come prova di comprensione**: l'AI riscrive ogni regola con parole
  diverse; se l'autore non si riconosce nella riscrittura, la regola è ambigua.
- **Programma come contratto**: un programma UC firmato tra cliente e fornitore; la
  conformità si verifica eseguendo gli esempi. Collaudo automatico.
- **Diff di significato**: tra due versioni di un programma, mostrare cosa cambia nel
  comportamento, non nel testo ("da ora un Socio sospeso non può più restituire").
- **Simulazione**: dal programma, una simulazione interattiva del sistema (senza interfaccia
  vera) per far "provare" il software agli esperti di dominio prima di realizzarlo.
- **Domande guidate**: per scrivere un programma da zero, l'AI intervista l'esperto e
  produce il programma; l'esperto vede crescere il testo e lo corregge.
- **Libreria standard di moduli**: Anagrafiche, Indirizzi, Pagamenti, Utenti e permessi,
  Notifiche, Documenti — moduli UC riusabili, da importare con `Usa:`.
- **Programmi UC come documentazione viva** anche senza rigenerare nulla: estrarre il
  programma da un sistema esistente ha valore di per sé (onboarding, analisi, audit).
- **Misura di qualità del programma**: copertura degli esempi, numero di convenzioni
  applicate implicitamente, numero di comportamenti incerti residui.
- **Profili di prova**: un profilo "laboratorio" che produce la realizzazione più semplice
  possibile, solo per eseguire gli esempi.

---

## F. Rischi

| Rischio | Mitigazione |
|---|---|
| Diventare COBOL: verboso, rigido, alla fine letto solo dai tecnici | Esempi reali scritti da non tecnici; misura della leggibilità; struttura chiusa ma frasi libere (A1) |
| Falsa sicurezza: il programma "sembra" completo ma la realizzazione colma i vuoti a modo suo | Nessuna ambiguità silenziosa (P5), `uc.lock`, copertura degli esempi |
| Dipendenza da un modello AI specifico | Forma canonica e esempi indipendenti dall'AI; più AI devono produrre la stessa interpretazione |
| Programmi enormi e illeggibili | Moduli, libreria standard, misura D4 |
| Il profilo cambia di nascosto il significato | Segnalazione obbligatoria (C4) |
| Costo di generazione e verifica | Aggiornamenti incrementali (C5), interprete diretto per i prototipi (H2) |

---

## G. Prossimi passi proposti

1. Discutere e decidere le questioni **A1, A2, A3** (fondamenta).
2. Scrivere 3–4 programmi d'esempio di tipo diverso (gestionale, processo con
   approvazioni, servizio di integrazione, app mobile semplice) per mettere alla prova
   la bozza 0.1.
3. Fissare la grammatica strutturale 0.2 (dichiarazioni, clausole, cardinalità).
4. Definire lo schema della forma canonica (H3).
5. Prototipo del controllo (H1.1) e dell'interprete (H1.2).
6. Primo esperimento completo: programma Biblioteca → due realizzazioni su stack diversi
   → stessi esempi superati.
7. Primo esperimento di estrazione su un piccolo software esistente.

---

## H. Strumenti

### H1 — Strumenti necessari (in ordine di priorità) · `proposta`
1. **Controllo** (linter): struttura, termini, regole anti-ambiguità, avvisi. Deterministico.
2. **Interprete**: dal programma alla forma canonica, con parafrasi e domande. AI.
3. **Esecutore degli esempi**: esegue gli esempi su una realizzazione qualunque,
   attraverso un adattatore. Indipendente dallo stack.
4. **Realizzatore**: dal programma interpretato + profilo alla realizzazione. AI.
5. **Estrattore**: da software esistente a programma. AI.
6. **Editor**: evidenziazione dei termini, navigazione (vai alla definizione), anteprima
   della parafrasi canonica, segnalazioni in linea.

### H2 — Interprete UC "diretto" · `idea`
Invece di generare codice, un interprete potrebbe **eseguire direttamente** il programma
interpretato (forma canonica + motore di regole). Utile per prototipi immediati e come
**realizzazione di riferimento** contro cui confrontare le altre.

### H3 — Forma canonica: quale formato? · `aperta`
JSON/YAML con uno schema; un linguaggio logico (tipo Alloy o un sottoinsieme di logica del
primo ordine); un modello a oggetti. Requisiti: confrontabile (diff), verificabile,
leggibile da strumenti. Proposta iniziale: JSON con schema, più una parafrasi in lingua
naturale generata.

### H4 — Integrazione con gli strumenti AI esistenti · `idea`
Un plugin/skill per agenti di sviluppo (es. Claude Code) che: controlla il programma,
genera la realizzazione nel repository, esegue gli esempi, mantiene `uc.lock`.
