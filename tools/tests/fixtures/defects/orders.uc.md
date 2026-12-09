# Modulo: Ordini

Ordini dei clienti.

Usa: Magazzino.

# Concetto: Cliente

Chi ordina. Ogni cliente deve avere un indirizzo.

Ha:
- un Nome (testo), unico
- un Codice cliente (testo), assegnato dal sistema

Regole:
- Il Nome del Cliente non può cambiare dopo la creazione.

# Concetto: Ordine

Ha:
- un Cliente
- un Importo (importo)
- uno Stato

Stati: aperto, spedito, annullato.
Stato iniziale: aperto.

Regole:
- Un Ordine è grande quando il suo Importo è tra 100 e 500.
- Un Ordine si spedisce spesso entro un giorno.

# Interrogazione: Elenco ordini

Chi: un Commesso.

Elenca: gli Ordini aperti.

# Azione: Annulla ordine

Effetto:
- lo Stato dell'Ordine diventa annullato

Richiede:
- un Ordine

Chi: un Commesso.

Quando:
- l'Ordine è aperto

# Attore: Commesso

Chi lavora al banco.

# Azione: Apri ordine

Chi: un Commesso.

Richiede:
- un Cliente
- un Importo (importo)

Effetto:
- si crea un Ordine con il Cliente e l'Importo

Restituisce: l'Ordine creato.

Richede: niente.

## Esempi

### Ordine semplice
Dato:
- un Cliente "Rossi"
Quando: un Commesso esegue Apri ordine con Cliente "Rossi" e Importo <Importo>.

| Importo | Sconto |
|---|---|
| 10 € | 0 |

### Ordine semplice
Dato: come in "Ordine inesistente".
Quando: un Commesso esegue Apri ordine con Cliente "Rossi" e Importo 5 €.
Allora: esiste un Ordine del Cliente "Rossi" con Fattura.
