# Modulo: Saluti

Il saluto a chi scrive il proprio nome.

# Attore: Visitatore

Chiunque apra il programma.

# Azione: Saluta

Chi: un Visitatore.

Richiede:
- un Nome (testo di al più 50 caratteri)

Quando:
- il Nome non è vuoto, altrimenti "Scrivi il tuo nome."

Restituisce: il testo "Ciao, {Nome}!".

## Esempi

### Saluto
Quando: un Visitatore esegue Saluta con Nome "Anna".
Allora: restituisce "Ciao, Anna!".

### Nome vuoto
Quando: un Visitatore esegue Saluta con Nome "".
Allora: rifiutata con "Scrivi il tuo nome."
