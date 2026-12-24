# Release: hello-local

Progetto: ../hello
Programma: Saluti 0.2 (realizzata alla 0.1, evoluta: `changes/0.1-0.2/`)
Versione UC: 0.1
Profilo: profiles/personal-local.profile.uc.md
Layout: nessuno: aspetto deciso dalla release
Realizzata il: 2026-12-11
Controllo del programma: 0 errori, 0 avvisi, 0 di formato
Conferme: realizzata senza domande né conferme (sessione non interattiva): non confermati il
progetto (passo 4), le lacune (passo 3) e l'aspetto (passo 9).

## Verifica

Alla 0.2 (2026-12-11):

- Esempi: 4 su 4 superati ("Saluto"; "Nome vuoto o di soli spazi", 2 righe; "Spazi intorno
  al nome")
- Proprietà: 0 su 0
- Altre prove, non derivate da esempi: 5 su 5 (lunghezza del Nome; pagina e azione dal
  servizio locale)
- Prova dal vivo: avvio con `python app.py 8765`, pagina Benvenuto (200), Saluta con
  Nome "  Leo " dal servizio: "Ciao, Leo!"; con "  ": rifiutata
- Non verificato: la pagina nel browser (inserimento, pulsante, messaggio di rifiuto)

## Lacune lasciate aperte

Nessuna. L-01 (spazi intorno al Nome) chiusa alla 0.2.

## Testi della release

- Titolo della pagina ed etichette: "Benvenuto" (nome della schermata), "Nome" (ingresso),
  "Saluta" (azione): dal programma, nessun testo nuovo.

## Dettagli grafici locali

- Una colonna centrata larga al più 28rem, carattere di sistema; saluto in corpo grande,
  rifiuto in rosso sotto il campo.

## Approvazione dell'aspetto

in attesa
