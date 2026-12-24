# Modifica 0.1 → 0.2

Programma: Saluti, da 0.1 a 0.2
Aperta il: 2026-12-11
Stato: verificata
Conferme: piano non mostrato prima di applicarlo (sessione non interattiva, compito chiesto
dall'utente: "portare examples/hello-local/ a 0.2 con uc-evolve").

La differenza è in `delta.md`.

## Elementi cambiati

### Action:Saluta — cambiato

Che cosa cambia: il messaggio dell'ingresso Nome diventa "Scrivi il tuo nome, al più 50
caratteri." (per mancante e non valido); il Nome vale senza spazi iniziali e finali (esempio
nuovo "Spazi intorno al nome", 03 §6.1), anche per il controllo di lunghezza.
File: greetings.py
Test: aggiunto "Spazi intorno al nome"; aggiornato "Nome vuoto o di soli spazi" (2 righe, testo
del rifiuto).

### Program:Saluti — cambiato

Che cosa cambia: versione 0.2; nuovo profilo noto "Pubblico, in rete", che questa release non
realizza.
File: app.py (VERSION)
Test: nessuno.

### Profilo Personale, locale — cambiato

Che cosa cambia: `Programma:` senza versione. Nessuna decisione dipende da quella riga: D-01…D-04
restano.

## Elementi da rivedere

| Elemento | Esito |
|---|---|
| Screen:Benvenuto | non cambia: il rifiuto arriva dal servizio e si mostra com'è |
| Profilo Personale, locale | non cambia (sopra) |

## Migrazione dei dati

Non serve: la release non conserva dati (D-04).

## Lacune e decisioni

- L-01 chiusa: il programma ora dice che `"  Anna "` dà `"Ciao, Anna!"`.
- Decisioni: nessuna toccata.

## Esito

- Test prima della modifica: 8 su 8
- Test dopo: 9 su 9 (di cui esempi 4 su 4)
- Test esistenti cambiati: `test_other.py` `test_51_caratteri` e `test_nome_mancante`, testo
  del rifiuto, per "Richiede: cambiato" di Saluta.
- Conseguenze cambiate di decisioni: nessuna
- Prova dal vivo: `python app.py 8765`, pagina (200), Saluta con `"  Leo "` → "Ciao, Leo!",
  con `"  "` → rifiutata con il messaggio nuovo. Non provata la pagina nel browser.
- File toccati fuori dalla traccia: nessuno
- Notato e non fatto: il campo della pagina ha `maxlength="50"` sul testo grezzo; un Nome di 50
  caratteri con spazi intorno non si può scrivere, pur essendo valido.
