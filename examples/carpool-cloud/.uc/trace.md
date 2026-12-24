# Tracciabilità

Una riga per ogni elemento di `uc.py index <progetto> --md`, nel suo ordine (programma e
moduli compresi, layout e profili no).
I percorsi sono relativi alla radice della release.

| Elemento | Realizzato in | Provato da |
|---|---|---|
| Program:Passaggi | package.json (versione), README.md, src/service.js, src/local.js, src/worker.js, wrangler.jsonc | tests/other.test.js: Cloudflare simulato |
| Module:Famiglie | src/domain.js, src/schema.js, tools/admin.js (D-04) | tests/other.test.js: Installazione |
| Concept:Famiglia | src/domain.js, src/schema.js | tests/examples.test.js: gli esempi di Aggiungi famiglia |
| Concept:Genitore | src/domain.js, src/schema.js | tests/examples.test.js: gli esempi di Aggiungi genitore |
| Concept:Figlio | src/domain.js, src/schema.js | tests/examples.test.js: gli esempi di Aggiungi figlio |
| Actor:Genitore | src/service.js (accesso, D-03) | tests/other.test.js: Accesso |
| Action:Aggiungi famiglia | src/domain.js, public/app.js | tests/examples.test.js: Nuova famiglia, Nome di famiglia non valido, Famiglia senza genitore |
| Action:Aggiungi genitore | src/domain.js, public/app.js | tests/examples.test.js: Secondo genitore, Genitore già presente |
| Action:Aggiungi figlio | src/domain.js, public/app.js | tests/examples.test.js: Primo figlio, Figlio senza nome |
| Action:Togli figlio | src/domain.js, public/app.js | tests/examples.test.js: Un figlio lascia la squadra, Figlio di un'altra famiglia da togliere |
| Module:Allenamenti | src/domain.js, src/schema.js | tests/examples.test.js |
| Concept:Allenamento | src/domain.js, src/schema.js | tests/examples.test.js: gli esempi di Aggiungi allenamento |
| Action:Aggiungi allenamento | src/domain.js, public/app.js | tests/examples.test.js: Allenamento del martedì, Fine prima dell'inizio, Allenamento senza luogo |
| Action:Modifica allenamento | src/domain.js, public/app.js | tests/examples.test.js: Nuovo orario |
| Action:Elimina allenamento | src/domain.js, public/app.js | tests/examples.test.js: Allenamento che non si fa più |
| Module:Viaggi | src/domain.js, src/schema.js, src/time.js | tests/other.test.js: Regole che nessun esempio copre |
| Concept:Viaggio | src/domain.js, src/schema.js | tests/examples.test.js: Un allenamento con viaggi organizzati non si elimina, Un allenamento con viaggi organizzati non si modifica; tests/properties.test.js |
| Concept:Fermata | src/domain.js, src/schema.js | tests/properties.test.js |
| Concept:Esonero | src/domain.js, src/schema.js | tests/examples.test.js: gli esempi di Rinuncia al passaggio |
| Value:Corsa | src/domain.js, src/schema.js (colonne di ride e waiver) | tests/other.test.js: l'andata si chiude all'inizio, il ritorno alla fine |
| Action:Offri auto | src/domain.js, public/app.js | tests/examples.test.js: Primo genitore che si offre, Offerta dopo quella di Dario, Posti che non bastano per i propri figli, Due auto dello stesso genitore |
| Action:Ritira auto | src/domain.js, public/app.js | tests/examples.test.js: Chi guida non può più, Auto di un altro genitore, Ritiro a corsa chiusa |
| Action:Fai salire | src/domain.js, public/app.js | tests/examples.test.js: Sara sale con Carla, Auto piena, Figlio già su un'auto, Figlio che non ha bisogno del passaggio, Figlio di un'altra famiglia da far salire, Salita a corsa chiusa |
| Action:Fai scendere | src/domain.js, public/app.js | tests/examples.test.js: Sara lascia l'auto di Carla, Figlio di un'altra famiglia da far scendere, Discesa a corsa chiusa |
| Action:Fissa orario | src/domain.js, public/app.js | tests/examples.test.js: Orari dell'andata, Orari del ritorno, Orario fissato da chi non guida, Orario a corsa chiusa |
| Action:Rinuncia al passaggio | src/domain.js, public/app.js | tests/examples.test.js: Al ritorno lo prendo io, Rinunce non accettate, Rinuncia ripetuta |
| Action:Richiedi passaggio | src/domain.js, public/app.js | tests/examples.test.js: Il passaggio serve di nuovo, Richiesta per il figlio di un altro, Richiesta a corsa chiusa |
| Reaction:Figlio tolto | src/domain.js | tests/examples.test.js: Il posto di un figlio tolto si libera |
| Reaction:Allenamento eliminato | src/domain.js | tests/examples.test.js: I viaggi passati si eliminano con l'allenamento |
| Query:Settimana | src/domain.js | tests/examples.test.js: Una settimana |
| Module:Interazione | public/index.html, public/app.js, public/style.css | prova dal vivo |
| Screen:Settimana | src/domain.js, public/app.js | tests/other.test.js: Schermate (dati); prova dal vivo |
| Screen:Dettaglio corsa | src/domain.js, public/app.js | tests/other.test.js: Schermate (dati); prova dal vivo |
| Screen:Allenamenti | src/domain.js, public/app.js | tests/other.test.js: Schermate (dati); prova dal vivo |
| Screen:Gruppo | src/domain.js, public/app.js | tests/other.test.js: Schermate (dati); prova dal vivo |
