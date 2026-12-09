# Precedenti e lezioni

UC non nasce dal nulla: l'idea di descrivere il software in modo leggibile e
indipendente dalla tecnologia è vecchia quanto l'informatica. Che cosa è cambiato è
l'esistenza di un'AI capace di colmare la distanza tra la descrizione e il codice.

| Precedente | Che cosa voleva | Che cosa ci insegna |
|---|---|---|
| **COBOL** (1959) | Codice simile all'inglese, leggibile dai manager | Somigliare alla lingua non basta: COBOL descriveva il *come* (record, file, cicli) con parole inglesi. UC deve descrivere solo il *cosa*. |
| **SQL** (1974) | Dire *quali* dati, non *come* trovarli | Il dichiarativo funziona ed è sopravvissuto 50 anni. Le interrogazioni UC ne riprendono lo spirito. |
| **Model Driven Architecture** (OMG, 2001) — PIM/PSM | Modello indipendente dalla piattaforma, trasformato in modello specifico e poi in codice | È l'idea di UC quasi alla lettera. Ha fallito per: modelli UML pesanti e illeggibili ai non tecnici, generatori rigidi, impossibilità di esprimere il comportamento fine, codice generato da ritoccare a mano. UC scommette che testo + AI superino questi limiti. |
| **Executable UML / Action languages** | Modelli UML eseguibili | Il comportamento richiede un linguaggio d'azione: finisce per essere un linguaggio di programmazione con un'altra sintassi. Rischio da evitare (vedi Procedimento). |
| **Gherkin / BDD** (Cucumber, 2008) | Esempi in linguaggio naturale come test eseguibili | Funziona molto bene per gli esempi (UC li adotta) e la localizzazione delle parole chiave è un modello. Limite: gli esempi da soli non definiscono il sistema. |
| **Attempto Controlled English** e altri linguaggi naturali controllati | Inglese con grammatica ristretta, traducibile in logica | Dimostra che si può eliminare l'ambiguità; mostra anche che una grammatica troppo stretta frustra chi scrive. |
| **Inform 7** | Narrativa interattiva scritta in inglese naturale | Programmi in prosa leggibile sono possibili e piacevoli in un dominio ristretto; fuori dal dominio, la "naturalezza" diventa ambigua. |
| **Alloy, TLA+, Z** | Specifiche formali verificabili | La verifica delle proprietà è preziosa (UC la riprende), ma la notazione è per specialisti. |
| **Domain-Driven Design** | Linguaggio ubiquo condiviso tra esperti e sviluppatori | Il vocabolario del dominio come fondamento: è la base dei termini definiti di UC. |
| **Low-code / no-code** | Applicazioni senza programmare | Velocità, ma legame stretto con una piattaforma: l'opposto dell'invarianza di UC. |
| **Reverse engineering** (decompilatori, analisi di binari; per esempio skill per agenti AI come claude-reverse-engineering-skill) | Capire come funziona un software di cui non si ha il sorgente | Metodo da riprendere: ogni risultato con le sue coordinate, provenienza dichiarata (letto, ricostruito, osservato, dedotto), ipotesi e verifica, output grandi su file. Differenza: procede per domande mirate, mentre l'estrazione UC deve coprire tutto e risalire fino al significato di dominio. |
| **Spec-driven development con AI** (spec-kit, OpenSpec, …) | Specifica prima, poi piano e codice generati dall'AI | Il precedente più vicino. Differenza: lì la specifica è un documento di partenza, poi il codice diventa la verità; in UC il programma resta la verità e il codice è sempre derivato. |

## Che cosa cambia oggi

1. **L'AI legge il linguaggio naturale**: non serve più che la grammatica sia del tutto
   chiusa per essere interpretabile; basta che sia **non ambigua**, e l'ambiguità residua
   si può far emergere con domande e parafrasi.
2. **L'AI scrive codice su qualunque stack**: il generatore non è più un insieme di
   modelli rigidi da mantenere per ogni piattaforma.
3. **L'AI può verificare**: generare test dagli esempi, cercare controesempi alle proprietà,
   confrontare due realizzazioni.

Il rischio, opposto a quello di MDA, è la **troppa flessibilità**: un'AI che colma i vuoti
in silenzio. Per questo i principi P2 (un solo significato) e P5 (nessuna ambiguità
silenziosa) sono il cuore di UC.
