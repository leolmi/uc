# Ontologia del linguaggio

> Bozza, allineata a [Linguaggio](03-language.md) bozza 0.1. Il linguaggio spiega e dà
> esempi; questo file fissa la **struttura**: che cosa esiste in un progetto UC, con quali
> proprietà e quali legami. Se i due divergono, è un difetto da correggere; una modifica del
> linguaggio si scrive prima qui.

L'ontologia è il bersaglio di tutto ciò che lavora sui programmi UC:

- la **forma canonica** (§14 del linguaggio, `uc.lock`) è un insieme di istanze di queste
  classi;
- la **diagnostica** (ERR, WRN) è il controllo che un programma rispetti i vincoli scritti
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
  espressione in linguaggio controllato; `{a, b}`: scelta fra valori fissi; `{Classe}`: scelta
  fra i valori elencati nella tabella **Valore** della classe.
- Tabella **Valore**: gli identificatori di un insieme chiuso (in `camelCase`, inglese) con le
  loro parole nel lessico; uno strumento confronta sempre gli identificatori, mai le parole.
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
| `Feature` | `# Funzionalità:` | `Style` | `# Stile:` |
| `Task` | `# Compito:` | | |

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
| `description` | prosa sotto `# Programma:` | 0..1 | descrizione | la sintesi, in una frase; non normativa |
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
| `rules` | `Regole:` | 0..* | → Rule | regole su più concetti, o su un valore, che non ha regole proprie |
| `examples` | `## Esempi` | 0..* | → Example | esempi delle regole |
| `declarations` | — | 0..* | → Declaration | le dichiarazioni del file |

Vincoli: le dipendenze non formano cicli (ERR14); un modulo vede solo i termini dei moduli
che usa.

### Feature — funzionalità

Che cosa fa il sistema (03 §11.4). Organizza la lettura: nessun valore sul comportamento.

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `queries` | `Consulta:` | 0..* | → Query | la stessa può stare in più Feature |
| `actions` | `Azioni:` | 0..* | → Action | in una sola Feature (ERR21) |
| `reactions` | `Reazioni:` | 0..* | → Reaction | in una sola Feature (ERR21); quelle che nessuna azione provoca |
| `services` | `Servizi:` | 0..* | → ExposedService | in una sola Feature (ERR21) |

Vincoli: cita almeno un elemento (ERR20), e solo elementi dichiarati (ERR10). Se il programma ha
almeno una Feature, ogni azione, interrogazione, servizio esposto e reazione che nessuna azione
provoca sta in una (WRN12).

### Task — compito

Che cosa ottiene un attore (03 §11.4). Come Feature, nessun valore sul comportamento.

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `for` | `Per:` | 1 | → Actor | |
| `result` | `Risultato:` | 1 | testo | che cosa è vero quando ha finito |
| `queries` | `Consulta:` | 0..* | → Query | |
| `actions` | `Azioni:` | 0..* | → Action | |
| `reactions` | `Reazioni:` | 0..* | → Reaction | fanno una parte del lavoro al posto dell'attore |

Vincoli: ha `for` e `result` e cita almeno un elemento (ERR20), e solo elementi dichiarati
(ERR10). Non cita schermate.

### Declaration — dichiarazione (astratta)

Ogni `# Tipo: Nome`. Sottoclassi: Concept, Value, Action, Reaction, Procedure, Query,
Actor, Screen, Path, ExposedService, Message, ExternalSystem, GuaranteeBlock, Feature, Task; nei
layout Layout, Window, Style; fuori dal programma Profile.

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `name` | il `Nome` dopo `# Tipo:` | 0..1 | → Term | assente solo in `# Garanzie`; in Feature e Task è un titolo, non un termine |
| `description` | prosa senza etichetta | 0..1 | descrizione | non normativa (WRN06 se sembra una regola) |
| `notes` | `> Nota:` | 0..* | descrizione | non normativa |

### Term — termine definito

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `text` | iniziale maiuscola | 1 | testo | anche più parole |
| `plural` | `(plurale: …)` | 0..1 | testo | solo i plurali irregolari |
| `aliases` | `detto anche` | 0..* | testo | |
| `definedBy` | — | 1..* | → Declaration, Attribute, NamedCondition, State | al più una dichiarazione per tipo; con più tipi decide il contesto o il tipo premesso (`la Schermata Catalogo`), altrimenti ERR09 |

Vincoli: ogni termine usato è definito (ERR10); un termine per concetto (ERR02).

### Convention — convenzione

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `kind` | voce di `Convenzioni:` | 1 | {Convention} | il testo prima di `:` |
| `value` | testo dopo `:` | 1 | testo | |

| Valore | Parola chiave (it) | Note |
|---|---|---|
| `timeZone` | `Fuso orario` | obbligatoria sempre |
| `calendar` | `Calendario` | obbligatoria se il programma usa durate in giorni |
| `currency` | `Valuta` | obbligatoria se il programma usa importi |
| `amountRounding` | `Arrotondamento importi` | obbligatoria se il programma usa importi |
| `defaultTextLength` | `Testi senza lunghezza dichiarata` | obbligatoria sempre |
| `textComparison` | `Confronto testi` | obbligatoria sempre |
| `unavailableActions` | `Azioni non eseguibili nelle schermate` | obbligatoria se il programma ha schermate |
| `interfaceLanguages` | `Lingue dell'interfaccia` | obbligatoria se i testi si mostrano in più lingue |
| `unsavedChanges` | `Uscita con modifiche non salvate` | obbligatoria se il programma ha schermate che modificano dati |
| `alwaysAvailableCommands` | `Comandi sempre disponibili` | facoltativa |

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

Vincoli: ogni stato raggiungibile e niente uscite dagli stati finali (WRN03); qualche
azione crea il concetto, salvo che sia custodito (WRN04).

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
| `rejectionMessage` | `, altrimenti "…"` in fondo alla riga | 0..1 | testo | messaggio per un valore non valido (03 §4.1) |
| `assignedBySystem` | `assegnato dal sistema` | 0..1 | sì/no | richiede una regola di assegnazione o un'attesa (WRN07) |
| `format` | `formato "…"` | 0..1 | testo | |
| `partOf` | `che fanno parte del X` | 0..1 | sì/no | composizione: si elimina con il contenitore |

| Valore | Parola chiave (it) | Note |
|---|---|---|
| `atMostOne` | `al più un`, `al più uno`, `al più una`, `al più un'` | cardinalità 0..1 (senza articolo: 1, con l'articolo indeterminativo) |
| `oneOrMore` | `uno o più`, `una o più` | 1..* |
| `zeroOrMore` | `zero o più` | 0..* |
| `twoOrMore` | `due o più` | 2..* |
| `range` | `da <N> a <M>` | N..M |
| `optional` | `facoltativo`, `facoltativa`, `facoltativi`, `facoltative` | 1 → 0..1, 1..* → 0..* |
| `unique` | `unico`, `unica`, `unici`, `uniche` | seguito dall'ambito, se c'è |
| `assignedBySystem` | `assegnato dal sistema`, `assegnata dal sistema`, `assegnati dal sistema`, `assegnate dal sistema` | |
| `format` | `formato` | |
| `partOf` | `che fanno parte`, `che fa parte` | |
| `aliases` | `detto anche`, `detta anche`, `detti anche`, `dette anche` | |
| `plural` | `plurale:` | |

La relazione inversa è implicita ("i Prestiti della Copia").

### ValueType — tipo di valore

| Valore | Parola chiave (it) | Note |
|---|---|---|
| `text` | `testo` | |
| `longText` | `testo lungo` | |
| `integer` | `numero intero` | |
| `decimal` | `numero decimale` | |
| `amount` | `importo` | richiede le convenzioni Valuta e Arrotondamento importi |
| `percentage` | `percentuale` | |
| `quantity` | `quantità in <unità>` | |
| `date` | `data` | |
| `time` | `ora` | |
| `instant` | `momento` | |
| `duration` | `durata` | in giorni richiede la convenzione Calendario |
| `boolean` | `sì/no` | |
| `document` | `documento` | |
| `image` | `immagine` | |
| `choice` | `uno tra: …` | |

Più i tipi standard di dominio (`indirizzo email`, `codice fiscale`, `IBAN`, …). Ognuno con
i propri limiti facoltativi (`di al più N caratteri`, `da N a M`, `con 2 decimali`, `di tipo
pdf`).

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

| Valore | Parola chiave (it) | Note |
|---|---|---|
| `copula` | `è`, `sono` | Derivation, NamedCondition |
| `when` | `quando` | NamedCondition |
| `constraint` | `deve`, `devono`, `non può`, `non possono`, `non è mai`, `non sono mai`, `sempre` | Constraint |
| `change` | `cambia`, `cambiare` | Constraint di tipo `change` |
| `expectation` | `si attende che` | Expectation |

Un vincolo vale per tutte le azioni, in qualunque modulo sia scritto. Un'attesa non rifiuta
nessuna azione.

### Property — proprietà

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `statement` | voce di `Proprietà:` | 1 | testo | si verifica, non si impone (WRN05) |

## 5. Comportamento

### Action — azione

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `who` | `Chi:` | 1..* | → Actor, con condizione | fonte di verità dei permessi; `chiunque` |
| `requires` | `Richiede:` | 0..* | → Input | |
| `when` | `Quando:` | 0..* | → Precondition | ordinate: vale il primo rifiuto |
| `effects` | `Effetto:` | 0..* | → Effect | atomici: tutti o nessuno; senza effetti serve `returns` (ERR19) |
| `returns` | `Restituisce:` | 0..1 | testo con `{segnaposto}` | un elemento, un valore o un testo composto (`il testo "Ciao, {Nome}!"`) |
| `examples` | `## Esempi` | 0..* | → Example | WRN01 se mancano |

| Valore | Parola chiave (it) | Note |
|---|---|---|
| `anyone` | `chiunque` | in `Chi:`: ogni attore |
| `performer` | `che esegue` | dopo il nome di un attore: l'elemento che corrisponde a chi esegue |

### Input — ingresso

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `type` | voce di `Richiede:` / `Riceve:` | 1 | → Concept, Value, ValueType | `i dati di un Y` = gli attributi non assegnati di Y |
| `cardinality` | come negli attributi | 1 | cardinalità | |
| `alias` | `detto X` | 0..1 | → Term | obbligatorio con due ingressi dello stesso tipo |
| `rejectionMessage` | `, altrimenti "…"` | 0..1 | testo | rifiuto per ingresso mancante o non valido (uno solo per i due casi); un testo vale senza spazi iniziali e finali, e vuoto è mancante |

| Valore | Parola chiave (it) | Note |
|---|---|---|
| `alias` | `detto`, `detta`, `detti`, `dette` | seguito dal nome dell'ingresso |

### Precondition — precondizione

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `condition` | voce di `Quando:` | 1 | testo | |
| `rejectionMessage` | `, altrimenti "…"` | 0..1 | testo | WRN02 se manca |

| Valore | Parola chiave (it) | Note |
|---|---|---|
| `otherwise` | `altrimenti` | introduce il messaggio di rifiuto, anche nei vincoli e negli attributi |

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


Le parole che riconoscono la sottoclasse; quelle che aprono la frase si cercano prima.

| Valore | Parola chiave (it) | Note |
|---|---|---|
| `request` | `si chiede` | `Request`, seguito da `toArticle`, `ofArticle` e `with` (Grammar) |
| `expect` | `si attende che` | `Expect` |
| `create` | `si crea` | `Create`, seguito da un articolo indeterminativo e dal concetto |
| `delete` | `si elimina` | `Delete` |
| `send` | `si invia` | `Send` |
| `record` | `si registra` | `Record` |
| `add` | `si aggiunge` | `Add` |
| `remove` | `si toglie` | `Remove` |
| `set` | `diventa` | `Set`, seguito dal valore |
| `increase` | `aumenta di` | `Increase` |
| `decrease` | `diminuisce di` | `Decrease` |

### Reaction — reazione

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `trigger` | `Quando:` | 0..1 | → Event | |
| `schedule` | `Ogni giorno alle …`, `Ogni N minuti` | 0..1 | testo | una delle due |
| `forEach` | `Per ogni …:` | 0..1 | testo | |
| `effects` | `Effetto:` o l'elenco dopo `Per ogni` | 1..* | → Effect | |

| Valore | Parola chiave (it) | Note |
|---|---|---|
| `scheduleUnit` | `giorno`, `settimana`, `mese` | dopo `every` (Grammar), o un numero |

`Event`: `{si crea un X, si elimina un X, lo Stato di un X diventa s, un attributo di un X
cambia, una condizione diventa vera}`.

### Procedure — procedimento

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `receives` | `Riceve:` | 0..* | → Input | |
| `returns` | `Restituisce:` | 1 | → ValueType, Concept, Value | |
| `steps` | `Passi:` | 1..* | testo | `Sia` introduce nomi locali; nessun effetto |

| Valore | Parola chiave (it) | Note |
|---|---|---|
| `let` | `Sia` | apre un passo che introduce un nome locale |

### Query — interrogazione

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `who` | `Chi:` | 1..* | → Actor | |
| `receives` | `Riceve:` | 0..* | → Input | |
| `lists` | `Elenca:` | 1 | testo | |
| `orderedBy` | `Ordinati per:` / `senza ordine garantito` | 1 | testo | ERR08 se manca |
| `forEach` | `Per ognuno:` | 0..* | testo, oppure → Query (`come <Interrogazione>`) | |

## 6. Interazione

### Actor — attore

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `is` | `È:` | 0..1 | → Concept | l'attore è un elemento di quel concetto; serve per usarlo come dato (ERR17) |
| `specializes` | `È un:` | 0..1 | → Actor | può e vede tutto ciò che può e vede l'attore esteso; eredita `is` |
| `sees` | `Vede:` | 0..* | testo | visibilità dei dati |

### Screen — schermata

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `for` | `Per:` | 1..* | → Actor | |
| `about` | `Riguarda:` | 0..1 | → Concept | |
| `initial` | `Iniziale:` | 0..1 | sì/no | |
| `shows` | `Mostra:` | 1..* | testo con `{segnaposto}` | `il risultato di <Azione>`: ciò che ha restituito l'ultima esecuzione da qui (WRN11) |
| `allows` | `Permette:` | 0..* | → Action, Query, Navigation | con `(solo un X)`; con una Confirmation |
| `remembers` | `Ricorda:` | 0..* | testo | che cosa si conserva e fino a quando |

| Valore | Parola chiave (it) | Note |
|---|---|---|
| `navigate` | `andare a`, `andare alla`, `tornare a`, `tornare alla` | `Navigation`, seguito dalla schermata |

`Navigation`: `andare a <Schermata>`. Vincoli: ogni attore ha una schermata iniziale e ogni
schermata è raggiungibile (WRN08), contando anche la convenzione Comandi sempre disponibili.
L'aspetto non sta qui: sta nelle Window dei layout.

### Confirmation — conferma

Parte di una voce di `Permette:`.

| Proprietà | Parola chiave (it) | Card. | Tipo | Note |
|---|---|---|---|---|
| `text` | `con conferma "…"` | 0..1 | testo con segnaposto | o `text` o `warnings` |
| `condition` | `se …` dopo il testo | 0..1 | condizione | senza, la conferma si chiede sempre |
| `warnings` | `con conferma degli avvisi:` | 0..* | → Warning | si chiede se almeno un avviso vale |
| `choices` | `con le scelte "…" e "…"` | 0..2 | testo | senza, conferma e rinuncia nella lingua dell'interfaccia |

| Valore | Parola chiave (it) | Note |
|---|---|---|
| `withConfirmation` | `con conferma` | seguito dal testo tra virgolette |
| `withWarnings` | `con conferma degli avvisi` | |
| `withChoices` | `con le scelte` | |
| `if` | `se` | condizione della conferma o di un avviso |

`Warning`: voce `"testo", se <condizione>`.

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
| `name` | `### <nome>` in `## Esempi` | 1 | testo | unico nel modulo (ERR16) |
| `givenFrom` | `Dato: come in "<nome>"` | 0..1 | → Example | dello stesso modulo; lo stato si eredita (ERR16) |
| `given` | `Dato:` (o `…, e inoltre:`) | 0..* | testo | mondo chiuso |
| `when` | `Quando:` | 0..1 | testo | `esegue <Azione> con …` |
| `then` | `Allora:` | 0..* | testo | anche `rifiutata con "…"`; assente con una tabella di casi |
| `table` | tabella Markdown | 0..1 | tabella | di calcolo (senza `Quando:`); di risultato (dopo `Allora:`: l'elenco atteso); o di casi: segnaposto `<Colonna>` in `Dato:`/`Quando:` e colonna `Allora` (ERR15) |

| Valore | Parola chiave (it) | Note |
|---|---|---|
| `sameAs` | `come in` | `givenFrom` |
| `andAlso` | `e inoltre:` | dopo `come in "<nome>"` |
| `executes` | `esegue` | in `Quando:` |
| `rejected` | `rifiutata`, `rifiutato` | in `Allora:`, seguito da `with` e dal messaggio |
| `returned` | `restituisce` | in `Allora:`, seguito da ciò che l'azione restituisce (ERR19 se non restituisce niente) |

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

| Valore | Parola chiave (it) | Note |
|---|---|---|
| `allScreens` | `tutte le schermate` | criterio di `appliesTo` |
| `screensWithAbout` | `le schermate con` | criterio di `appliesTo`, seguito dall'etichetta di `Screen.about` |

Vincoli: ogni schermata ricade in almeno una Window di ogni layout (WRN09); una Window non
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

## 11. Diagnostica

### Diagnostic — parole della diagnostica

Le parole di una lingua che il controllo deterministico cerca nel testo del programma (03
§12). Non sono parole chiave: non si scrivono, si evitano o si riconoscono.

| Valore | Parola chiave (it) | Note |
|---|---|---|
| `pronoun` | `esso`, `essa`, `essi`, `esse`, `suo`, `sua`, `suoi`, `sue` | ERR01, solo i pronomi che non possono essere articoli |
| `vagueWord` | `spesso`, `rapidamente`, `circa`, `molti`, `molte`, `di solito`, `se possibile`, `eventualmente` | ERR07 |
| `rangeStart` | `tra`, `fra` | ERR03: `tra X e Y` |
| `rangeJoin` | `e` | ERR03 |
| `rangeBound` | `(inclusi)`, `(esclusi)` | ERR03 |
| `ruleVerb` | `deve`, `devono`, `non può`, `non possono` | WRN06, in una descrizione |
| `dayUnit` | `giorni` | ERR12, convenzione `calendar` |
| `amountWord` | `importo`, `importi` | ERR12, convenzioni `currency` e `amountRounding` |

## 12. Grammatica

### Grammar — parole di raccordo

Le parole della lingua che le forme delle frasi usano attorno ai termini. Il parser le legge
da qui: nessuna è scritta nel codice degli strumenti.

| Valore | Parola chiave (it) | Note |
|---|---|---|
| `indefiniteArticle` | `un`, `uno`, `una`, `un'` | cardinalità 1 negli attributi |
| `definiteArticle` | `il`, `lo`, `la`, `l'`, `i`, `gli`, `le` | |
| `of` | `di` | `di <capacità>`, senza articolo |
| `ofArticle` | `di`, `del`, `della`, `dello`, `dell'`, `dei`, `degli`, `delle` | |
| `toArticle` | `al`, `alla`, `allo`, `all'`, `ai`, `agli`, `alle` | |
| `and` | `e` | coordinazione di nomi |
| `with` | `con` | |
| `every` | `ogni` | anche le pianificazioni (`Ogni giorno …`) |
| `new` | `nuovo`, `nuova` | |
| `as` | `come` | `Per ognuno: come <Interrogazione>` |
| `yes` | `sì` | valore sì/no |
| `period` | `il periodo dal <A> al <B>` | periodo fra due momenti o date, fine esclusa (03 §2.4) |
| `overlaps` | `si sovrappone a`, `si sovrappongono` | confronto fra periodi |
| `contains` | `contiene` | confronto fra periodi |
| `within` | `è nel periodo` | un momento dentro un periodo |
| `inflectionEnding` | `a`, `e`, `i`, `o`, `u`, `à`, `è`, `é`, `ì`, `í`, `ò`, `ó`, `ù`, `ú` | si tolgono dalla fine di una parola per confrontarla: `Socio` e `Soci`, `Copia` e `Copie` hanno la stessa chiave |
| `stemDrop` | `ch`, `gh` | dopo, se la parola finisce così, si toglie l'ultima lettera: `Banca` e `Banche` |
| `pluralEnding` | `o>i`, `io>i`, `a>e`, `a>i`, `e>i`, `ca>che`, `ga>ghe`, `co>chi`, `go>ghi`, `cia>ce`, `gia>ge` | plurali regolari (singolare>plurale): due nomi con la stessa chiave sono lo stesso termine solo se ogni parola è uguale, è il plurale regolare dell'altra o è un plurale dichiarato; altrimenti è ERR18 (`Saluta` e `Saluto`) |

## 13. Da definire

- `Parameter` (parametro modificabile, dubbio B14) e i dati iniziali.
- La serializzazione dell'ontologia e della forma canonica (dubbio H3): le tabelle di questo
  file sono già leggibili da uno strumento, ma uno schema formale (JSON Schema o simile)
  andrà derivato da qui.
- Il lessico di un'altra lingua (es. inglese), come colonna in più accanto a quella italiana.
