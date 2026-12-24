# Decisioni della release

Una voce per scelta. Una decisione cambia solo se cambia il punto che la motiva, o se lo
chiede l'utente.

Stato: confermate dall'utente il 2026-12-24.

## D-01 Un servizio in cloud senza server, con i dati in un solo oggetto

Scelta: Cloudflare Workers per le pagine e le richieste; un solo Durable Object con SQLite
conserva i dati del gruppo ed esegue le azioni.
Motivo: Dove gira: "in cloud, senza server da gestire"; Vincoli: "costo mensile il più basso
possibile" (il piano gratuito comprende i Durable Object con SQLite, con limiti giornalieri molto
sopra l'uso di 20 persone); programma: le azioni sono atomiche e i vincoli valgono sempre.
Alternative scartate:
- database in cloud separato: due genitori che prendono insieme l'ultimo posto vanno gestiti a
  mano; nell'oggetto unico le azioni passano una alla volta.
- una macchina sempre accesa: ha un costo e va mantenuta.
Conseguenze: serve un account Cloudflare dell'utente; superati i limiti giornalieri il servizio
si ferma fino al giorno dopo.

## D-02 JavaScript senza librerie, dominio separato dal cloud

Scelta: dominio in JavaScript semplice, che parla con SQLite attraverso un adattatore; due
adattatori, uno per il Durable Object e uno per `node:sqlite`, con cui girano i test e la prova
sul proprio computer.
Motivo: Priorità: "costo, poi semplicità di manutenzione".
Alternative scartate:
- un framework: dipendenze da aggiornare per quattro schermate.
- provare solo con lo strumento di Cloudflare: va installato, e i test sarebbero più lenti.
Conseguenze: per provare basta Node.js 24; lo strumento `wrangler` serve solo per pubblicare.

## D-03 Accesso con un collegamento personale

Scelta: ogni Genitore ha un collegamento segreto; aprirlo una volta collega quel dispositivo.
Aggiunto un Genitore, la schermata Gruppo mostra a chi l'ha aggiunto il collegamento da
inoltrare. Nei dati si conserva solo l'impronta del segreto.
Motivo: Utenti: "ciascuna con il proprio accesso"; programma: Fuori perimetro "modo di accedere al
sistema (dipende dal profilo)" e "inviare avvisi e messaggi".
Alternative scartate:
- indirizzo email e password: il programma non conosce l'email; servirebbero altri dati e schermate.
- una parola d'ordine comune e la scelta del nome: chiunque potrebbe agire per un altro.
Conseguenze: chi ha il collegamento agisce come quel Genitore; se si perde, lo rifà chi ha
installato, con uno strumento della release.

## D-04 Prima famiglia caricata all'installazione

Scelta: uno strumento della release crea la prima Famiglia con il suo Genitore e ne dà il
collegamento.
Motivo: programma: Aggiungi famiglia la esegue un Genitore, quindi il primo non può nascere da
un'azione (deciso dall'utente nell'intervista, `draft/idea.md`).
Alternative scartate: nessuna.

## D-05 Una pagina sola, pensata prima per il telefono

Scelta: HTML, CSS e JavaScript senza librerie grafiche; le quattro schermate hanno ciascuna il
proprio indirizzo. Le azioni non eseguibili si vedono disattivate, con il motivo.
Motivo: Vincoli: "nessuna app da installare: si usa dal browser"; Utenti: "da computer o
telefono"; convenzione "Azioni non eseguibili: mostrate come non disponibili".
Alternative scartate:
- una libreria di componenti: peso e aggiornamenti per poche tabelle e moduli.
Conseguenze: dopo ogni azione la schermata si rilegge; le modifiche degli altri si vedono
riaprendo o tornando sulla pagina.
