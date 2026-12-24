# Modulo: Saluti

Il saluto a chi scrive il proprio nome.

# Attore: Visitatore

Chiunque apra il programma.

# Azione: Saluta

Chi: un Visitatore.

Richiede:
- un Nome (testo di al più 50 caratteri), altrimenti "Scrivi il tuo nome."

Restituisce: il testo "Ciao, {Nome}!".

## Esempi

### Saluto
Quando: un Visitatore esegue Saluta con Nome "Anna".
Allora: restituisce "Ciao, Anna!".

### Nome vuoto o di soli spazi
Quando: un Visitatore esegue Saluta con Nome <Nome>.

| Nome | Allora |
|---|---|
| "" | rifiutata con "Scrivi il tuo nome." |
| "   " | rifiutata con "Scrivi il tuo nome." |
