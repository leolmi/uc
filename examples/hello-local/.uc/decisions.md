# Decisioni della release

Una voce per scelta. Una decisione cambia solo se cambia il punto che la motiva, o se lo
chiede l'utente.

## D-01 Python, solo libreria standard

Scelta: Python 3, senza dipendenze esterne.
Motivo: Vincoli: "nessun costo", "si avvia con un solo comando"; Priorità: semplicità.
Alternative scartate:
- Node.js con un framework: richiede di installare pacchetti.
- un eseguibile compilato: più semplice da avviare, ma da ricostruire a ogni modifica.
Conseguenze: sul computer serve Python 3.8 o successivo.

## D-02 Pagina web servita in locale

Scelta: un piccolo servizio HTTP su `127.0.0.1` (porta libera) che apre il browser.
Motivo: Dove gira: "sul computer di chi lo usa, senza server e senza collegamento a internet".
Alternative scartate:
- finestra nativa (tkinter): più difficile da provare dall'esterno, aspetto meno curabile.
Conseguenze: il servizio risponde solo dal computer stesso; si chiude con Ctrl+C.

## D-03 Nessun accesso

Scelta: nessun riconoscimento di chi usa il programma.
Motivo: Vincoli: "nessun account e nessun accesso"; programma: Fuori perimetro "riconoscere chi
usa il programma"; il Visitatore è chiunque.
Alternative scartate: nessuna.

## D-04 Nessuna persistenza

Scelta: niente dati salvati.
Motivo: programma: Fuori perimetro "conservare i nomi o i saluti".
Alternative scartate: nessuna.
