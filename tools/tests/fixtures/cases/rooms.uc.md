# Modulo: Sale

Le sale riunioni e le prenotazioni.

# Concetto: Sala

Ha:
- un Nome (testo), unico
- una Capienza (numero intero)

Identificato da: Nome.

# Concetto: Prenotazione

Ha:
- una Sala
- un Inizio (momento)
- una Fine (momento)
- un Numero di persone (numero intero)

Regole:
- La Durata di una Prenotazione è la Fine meno l'Inizio.
- Una Prenotazione è lunga quando la Durata è più di 4 ore.
- La Fine di una Prenotazione deve essere dopo l'Inizio, altrimenti "La fine deve seguire l'inizio."
- Il Numero di persone di una Prenotazione non può superare la Capienza della Sala,
  altrimenti "La sala è troppo piccola."

# Attore: Impiegato

Chi prenota le sale.

# Azione: Prenota sala

Chi: un Impiegato.

Richiede:
- una Sala
- un Inizio (momento)
- una Fine (momento)
- un Numero di persone (numero intero)

Effetto:
- si crea una Prenotazione con i dati richiesti

Restituisce: la Prenotazione creata.

## Esempi

### Sala piccola
Dato:
- una Sala "Blu" con Capienza 4
Quando: un Impiegato esegue Prenota sala con Sala "Blu", Inizio 2026-05-04 10:00, Fine
2026-05-04 11:00 e Numero di persone 3.
Allora: esiste una Prenotazione della Sala "Blu".

### Persone e orari
Dato: come in "Sala piccola".
Quando: un Impiegato esegue Prenota sala con Sala "Blu", Inizio 2026-05-04 10:00, Fine <Fine>
e Numero di persone <Persone>.

| Fine | Persone | Allora |
|---|---|---|
| 2026-05-04 11:00 | 4 | esiste una Prenotazione della Sala "Blu" |
| 2026-05-04 11:00 | 5 | rifiutata con "La sala è troppo piccola." |
| 2026-05-04 09:00 | 2 | rifiutata con "La fine deve seguire l'inizio." |

### Sala piena di un'altra
Dato: come in "Sala piccola", e inoltre:
- una Sala "Rossa" con Capienza 10
Quando: un Impiegato esegue Prenota sala con Sala "Rossa", Inizio 2026-05-04 10:00, Fine
2026-05-04 11:00 e Numero di persone 8.
Allora: esiste una Prenotazione della Sala "Rossa".
