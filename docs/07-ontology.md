# Ontologia del linguaggio

> Bozza, allineata a [Linguaggio](03-language.md) bozza 0.1. Il linguaggio spiega e dà
> esempi; questo file fissa la **struttura**: che cosa esiste in un progetto UC, con quali
> proprietà e quali legami. Se i due divergono, è un difetto da correggere; una modifica del
> linguaggio si scrive prima qui.

L'ontologia è il bersaglio di tutto ciò che lavora sui programmi UC:

- la **forma canonica** (§14 del linguaggio, `uc.lock`) è un insieme di istanze di queste
  classi;
- la **diagnostica** (ERR, AVV) è il controllo che un programma rispetti i vincoli scritti
  qui;
- l'**estrazione** (skill `uc-extraction`) traduce il software esistente in istanze di
  queste classi.

## 1. Lingue: tre livelli di nome

| Livello | Lingua | Dove compare | Esempio |
|---|---|---|---|
| **Identificatore** dell'ontologia | inglese, sempre | qui, nella forma canonica, in `uc.lock`, nella diagnostica, negli strumenti e nelle regole della skill | `Concept`, `Action.requires` |
| **Parola chiave** | la lingua del programma (`Lingua:` in `uc.md`), presa dal lessico | il testo del programma | `# Concetto:`, `Richiede:` |
| **Termine di dominio** | la lingua del programma, mai tradotto | il testo del programma e la forma canonica | `Prestito`, `Data di scadenza` |

Regole:

- **Un programma è scritto in una sola lingua**, parole chiave e termini. Gli identificatori
  non compaiono mai nel testo di un programma.
- **Il ponte è il lessico**, non la traduzione: la colonna "Parola chiave (it)" delle tabelle
  qui sotto è il lessico italiano. Un'altra lingua aggiunge la propria colonna; nessuna
  parola chiave si traduce a sentimento.
- **I termini di dominio non si traducono**, nemmeno nella forma canonica:
  `Concept "Prestito"`, non `Concept "Loan"`. Tradurli introdurrebbe una seconda lingua
  proprio dove l'ambiguità costa di più.
- È la stessa regola dei nomi di file e cartelle ([Architettura](02-architecture.md)):
  ciò che leggono gli strumenti è in inglese, ciò che leggono le persone è nella lingua di
  chi mantiene il progetto.

## 2. Notazione

- Classi in `PascalCase`, proprietà in `camelCase`, riferite come `Classe.proprietà`.
- Cardinalità: `1`, `0..1`, `1..*`, `0..*`.
- Tipo `→ Classe`: riferimento a un'istanza di un'altra classe; `testo`: testo libero o
  espressione in linguaggio controllato; `{a, b}`: scelta fra valori fissi.
- *Astratta*: classe che non si dichiara direttamente, solo attraverso le sottoclassi.
- `Vincoli:` dice quali regole valgono sulle istanze e quale codice di diagnostica le
  controlla.

Parole chiave delle dichiarazioni (lessico italiano):

| Classe | Dichiarazione (it) | Classe | Dichiarazione (it) |
|---|---|---|---|
| `Program` | `# Programma:` (in `uc.md`) | `Actor` | `# Attore:` |
| `Module` | `# Modulo:` | `Screen` | `# Schermata:` |
| `Concept` | `# Concetto:` | `Path` | `# Percorso:` |
| `Value` | `# Valore:` | `ExposedService` | `# Servizio esposto:` |
| `Action` | `# Azione:` | `Message` | `# Messaggio:` |
| `Reaction` | `# Reazione:` | `ExternalSystem` | `# Sistema esterno:` |
| `Procedure` | `# Procedimento:` | `GuaranteeBlock` | `# Garanzie` (senza nome) |
| `Query` | `# Interrogazione:` | `Layout` | `# Layout:` |
| `Profile` | `# Profilo:` | `Window` | `# Finestra:` |
| | | `Style` | `# Stile:` |

## 3. Progetto e programma

### Project — progetto UC

La cartella che contiene il programma con i suoi layout e profili. Non ha parola chiave: lo
identifica `uc.md`.

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `program` | — | 1 | → Program | |
| `layouts` | — (cartella `layouts/`) | 0..* | → Layout | |
| `profiles` | — (cartella `profiles/`) | 0..* | → Profile | |
| `contracts` | — (cartella `contracts/`) | 0..* | → ContractFile | |
| `releases` | — (progetti `<nome>-<specifica>/`) | 0..* | → Release | inversa di `Release.project` |

### Program — programma, in `uc.md`

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `name` | `# Programma:` | 1 | testo | |
| `version` | `Versione:` | 1 | testo | |
| `ucVersion` | `Versione UC:` | 1 | testo | |
| `language` | `Lingua:` | 1 | testo | sceglie il lessico |
| `intent` | `## Intento` | 1 | descrizione | non normativo |
| `outOfScope` | `Fuori perimetro:` | 0..* | testo | normativo |
| `modules` | `Moduli:` (in `## Lettura`) | 1..* | → Module | ordinati |
| `knownLayouts` | `Layout noti:` | 0..* | → Layout | solo indicazione di lettura |
| `knownProfiles` | `Profili noti:` | 0..* | → Profile | solo indicazione di lettura |
| `conventions` | `Convenzioni:` (in `## Regole di progetto`) | 0..* | → Convention | |
| `guarantees` | `Garanzie:` | 0..* | → Guarantee | |

Vincoli: ogni file `.uc.md` è citato (ERR13); le convenzioni obbligatorie ci sono (ERR12).

### Module — modulo

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `name` | `# Modulo:` | 1 | testo | |
| `file` | — | 1 | nome di file | in inglese |
| `uses` | `Usa:` | 0..* | → Module | |
| `declarations` | — | 0..* | → Declaration | le dichiarazioni del file |

Vincoli: le dipendenze non formano cicli (ERR14); un modulo vede solo i termini dei moduli
che usa.

### Declaration — dichiarazione (astratta)

Ogni `# Tipo: Nome`. Sottoclassi: Concept, Value, Action, Reaction, Procedure, Query,
Actor, Screen, Path, ExposedService, Message, ExternalSystem, GuaranteeBlock; nei layout
Layout, Window, Style; fuori dal programma Profile.

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `name` | il `Nome` dopo `# Tipo:` | 0..1 | → Term | assente solo in `# Garanzie` |
| `description` | prosa senza etichetta | 0..1 | descrizione | non normativa (AVV06 se sembra una regola) |
| `notes` | `> Nota:` | 0..* | descrizione | non normativa |

### Term — termine definito

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `text` | iniziale maiuscola | 1 | testo | anche più parole |
| `plural` | `(plurale: …)` | 0..1 | testo | solo i plurali irregolari |
| `aliases` | `detto anche` | 0..* | testo | |
| `definedBy` | — | 1..* | → Declaration, Attribute, NamedCondition, State | al più una dichiarazione per tipo; con più tipi decide il contesto, altrimenti ERR09 |

Vincoli: ogni termine usato è definito (ERR10); un termine per concetto (ERR02).

### Convention — convenzione

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `kind` | voce di `Convenzioni:` | 1 | {fuso orario, calendario, valuta, arrotondamento importi, testi senza lunghezza dichiarata, confronto testi, azioni non eseguibili nelle schermate, lingue dell'interfaccia, uscita con modifiche non salvate, …} | |
| `value` | testo dopo `:` | 1 | testo | |

### Guarantee — garanzia

Voce di `Garanzie:` in `uc.md` o di un blocco `# Garanzie` (GuaranteeBlock) di un modulo.

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `statement` | voce dell'elenco | 1 | testo | normativo |

## 4. Dominio

### Concept — concetto

Cosa del dominio con identità.

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `attributes` | `Ha:` | 0..* | → Attribute | anche le relazioni |
| `identifiedBy` | `Identificato da:` | 0..* | → Attribute | identità per le persone |
| `specializes` | `È un:` | 0..1 | → Concept | con `Ha anche:` per gli attributi in più |
| `rules` | `Regole:` | 0..* | → Rule | |
| `states` | `Stati:` | 0..* | → State | |
| `initialState` | `Stato iniziale:` | 0..1 | → State | richiesto se ci sono stati |
| `finalStates` | `Stati finali:` | 0..* | → State | |
| `history` | `Storico:` | 0..1 | → History | |
| `custodian` | `Custodito da:` | 0..1 | → ExternalSystem | |
| `properties` | `Proprietà:` | 0..* | → Property | |
| `examples` | `## Esempi` | 0..* | → Example | esempi delle regole |

Vincoli: ogni stato raggiungibile e niente uscite dagli stati finali (AVV03); qualche
azione crea il concetto, salvo che sia custodito (AVV04).

### Value — valore

Dato composto senza identità.

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `attributes` | `Ha:` | 1..* | → Attribute | |

### Attribute — attributo o relazione

Una voce di `Ha:`.

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `name` | il termine della voce | 1 | → Term | |
| `type` | `(tipo)` o il termine stesso | 1 | → ValueType, Concept, Value | se il nome è un concetto, il tipo si omette |
| `cardinality` | `un`, `facoltativo`, `al più un`, `uno o più`, `zero o più`, `da N a M` | 1 | cardinalità | obbligatorio salvo `facoltativo` |
| `unique` | `unico`, `unico per X` | 0..1 | sì / → Attribute | ambito dell'unicità |
| `assignedBySystem` | `assegnato dal sistema` | 0..1 | sì/no | richiede una regola di assegnazione o un'attesa (AVV07) |
| `format` | `formato "…"` | 0..1 | testo | |
| `partOf` | `che fanno parte del X` | 0..1 | sì/no | composizione: si elimina con il contenitore |

La relazione inversa è implicita ("i Prestiti della Copia").

### ValueType — tipo di valore

`{testo, testo lungo, numero intero, numero decimale, importo, percentuale, quantità in
<unità>, data, ora, momento, durata, sì/no, documento, immagine, uno tra: …}` più i tipi
standard di dominio (`indirizzo email`, `codice fiscale`, `IBAN`, …). Ognuno con i propri
limiti facoltativi (`di al più N caratteri`, `da N a M`, `con 2 decimali`, `di tipo pdf`).

### State — stato

Un valore di scelta del ciclo di vita, scritto in minuscolo. Le transizioni non si
dichiarano: sono gli effetti `diventa` delle azioni.

### History — storico

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `recorded` | `con …` | 0..* | → Attribute | registrati per ogni versione |

Espressioni che introduce: `versions` (le versioni del Y), `currentVersion` (la versione
corrente), `versionAt` (la versione in vigore il …), `active` (attivo: non eliminato).

### Rule — regola (astratta)

| Sottoclasse | Forma (it) | Proprietà |
|---|---|---|
| `Derivation` | `X è <espressione>` | `target` → Attribute; `expression` |
| `NamedCondition` | `un X è <aggettivo> quando <condizione>` | `term` → Term (l'aggettivo); `condition` |
| `Constraint` | `X deve …` / `X non può …`; `… non può cambiare dopo la creazione` | `condition`; `rejectionMessage` (`, altrimenti "…"`, 0..1); `kind` {`invariant`, `change`}: sempre vero, oppure sul cambiamento di un valore |
| `Expectation` | `Si attende che …` | `statement`; `decidedBy` → ExternalSystem (il custode) |

Un vincolo vale per tutte le azioni, in qualunque modulo sia scritto. Un'attesa non rifiuta
nessuna azione.

### Property — proprietà

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `statement` | voce di `Proprietà:` | 1 | testo | si verifica, non si impone (AVV05) |

## 5. Comportamento

### Action — azione

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `who` | `Chi:` | 1..* | → Actor, con condizione | fonte di verità dei permessi; `chiunque` |
| `requires` | `Richiede:` | 0..* | → Input | |
| `when` | `Quando:` | 0..* | → Precondition | ordinate: vale il primo rifiuto |
| `effects` | `Effetto:` | 1..* | → Effect | atomici: tutti o nessuno |
| `returns` | `Restituisce:` | 0..1 | testo | |
| `examples` | `## Esempi` | 0..* | → Example | AVV01 se mancano |

### Input — ingresso

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `type` | voce di `Richiede:` / `Riceve:` | 1 | → Concept, Value, ValueType | `i dati di un Y` = gli attributi non assegnati di Y |
| `cardinality` | come negli attributi | 1 | cardinalità | |
| `alias` | `detto X` | 0..1 | → Term | obbligatorio con due ingressi dello stesso tipo |

### Precondition — precondizione

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `condition` | voce di `Quando:` | 1 | testo | |
| `rejectionMessage` | `, altrimenti "…"` | 0..1 | testo | AVV02 se manca |

### Effect — effetto (astratta)

| Sottoclasse | Forma (it) |
|---|---|
| `Create` | `si crea un X con …` |
| `Delete` | `si elimina …` |
| `Set` | `il X del Y diventa …` |
| `Increase` / `Decrease` | `aumenta di`, `diminuisce di` |
| `Add` / `Remove` | `si aggiunge a`, `si toglie da` |
| `Send` | `si invia a <destinatario>, tramite <Sistema esterno>, il messaggio M` |
| `Record` | `si registra …` |
| `Request` | `si chiede al <Sistema esterno> di <capacità> con …` |
| `Expect` | `si attende che …` (esito atteso di una richiesta) |

### Reaction — reazione

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `trigger` | `Quando:` | 0..1 | → Event | |
| `schedule` | `Ogni giorno alle …`, `Ogni N minuti` | 0..1 | testo | una delle due |
| `forEach` | `Per ogni …:` | 0..1 | testo | |
| `effects` | `Effetto:` o l'elenco dopo `Per ogni` | 1..* | → Effect | |

`Event`: `{si crea un X, si elimina un X, lo Stato di un X diventa s, un attributo di un X
cambia, una condizione diventa vera}`.

### Procedure — procedimento

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `receives` | `Riceve:` | 0..* | → Input | |
| `returns` | `Restituisce:` | 1 | → ValueType, Concept, Value | |
| `steps` | `Passi:` | 1..* | testo | `Sia` introduce nomi locali; nessun effetto |

### Query — interrogazione

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `who` | `Chi:` | 1..* | → Actor | |
| `receives` | `Riceve:` | 0..* | → Input | |
| `lists` | `Elenca:` | 1 | testo | |
| `orderedBy` | `Ordinati per:` / `senza ordine garantito` | 1 | testo | ERR08 se manca |
| `forEach` | `Per ognuno:` | 0..* | testo | |

## 6. Interazione

### Actor — attore

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `is` | `È:` | 0..1 | → Concept | l'attore è un elemento di quel concetto |
| `sees` | `Vede:` | 0..* | testo | visibilità dei dati |

### Screen — schermata

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `for` | `Per:` | 1..* | → Actor | |
| `about` | `Riguarda:` | 0..1 | → Concept | |
| `initial` | `Iniziale:` | 0..1 | sì/no | |
| `shows` | `Mostra:` | 1..* | testo | |
| `allows` | `Permette:` | 0..* | → Action, Query, Navigation | con `(solo un X)`; con `, con conferma "…"` |
| `remembers` | `Ricorda:` | 0..* | testo | che cosa si conserva e fino a quando |

`Navigation`: `andare a <Schermata>`. Vincoli: ogni attore ha una schermata iniziale e ogni
schermata è raggiungibile (AVV08). L'aspetto non sta qui: sta nelle Window dei layout.

### Path — percorso

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `for` | `Per:` | 1..* | → Actor | |
| `steps` | `Passi:` | 1..* | testo | |
| `canGoBack` | `Si può tornare indietro:` | 0..1 | testo | |
| `onAbandon` | `Se si abbandona:` | 0..1 | testo | |
| `onComplete` | `Al termine:` | 0..1 | → Effect | |

### ExposedService — servizio esposto

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `for` | `Per:` | 1..* | → Actor | |
| `receives` | `Riceve:` | 0..* | → Input | |
| `responds` | `Risponde:` | 1 | testo | |
| `contract` | `Contratto: vincolato, secondo <file>` | 0..1 | → ContractFile | senza, la forma è libera |

### Message — messaggio

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `subject` | `Oggetto:` | 0..1 | testo con `{segnaposto}` | |
| `text` | `Testo:` | 1 | testo con `{segnaposto}` | |

### ContractFile — contratto allegato

Un file in `contracts/` (OpenAPI, WSDL, tracciato…): l'unica forma tecnica ammessa nel
programma, come standard da rispettare.

## 7. Sistemi esterni

### ExternalSystem — sistema esterno

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `capabilities` | `Sa fare:` | 1..* | → Capability | |
| `onOutcome` | `Se <esito>:` | 0..* | esito → testo | che cosa accade con quell'esito |
| `onNoResponse` | `Se non risponde:` | 0..1 | testo | nessun esito |
| `contract` | `Contratto:` | 0..1 | → ContractFile | |
| `custodies` | — | 0..* | → Concept | inversa di `Concept.custodian` |

### Capability — capacità

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `name` | voce di `Sa fare:` | 1 | testo | |
| `inputs` | `con …` | 0..* | testo | |
| `outcomes` | `Esiti:` | 0..* | testo | |

Il sistema concreto che offre le capacità lo dice il profilo (`Collegamenti:`).

## 8. Verifica

### Example — esempio

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `name` | `### <nome>` in `## Esempi` | 1 | testo | |
| `given` | `Dato:` | 0..* | testo | mondo chiuso |
| `when` | `Quando:` | 0..1 | testo | `esegue <Azione> con …` |
| `then` | `Allora:` | 1..* | testo | anche `rifiutata con "…"` |
| `table` | tabella Markdown | 0..1 | tabella | forma alternativa per i calcoli |

Le etichette tra virgolette (`un Socio "Mario Rossi"`) si confrontano con
`Concept.identifiedBy`.

## 9. Aspetto (layout)

Fuori dal programma, nel progetto: `layouts/<nome>/`.

### Layout

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `name` | `# Layout:` | 1 | testo | il nome della cartella è in inglese |
| `program` | `Programma:` | 1 | → Program, con versione | |
| `intent` | `Intento:` | 0..1 | testo | |
| `devices` | `Dispositivi:` | 0..* | testo | |
| `style` | `Stile:` | 1 | → Style | file `style.uc.md` |
| `windows` | `Finestre:` | 1..* | → Window | file `windows.uc.md` |
| `materials` | `Materiali:` | 0..* | → Material | |

### Window — finestra

Un tipo di finestra: dà l'impronta a tutte le schermate simili.

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `appliesTo` | `Vale per:` | 1..* | → Screen, o un criterio | vale la Window più specifica |
| `arrangement` | `Disposizione:` | 1..* | → Region | |

Vincoli: ogni schermata ricade in almeno una Window di ogni layout (AVV09); una Window non
aggiunge contenuto alle schermate.

### Region — regione della disposizione

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `kind` | `intestazione`, `area principale`, `colonna laterale`, `piede`, `barra degli strumenti`, `barra di navigazione` | 1 | scelta | |
| `proportion` | `metà`, `un terzo`, `due terzi`, `un quarto`, `tutta la larghezza` | 0..1 | scelta | |
| `content` | voci annidate | 1..* | testo | con presentazione, ordine, importanza |
| `adaptation` | `su schermi stretti:`, `su schermi larghi:` | 0..* | testo | |

### Style — stile

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `colors` | `Colori:` | 0..* | testo | ruolo: valore |
| `fonts` | `Caratteri:` | 0..* | testo | |
| `shapes` | `Forme:` | 0..1 | testo | |
| `density` | `Densità:` | 0..1 | testo | |
| `icons` | `Icone:` | 0..1 | testo | |
| `tone` | `Tono dei testi:` | 0..1 | testo | |
| `accessibility` | `Accessibilità:` | 0..1 | testo | |

### Material — materiale

Un file in `materials/` (mockup, immagine, video) con una riga di descrizione. Di
riferimento, mai normativo.

## 10. Contesto e release

### Profile — profilo di realizzazione

Fuori dal programma: `profiles/<nome>.profile.uc.md`.

| Proprietà | Parola chiave (it) | Card. | Tipo |
|---|---|---|---|
| `program` | `Programma:` | 1 | → Program, con versione |
| `users` | `Utenti:` | 0..* | testo |
| `data` | `Dati:` | 0..1 | testo |
| `runsOn` | `Dove gira:` | 0..1 | testo |
| `devices` | `Dispositivi:` | 0..* | testo |
| `availability` | `Disponibilità:` | 0..1 | testo |
| `responseTimes` | `Tempi di risposta:` | 0..1 | testo |
| `constraints` | `Vincoli:` | 0..* | testo |
| `imposedTechnologies` | `Tecnologie imposte:` | 0..* | testo |
| `bindings` | `Collegamenti:` | 0..* | → ExternalSystem: sistema concreto |
| `norms` | `Norme:` | 0..* | testo |
| `priorities` | `Priorità:` | 0..1 | testo |
| `maintenanceTeam` | `Team di manutenzione:` | 0..1 | testo |

Nel profilo le stime ("circa") sono ammesse.

### Release

Un progetto a sé, `<nome>-<specifica>/`, con la cartella `.uc/`.

| Proprietà | Dove | Card. | Tipo | Note |
|---|---|---|---|---|
| `project` | `.uc/` | 1 | → Project | |
| `programVersion` | `.uc/` | 1 | testo | |
| `profile` | `.uc/` | 1 | → Profile, con versione | |
| `layout` | `.uc/` | 1 | → Layout, con versione | |
| `decisions` | `.uc/` | 0..* | → Decision | scelte architetturali e verticali |
| `componentMapping` | `.uc/` | 0..* | Window, Region → componente | l'unico posto delle librerie grafiche |
| `localDetails` | `.uc/` | 0..* | testo | dettagli grafici non promossi nel layout |
| `appearanceApproval` | `.uc/` | 0..1 | chi, quando, su quale versione | livello E4 |

### Decision — decisione della release

Una scelta tecnologica con la sua motivazione (in stile ADR), ricondotta a un punto del
profilo o del layout. Forma da definire.

## 11. Da definire

- `Parameter` (parametro modificabile, dubbio B14) e i dati iniziali.
- La serializzazione dell'ontologia e della forma canonica (dubbio H3): le tabelle di questo
  file sono già leggibili da uno strumento, ma uno schema formale (JSON Schema o simile)
  andrà derivato da qui.
- Il lessico di un'altra lingua (es. inglese), come colonna in più accanto a quella italiana.
