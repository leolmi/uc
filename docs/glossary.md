# Glossario

| Termine | Significato |
|---|---|
| **Programma UC** | Il testo, in uno o più file, che definisce il significato di un software. Invariante rispetto alla tecnologia. |
| **`uc.md`** | Il punto d'ingresso di ogni programma UC: identità, intento, ordine di lettura, convenzioni e garanzie di progetto. Nome fisso. |
| **Intento** | La parte di `uc.md` che dice quale problema il software risolve, per chi, e che cosa è fuori perimetro. |
| **Profilo di realizzazione** | Il testo che descrive il contesto d'uso (utenti, scala, piattaforme, vincoli, collegamenti, priorità). Uno per contesto. |
| **Progetto UC** | Il programma con i suoi layout e profili: l'unica fonte di verità. Lo sviluppatore lavora solo qui. |
| **Release** (realizzazione) | Il software eseguibile generato da programma, un profilo e un layout: `.uc/`, codice, test, rilascio. Derivata e rigenerabile. |
| **`.uc/`** | La cartella di una release con le versioni di programma, profilo e layout da cui deriva e le scelte proprie della release. |
| **Layout** | Una soluzione grafica completa del programma, indipendente dai componenti; un progetto ne può avere più d'uno. |
| **Finestra** | Nel layout, un tipo di finestra: dà l'impronta (disposizione) a tutte le schermate simili. |
| **Materiali** | Mockup, immagini, video di un layout: di riferimento, non normativi. |
| **Bozza** (`draft/`) | I materiali con cui l'autore ha descritto l'idea prima del programma (testi, schizzi, mockup) e i compiti raccontati nell'intervista (`tasks.md`): fonte dell'intento, non normativi. |
| **Promozione** | Riportare nel layout (o nel programma) un dettaglio deciso in una release, perché valga per tutte. |
| **Ontologia del linguaggio** | Il metamodello di UC: classi, proprietà, vincoli, con identificatori in inglese e un lessico per ogni lingua ([07-ontology.md](07-ontology.md)). |
| **Lessico** | La corrispondenza fra le parole chiave di una lingua e gli identificatori dell'ontologia. |
| **Interpretazione / forma canonica** | La traduzione strutturata e non ambigua del programma, indipendente dalla lingua naturale. |
| **`uc.lock`** | Il file che congela l'interpretazione, le convenzioni applicate e le risposte alle lacune. |
| **Parafrasi canonica** | La riformulazione di una frase del programma ottenuta dalla forma canonica, usata per verificare che l'AI abbia capito. |
| **Lacuna** | Un punto che il programma non determina. Va chiesto all'autore o risolto con una convenzione dichiarata. |
| **Convenzione** | Una risposta data una volta per tutto il progetto a una domanda ricorrente (fuso, valuta, arrotondamenti…). |
| **Termine definito** | Una parola o locuzione del dominio dichiarata nel programma e scritta con l'iniziale maiuscola. |
| **Clausola** | Parte normativa di una dichiarazione, introdotta da un'etichetta (`Ha:`, `Quando:`, …). |
| **Descrizione** | Prosa non normativa: aiuta a capire, non determina il comportamento. |
| **Concetto** | Cosa del dominio con identità. |
| **Valore** | Dato composto senza identità. |
| **Regola** | Derivazione, condizione nominata, vincolo o attesa. |
| **Vincolo** | Regola che non può mai essere violata: le azioni che la violerebbero sono rifiutate. |
| **Proprietà** | Affermazione che deve seguire dalle regole; viene verificata, non imposta. |
| **Funzionalità** | Che cosa fa il sistema: raccoglie sotto un nome le azioni, le interrogazioni, le reazioni e i servizi esposti che la compongono. Organizza la lettura, senza valore sul comportamento. |
| **Compito** | Che cosa ottiene un attore usando il software, con le azioni e le interrogazioni che gli servono; non nomina schermate. Come la Funzionalità, senza valore sul comportamento. |
| **Azione** | Operazione richiesta da un attore, con precondizioni, effetti ed esiti. |
| **Reazione** | Operazione che il sistema compie da solo quando accade un fatto o a un'ora stabilita. |
| **Procedimento** | Calcolo descritto a passi, senza effetti. |
| **Interrogazione** | Domanda sui dati con risultato e ordinamento definiti. |
| **Attore** | Persona o sistema che interagisce con il software. |
| **Schermata** | Ciò che un attore vede e può fare in un punto dell'interazione, senza indicazioni d'aspetto. |
| **Storico** | Clausola di un concetto: se ne conserva ogni versione, con chi, quando e perché è cambiata. |
| **Concetto custodito** | Concetto conservato da un sistema esterno (`Custodito da:`): il programma ne conosce alcuni attributi e regole e agisce su di esso tramite il sistema. |
| **Attesa** | Regola che il programma conosce ma che decide un sistema esterno (`Si attende che …`); un suo mancato rispetto è un esito del sistema, non un rifiuto del programma. |
| **Disposizione** | Struttura visiva di una Finestra del layout (regioni, ordine, importanza, adattamento), senza dettagli grafici. |
| **Stile** | Identità visiva di un layout: colori, caratteri, forme, densità, tono. |
| **Percorso** | Sequenza guidata di passi che l'utente compie per arrivare a un risultato. |
| **Contratto vincolato** | Forma tecnica esatta di un servizio, allegata al programma perché altri sistemi ne dipendono. |
| **Servizio esposto** | Funzione offerta ad altri sistemi, senza protocollo. |
| **Sistema esterno** | Sistema con cui il software collabora, descritto come insieme di capacità astratte. |
| **Esempio** | Caso concreto Dato/Quando/Allora; diventa un test in ogni realizzazione. Una tabella di casi ne raccoglie più d'uno che differiscono solo per alcuni valori. |
| **Garanzia** | Requisito di qualità che fa parte del significato (non perdere dati, registrare le azioni…). |
| **Estrazione** | Traduzione di un software esistente in programma UC. |
| **Equivalenza (E1–E5)** | Livelli a cui due realizzazioni dello stesso programma devono comportarsi allo stesso modo. |
| **Profilo "così com'è"** | Il contesto d'uso del software originale, ricavato durante l'estrazione. |
| **Mappa di tracciabilità** | Corrispondenza tra elementi del programma estratto e punti del codice originale. |
| **Comportamento incerto** | In un'estrazione, comportamento del software originale che potrebbe essere voluto o essere un difetto. |
