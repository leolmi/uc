# Modulo: Magazzino

Articoli in magazzino.

Usa: Ordini.

# Concetto: Articolo

Ha:
- un Codice (testo), unico

# Concetto: Movimento

Ha:
- un Articolo
- un Commesso
- una Quantità (numero intero)

# Azione: Scarica articolo

Chi: un Commesso.

Richiede:
- un Articolo
- una Quantità (numero intero)

Quando:
- la Quantità è almeno 1, altrimenti "La quantità non è valida."
- la Quantità non supera 100, altrimenti "La giacenza non basta."

Effetto:
- si crea un Movimento con Articolo l'Articolo, Commesso il Commesso che esegue, Quantità la Quantità

## Esempi

### Scarico non valido
Dato: un Articolo "A-1".
Quando: un Commesso esegue Scarica articolo con Articolo "A-1" e Quantità 0.
Allora: rifiutata con "La quantità non è valida."
