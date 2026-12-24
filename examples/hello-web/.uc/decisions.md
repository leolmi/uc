# Decisioni della release

Una voce per scelta. Una decisione cambia solo se cambia il punto che la motiva, o se lo
chiede l'utente.

## D-01 Pagina statica, azione eseguita nel browser

Scelta: solo file statici; Saluta si esegue nel browser del Visitatore.
Motivo: Dove gira: "in cloud, senza server da gestire"; Vincoli: "nessun costo, o il più basso
possibile"; Dati: "nessuno da conservare".
Alternative scartate:
- funzione in cloud chiamata dalla pagina: costi e manutenzione in più, senza che il programma
  ne abbia bisogno (nessun dato, nessun permesso da far valere).
Conseguenze: il nome non lascia il dispositivo; si pubblica copiando `site/`.

## D-02 HTML e JavaScript senza librerie né compilazione

Scelta: script semplici, caricati dalla pagina; test con il solo Node.js (`node --test`).
Motivo: Priorità: "costo, poi semplicità"; Vincoli: "nessuna app da installare".
Alternative scartate:
- un framework per interfacce: dipendenze e compilazione per una sola schermata.
- moduli JavaScript: la pagina non si aprirebbe più direttamente dal file.
Conseguenze: serve un browser recente; Node.js serve solo per i test.

## D-03 Nessun accesso

Scelta: nessun riconoscimento di chi usa il programma.
Motivo: Vincoli: "nessun account e nessun accesso"; programma: Fuori perimetro "riconoscere chi
usa il programma"; il Visitatore è chiunque.
Alternative scartate: nessuna.

## D-04 Nessuna persistenza

Scelta: niente dati salvati, né in rete né nel browser; il nome non entra nell'indirizzo.
Motivo: programma: Fuori perimetro "conservare i nomi o i saluti".
Alternative scartate: nessuna.

## D-05 Il campo non blocca oltre i 50 caratteri

Scelta: il campo Nome accetta testi più lunghi; il limite lo fa valere Saluta, contando i
caratteri senza gli spazi intorno.
Motivo: programma: il Nome non valido è rifiutato con il suo messaggio (linguaggio §6.1).
Alternative scartate:
- `maxlength` sul campo: taglierebbe in silenzio un testo incollato e conterebbe anche gli
  spazi intorno.

## D-06 Servizio di pubblicazione non scelto

Scelta: la release non dipende da un servizio in particolare e non è pubblicata.
Motivo: basta qualunque servizio di pagine statiche; la scelta e l'account sono dell'utente.
Alternative scartate: nessuna.
