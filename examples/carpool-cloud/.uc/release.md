# Release: carpool-cloud

Progetto: ../carpool
Programma: Passaggi 0.1
Versione UC: 0.1
Profilo: profiles/small-team.profile.uc.md
Layout: nessuno: aspetto deciso dalla release
Realizzata il: 2026-12-24
Stato: da completare (aspetto da approvare, L-01 aperta, mai eseguita su Cloudflare)
Controllo del programma: 0 errori, 0 avvisi, 0 di formato
Conferme: decisioni confermate dall'utente il 2026-12-24

## Verifica

- Esempi: 56 su 56 superati (ogni riga di una tabella di casi conta uno)
- Proprietà: 2 su 2 (12 sequenze casuali di 40 azioni, sempre le stesse)
- Altre prove, non derivate da esempi: 23 su 23 (accesso, installazione, valori limite,
  chiusura, ordinamenti, dati delle schermate, fuso orario, Cloudflare simulato)
- Prova dal vivo: servizio in locale, nel browser a 375 px e a 1100 px, con due Genitori:
  ingresso dal collegamento, tutte e quattro le schermate, tutte e 14 le azioni, rifiuti,
  conferme, dati non inviati
- La prova dal vivo ha trovato un difetto della Settimana (figli a bordo illeggibili),
  corretto: i test automatici non coprono `public/app.js`
- Non verificato: esecuzione su Cloudflare (nulla è pubblicato; `src/worker.js` provato solo
  con un ambiente simulato, `wrangler.jsonc` e `public/_headers` mai usati); telefono vero;
  altri browser; più dispositivi insieme

## Lacune lasciate aperte

- L-01 Modifica allenamento: cambiando il Giorno, il programma non dice che cosa accade ai
  Viaggi passati e agli Esoneri del giorno vecchio. Nel frattempo restano nei dati, ma la
  Settimana non li mostra.

## Testi della release

Dove il programma non ha un testo:

- valori mancanti o non validi: "Scegli il giorno.", "Indica l'ora di inizio.", "Indica l'ora
  di fine.", "Indica l'orario.", "Scegli la corsa.", "Indica il lunedì della settimana."
- elementi tolti nel frattempo da un altro Genitore: "Questo figlio non è più nel gruppo.",
  "Questo allenamento non c'è più.", "Quest'auto non c'è più.", "Questo figlio non è più
  sull'auto.", "Questa rinuncia non c'è più."
- accesso e installazione: "Per entrare apri il tuo collegamento personale.", "Collegamento
  personale di …", "Mandalo solo a questa persona: serve per entrare e non si vedrà più.",
  "Copia", "Copiato.", "Copia non riuscita: seleziona il testo.", "Il gruppo ha già una
  famiglia: le altre si aggiungono dal programma.", "Genitore non trovato."
- schermate: "orario da fissare", "Nessuno", "Settimana precedente", "Settimana seguente",
  "Conferma", "Annulla", "I dati che hai scritto e non inviato andranno persi. Continuare?",
  "Collegamento non riuscito: riprova.", "Qualcosa non ha funzionato: riprova."

## Dettagli grafici locali

- Una colonna centrata larga al più 44rem, carattere di sistema, riquadri arrotondati.
- Verde per collegamenti e pulsanti, arancio per avvisi e rifiuti; tema chiaro o scuro
  secondo il dispositivo.
- Il nome della Famiglia segue quello della persona, più piccolo e grigio.

## Approvazione dell'aspetto

In attesa dell'utente.
