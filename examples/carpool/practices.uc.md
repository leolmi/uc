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

# Concetto: Annullamento

Dice che in un giorno preciso l'allenamento salta: una festa, la palestra chiusa. Nelle altre
settimane resta.

Ha:
- un Allenamento
- una Data (data)

Identificato da: Allenamento, Data.

Regole:
- Un Allenamento non può avere due Annullamenti nella stessa Data, altrimenti "L'allenamento di questo giorno è già annullato."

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
- per ogni Annullamento dell'Allenamento si elimina l'Annullamento
- si elimina l'Allenamento

## Esempi

### Allenamento che non si fa più
Dato:
- un Genitore "Carla" della Famiglia "Rossi"
- un Allenamento "Palestra Nord" con Giorno martedì, Inizio 17:30 e Fine 19:00
Quando: il Genitore "Carla" esegue Elimina allenamento con Allenamento "Palestra Nord".
Allora: non esiste un Allenamento "Palestra Nord"

# Azione: Annulla allenamento

L'allenamento di un solo giorno salta.

Chi: un Genitore.

Richiede:
- un Allenamento
- una Data (data)

Quando:
- il giorno della settimana della Data è il Giorno dell'Allenamento, altrimenti "In questa data l'allenamento non c'è."
- adesso è prima dell'Inizio dell'Allenamento nella Data, altrimenti "Questo allenamento è già cominciato."
- la Data è al più 28 giorni dopo oggi, altrimenti "Si organizzano solo le prossime 4 settimane."

Effetto:
- si crea un Annullamento con Allenamento l'Allenamento, Data la Data

Restituisce: l'Annullamento creato.

## Esempi

### Un martedì di festa
Dato:
- adesso è 2027-01-10 12:00
- un Genitore "Carla" della Famiglia "Rossi"
- un Allenamento "Palestra Nord" con Giorno martedì, Inizio 17:30 e Fine 19:00
Quando: il Genitore "Carla" esegue Annulla allenamento con Allenamento "Palestra Nord" e Data <Data>.

| Data | Allora |
|---|---|
| 2027-01-12 | esiste un Annullamento di "Palestra Nord" con Data 2027-01-12 |
| 2027-01-13 | rifiutata con "In questa data l'allenamento non c'è." |
| 2027-01-05 | rifiutata con "Questo allenamento è già cominciato." |
| 2027-02-09 | rifiutata con "Si organizzano solo le prossime 4 settimane." |

### Giorno già annullato
Dato: come in "Un martedì di festa", e inoltre:
- un Annullamento di "Palestra Nord" con Data 2027-01-12
Quando: il Genitore "Carla" esegue Annulla allenamento con Allenamento "Palestra Nord" e Data 2027-01-12.
Allora: rifiutata con "L'allenamento di questo giorno è già annullato."

# Azione: Ripristina allenamento

L'allenamento annullato si fa di nuovo. Le auto tolte non tornano: chi guida si offre ancora.

Chi: un Genitore.

Richiede:
- un Annullamento

Quando:
- adesso è prima dell'Inizio dell'Allenamento dell'Annullamento nella Data dell'Annullamento, altrimenti "Questo allenamento è già cominciato."

Effetto:
- si elimina l'Annullamento

## Esempi

### Si fa di nuovo
Dato: come in "Giorno già annullato".
Quando: il Genitore "Carla" esegue Ripristina allenamento con l'Annullamento di "Palestra Nord" con Data 2027-01-12.
Allora: non esiste nessun Annullamento

### Ripristino tardivo
Dato: come in "Giorno già annullato", e inoltre:
- adesso è 2027-01-12 17:30
Quando: il Genitore "Carla" esegue Ripristina allenamento con l'Annullamento di "Palestra Nord" con Data 2027-01-12.
Allora: rifiutata con "Questo allenamento è già cominciato."
