# Modulo: Allenamenti

Gli allenamenti della squadra, uguali ogni settimana.

Usa: Famiglie.

# Concetto: Allenamento

Ha:
- un Giorno (uno tra: lunedì, martedì, mercoledì, giovedì, venerdì, sabato, domenica)
- un Luogo (testo di al più 100 caratteri), altrimenti "Scrivi il luogo, al più 100 caratteri."
- un Inizio (ora)
- una Fine (ora)

Identificato da: Giorno, Inizio, Luogo.

Regole:
- La Fine di un Allenamento deve essere dopo l'Inizio, altrimenti "La fine deve essere dopo l'inizio."

# Azione: Aggiungi allenamento

Chi: un Genitore.

Richiede:
- i dati di un Allenamento

Effetto:
- si crea un Allenamento con i dati indicati

Restituisce: l'Allenamento creato.

## Esempi

### Allenamento del martedì
Dato:
- un Genitore "Carla" della Famiglia "Rossi"
Quando: il Genitore "Carla" esegue Aggiungi allenamento con Giorno martedì, Luogo "Palestra Nord", Inizio 17:30 e Fine 19:00.
Allora: esiste un Allenamento con Giorno martedì, Luogo "Palestra Nord", Inizio 17:30 e Fine 19:00

### Fine prima dell'inizio
Dato:
- un Genitore "Carla" della Famiglia "Rossi"
Quando: il Genitore "Carla" esegue Aggiungi allenamento con Giorno martedì, Luogo "Palestra Nord", Inizio 17:30 e Fine 17:00.
Allora: rifiutata con "La fine deve essere dopo l'inizio."

### Allenamento senza luogo
Dato:
- un Genitore "Carla" della Famiglia "Rossi"
Quando: il Genitore "Carla" esegue Aggiungi allenamento con Giorno martedì, Luogo "", Inizio 17:30 e Fine 19:00.
Allora: rifiutata con "Scrivi il luogo, al più 100 caratteri."

# Azione: Modifica allenamento

Chi: un Genitore.

Richiede:
- un Allenamento
- i dati di un Allenamento

Effetto:
- il Giorno dell'Allenamento diventa il Giorno indicato
- il Luogo dell'Allenamento diventa il Luogo indicato
- l'Inizio dell'Allenamento diventa l'Inizio indicato
- la Fine dell'Allenamento diventa la Fine indicata

## Esempi

### Nuovo orario
Dato:
- un Genitore "Carla" della Famiglia "Rossi"
- un Allenamento "Palestra Nord" con Giorno martedì, Inizio 17:30 e Fine 19:00
Quando: il Genitore "Carla" esegue Modifica allenamento con Allenamento "Palestra Nord", Giorno martedì, Luogo "Palestra Nord", Inizio 18:00 e Fine 19:30.
Allora:
- l'Inizio dell'Allenamento "Palestra Nord" è 18:00
- la Fine dell'Allenamento "Palestra Nord" è 19:30

# Azione: Elimina allenamento

Chi: un Genitore.

Richiede:
- un Allenamento

Effetto:
- si elimina l'Allenamento

## Esempi

### Allenamento che non si fa più
Dato:
- un Genitore "Carla" della Famiglia "Rossi"
- un Allenamento "Palestra Nord" con Giorno martedì, Inizio 17:30 e Fine 19:00
Quando: il Genitore "Carla" esegue Elimina allenamento con Allenamento "Palestra Nord".
Allora: non esiste un Allenamento "Palestra Nord"
