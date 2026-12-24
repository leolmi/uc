# Compiti

Ricavati il 2026-12-24 da `idea.md` e dal programma 0.1, **non raccontati dall'utente**: i
racconti, la frequenza e le condizioni sono supposizioni da confermare. Forma e domande in
`skills/uc-new/guides/tasks.md`.

## Sapere come viaggia mio figlio

Chi: un Genitore.
Risultato: sa con chi va, con chi torna e a che ora deve farsi trovare pronto.
Quanto spesso e in che condizioni: ogni giorno di allenamento, dal telefono, di fretta.

Racconto:
1. Sa quale allenamento c'è oggi; deve scoprire auto e orario dei propri figli.
2. Non decide nulla: legge.
3. Può mancare il passaggio, o l'orario: allora si dà da fare o sente chi guida.

## Trovare un passaggio per mio figlio

Chi: un Genitore.
Risultato: suo figlio ha un posto in ogni corsa della settimana in cui gli serve.
Quanto spesso e in che condizioni: una volta a settimana, per tutte le corse insieme.

Racconto:
1. Deve scoprire in quali corse suo figlio è senza passaggio e quali auto hanno posto.
2. Decide su quale auto farlo salire, corsa per corsa.
3. Può non esserci posto: allora guida lui, o aspetta che un altro si offra.
4. Può cambiare idea e spostarlo su un'altra auto.

## Offrirsi di guidare

Chi: un Genitore.
Risultato: la sua auto è disponibile, con i propri figli già a bordo.
Quanto spesso e in che condizioni: una o due volte a settimana, insieme al compito precedente.

Racconto:
1. Deve scoprire quali corse non hanno abbastanza posti, e magari a chi toccherebbe.
2. Decide quali corse fare e quanti figli può portare.
3. Può essersi già offerto un altro; può sbagliare il numero di posti, o doverlo cambiare.

## Preparare il giro

Chi: un Genitore che guida.
Risultato: ogni figlio a bordo ha un orario, e chi guida sa chi passare a prendere.
Quanto spesso e in che condizioni: il giorno prima o il giorno stesso, poi alla partenza.

Racconto:
1. Deve scoprire chi ha a bordo, e che cosa è cambiato dall'ultima volta.
2. Decide un orario per ciascuno.
3. Può salire o scendere qualcuno dopo che gli orari sono fissati.

## Dire che mio figlio non viene

Chi: un Genitore.
Risultato: suo figlio non è più da portare e il posto è libero.
Quanto spesso e in che condizioni: ogni tanto, all'ultimo momento (malattia).

Racconto:
1. Sa il giorno in cui suo figlio manca.
2. Decide se non serve l'andata, il ritorno o entrambi.
3. Può guarire e aver bisogno di nuovo del passaggio.

## Rinunciare a guidare

Chi: un Genitore che guida.
Risultato: la sua auto non c'è più, e le famiglie dei figli a bordo lo sanno.
Quanto spesso e in che condizioni: di rado, ma con urgenza.

Racconto:
1. Sa quale corsa non può più fare; deve scoprire chi lascia a piedi.
2. Decide di ritirarsi.
3. Può non esserci un'altra auto: gli altri devono accorgersene in tempo.

## Tenere aggiornati allenamenti e gruppo

Chi: un Genitore.
Risultato: giorni, luoghi, orari, famiglie e figli corrispondono alla realtà.
Quanto spesso e in che condizioni: a inizio stagione, poi di rado e con calma.

Racconto:
1. Sa che cosa è cambiato.
2. Decide che cosa aggiungere, correggere o togliere.
3. Può cambiare un allenamento per cui ci sono già viaggi, o saltarne uno solo.

---

# Cammini sulle schermate della versione 0.1

Percorsi il 2026-12-24. Nella versione 0.2 sono corrette le voci da P1 a P5 (deciso dall'utente
il 2026-12-24) e sono decise P6 e P7. L'esito è in fondo.

| Compito | Cammino | Decisioni | Da sistemare |
|---|---|---|---|
| Sapere come viaggia mio figlio | Settimana | nessuna | P1 |
| Trovare un passaggio | per ogni corsa: Settimana → Dettaglio corsa → Fai salire → Settimana | Viaggio, Figlio | P1, P2, P3 |
| Offrirsi di guidare | per ogni corsa: Settimana → Dettaglio corsa → Offri auto → Settimana | posti | P2, P3, P4, P7 |
| Preparare il giro | Settimana → Dettaglio corsa → Fissa orario, per ogni Fermata | un Orario per figlio | P5 |
| Dire che mio figlio non viene | per ogni verso: Settimana → Dettaglio corsa → Rinuncia al passaggio → Settimana | Figlio | P2, P3 |
| Rinunciare a guidare | Settimana → Dettaglio corsa → Ritira auto | conferma | P1 |
| Allenamenti e gruppo | Settimana → Allenamenti, oppure Gruppo | i dati | P6 |

Ogni azione e ogni schermata serve almeno un compito, e ogni compito, com'è raccontato, si può
svolgere, tranne cambiare i posti offerti (P4) e saltare un solo allenamento (P6).

**P1 — I propri figli non si distinguono.** La Settimana mostra tutte le corse e tutti i figli;
l'avviso dice "Qualcuno è senza passaggio", non se è il proprio. Riguarda il compito più
frequente e l'unico segnale che resta quando un'auto si ritira, dato che gli avvisi inviati sono
fuori perimetro. Proposta: un avviso con il nome quando è senza passaggio un Figlio della
Famiglia del Genitore che esegue.

**P2 — Si organizza la settimana una corsa per volta.** Con due allenamenti sono quattro corse:
quattro giri fra Settimana e Dettaglio corsa. Anche l'assenza per una giornata, che
`idea.md` prevede per "andata, ritorno o entrambi", chiede due giri. Proposta: permettere Fai
salire, Offri auto e Rinuncia al passaggio anche dalla Settimana, per ciascuna Corsa.

**P3 — Al ritorno, quale settimana?** Il programma dice che la Settimana si apre su quella di
oggi e non ha `Ricorda:`. Chi organizza la prossima tornerebbe ogni volta a quella corrente. La
release `carpool-cloud` torna alla settimana della Corsa: ha deciso bene, ma da sola; un'altra
release potrebbe fare diversamente. Proposta: scriverlo nel programma.

**P4 — I posti offerti non si cambiano.** Per correggere un numero sbagliato si deve ritirare
l'auto, e tutti i figli a bordo restano senza passaggio. Proposta: un'azione Cambia posti, mai
sotto il numero delle Fermate.

**P5 — Chi guida non si accorge dei cambi.** "Orario da fissare" compare solo in Dettaglio corsa.
Se un figlio sale dopo, dalla Settimana si vede al più un Orario che manca, senza avviso.
Proposta: nella Settimana, un avviso per chi guida se una Fermata del suo Viaggio non ha Orario.

**P6 — Un allenamento che salta una volta sola.** Si può solo eliminare l'Allenamento, cioè
tutte le settimane, ed è rifiutato se ci sono viaggi; il rifiuto non dice in quali corse, e ogni
auto la può ritirare solo chi la guida. Decisione dell'utente: serve la sospensione di una data?

**P7 — A chi tocca?** Chi ha guidato di recente si ricostruisce solo sfogliando le settimane
passate. Decisione dell'utente: serve vederlo, o ci si accorda a voce?

Per il layout, non per il programma: Dettaglio corsa serve cinque compiti diversi con sette
azioni (dieci nella 0.2). Le azioni di chi guida e quelle di chi cerca un passaggio andrebbero separate, ciascuna
accanto all'auto o al figlio a cui si riferisce.

# Cammini nella versione 0.2

| Compito | Cammino | Che cosa è cambiato |
|---|---|---|
| Sapere come viaggia mio figlio | Settimana | un avviso con il nome del figlio senza passaggio (P1) |
| Trovare un passaggio | Settimana → Fai salire, per ogni corsa | non si lascia la Settimana (P2) |
| Offrirsi di guidare | Settimana → Offri auto, per ogni corsa | come sopra (P2); per correggere i posti, Dettaglio corsa → Cambia posti (P4) |
| Preparare il giro | Settimana → Dettaglio corsa → Fissa orario | un avviso nella Settimana se manca l'orario di un figlio di un'altra famiglia (P5) |
| Dire che mio figlio non viene | Settimana → Rinuncia al passaggio, andata e ritorno | un solo giro (P2) |
| Rinunciare a guidare | Settimana → Dettaglio corsa → Ritira auto | le famiglie dei figli a bordo vedono l'avviso con il nome (P1) |
| Allenamenti e gruppo | come prima; per saltare un giorno, Settimana → Dettaglio corsa → Annulla allenamento | si annulla una sola data, e si può ripristinare (P6) |

Da Dettaglio corsa si torna alla settimana della Corsa (P3). Per sapere a chi tocca: Settimana →
Gruppo, che mostra le corse guidate da ogni famiglia nelle ultime 4 settimane (P7).

Decisioni dell'utente (2026-12-24): P6, si annulla una data e le auto già offerte si tolgono, dopo
una conferma; P7, un conteggio nella schermata Gruppo, che informa soltanto.

Per il layout: la Settimana ora ha tre azioni in più per ogni corsa. Se fossero tutte in vista la
affollerebbero, a danno del compito più frequente, che è solo leggere: vanno mostrate a
richiesta, sulla corsa scelta.
