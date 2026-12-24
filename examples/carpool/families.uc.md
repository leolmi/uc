# Modulo: Famiglie

Le famiglie del gruppo, con i genitori e i figli.

# Concetto: Famiglia

Ha:
- un Nome (testo di al più 50 caratteri), unico, altrimenti "Scrivi un nome di famiglia non ancora usato, al più 50 caratteri."

Identificato da: Nome.

# Concetto: Genitore

Chi organizza i viaggi e può guidare.

Ha:
- una Famiglia
- un Nome (testo di al più 50 caratteri), unico per Famiglia, altrimenti "Scrivi un nome non ancora usato in famiglia, al più 50 caratteri."

Identificato da: Nome, Nome della Famiglia.

# Concetto: Figlio

Chi va agli allenamenti e ha bisogno di un passaggio.

Ha:
- una Famiglia
- un Nome (testo di al più 50 caratteri), unico per Famiglia, altrimenti "Scrivi un nome non ancora usato in famiglia, al più 50 caratteri."

Identificato da: Nome, Nome della Famiglia.

# Attore: Genitore

Un genitore di una delle famiglie del gruppo.

È: un Genitore.

# Azione: Aggiungi famiglia

La famiglia nasce con il primo genitore, che poi aggiunge gli altri e i figli.

Chi: un Genitore.

Richiede:
- un Nome della famiglia (testo di al più 50 caratteri), altrimenti "Scrivi un nome di famiglia non ancora usato, al più 50 caratteri."
- un Nome del genitore (testo di al più 50 caratteri), altrimenti "Scrivi il nome del genitore, al più 50 caratteri."

Effetto:
- si crea una Famiglia con Nome il Nome della famiglia
- si crea un Genitore con Famiglia la Famiglia creata, Nome il Nome del genitore

Restituisce: la Famiglia creata.

## Esempi

### Nuova famiglia
Dato:
- un Genitore "Carla" della Famiglia "Rossi"
Quando: il Genitore "Carla" esegue Aggiungi famiglia con Nome della famiglia "Bianchi" e Nome del genitore "Dario".
Allora:
- esiste una Famiglia "Bianchi"
- esiste un Genitore "Dario" della Famiglia "Bianchi"

### Nome di famiglia non valido
Dato:
- un Genitore "Carla" della Famiglia "Rossi"
Quando: il Genitore "Carla" esegue Aggiungi famiglia con Nome della famiglia <Nome> e Nome del genitore "Dario".

| Nome | Allora |
|---|---|
| "" | rifiutata con "Scrivi un nome di famiglia non ancora usato, al più 50 caratteri." |
| "rossi" | rifiutata con "Scrivi un nome di famiglia non ancora usato, al più 50 caratteri." |

### Famiglia senza genitore
Dato:
- un Genitore "Carla" della Famiglia "Rossi"
Quando: il Genitore "Carla" esegue Aggiungi famiglia con Nome della famiglia "Bianchi" e Nome del genitore "".
Allora: rifiutata con "Scrivi il nome del genitore, al più 50 caratteri."

# Azione: Aggiungi genitore

Chi: un Genitore.

Richiede:
- un Nome (testo di al più 50 caratteri), altrimenti "Scrivi un nome non ancora usato in famiglia, al più 50 caratteri."

Effetto:
- si crea un Genitore con Famiglia la Famiglia del Genitore che esegue, Nome il Nome

Restituisce: il Genitore creato.

## Esempi

### Secondo genitore
Dato:
- un Genitore "Carla" della Famiglia "Rossi"
Quando: il Genitore "Carla" esegue Aggiungi genitore con Nome "Enrico".
Allora: esiste un Genitore "Enrico" della Famiglia "Rossi"

### Genitore già presente
Dato:
- un Genitore "Carla" della Famiglia "Rossi"
Quando: il Genitore "Carla" esegue Aggiungi genitore con Nome "Carla".
Allora: rifiutata con "Scrivi un nome non ancora usato in famiglia, al più 50 caratteri."

# Azione: Aggiungi figlio

Chi: un Genitore.

Richiede:
- un Nome (testo di al più 50 caratteri), altrimenti "Scrivi un nome non ancora usato in famiglia, al più 50 caratteri."

Effetto:
- si crea un Figlio con Famiglia la Famiglia del Genitore che esegue, Nome il Nome

Restituisce: il Figlio creato.

## Esempi

### Primo figlio
Dato:
- un Genitore "Carla" della Famiglia "Rossi"
Quando: il Genitore "Carla" esegue Aggiungi figlio con Nome "Luca".
Allora: esiste un Figlio "Luca" della Famiglia "Rossi"

### Figlio senza nome
Dato:
- un Genitore "Carla" della Famiglia "Rossi"
Quando: il Genitore "Carla" esegue Aggiungi figlio con Nome "".
Allora: rifiutata con "Scrivi un nome non ancora usato in famiglia, al più 50 caratteri."

# Azione: Togli figlio

Per un figlio che lascia la squadra.

Chi: un Genitore.

Richiede:
- un Figlio

Quando:
- la Famiglia del Figlio è la Famiglia del Genitore che esegue, altrimenti "Puoi decidere solo per i tuoi figli."

Effetto:
- si elimina il Figlio

## Esempi

### Un figlio lascia la squadra
Dato:
- un Genitore "Carla" della Famiglia "Rossi"
- un Figlio "Luca" della Famiglia "Rossi"
Quando: il Genitore "Carla" esegue Togli figlio con Figlio "Luca".
Allora: non esiste un Figlio "Luca" della Famiglia "Rossi"

### Figlio di un'altra famiglia da togliere
Dato:
- un Genitore "Carla" della Famiglia "Rossi"
- un Figlio "Sara" della Famiglia "Bianchi"
Quando: il Genitore "Carla" esegue Togli figlio con Figlio "Sara".
Allora: rifiutata con "Puoi decidere solo per i tuoi figli."
