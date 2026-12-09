# Modulo: Soci

I soci iscritti e il personale della biblioteca.

# Concetto: Socio

Una persona iscritta alla biblioteca, che può prendere libri in prestito.

Ha:
- un Numero di tessera (testo, formato "T-" e un numero progressivo di almeno 5 cifre), unico, assegnato dal sistema
- un Nome (testo di al più 100 caratteri)
- un Cognome (testo di al più 100 caratteri)
- un Indirizzo email (indirizzo email), unico
- un Telefono (numero di telefono), facoltativo
- una Data di iscrizione (data), assegnata dal sistema
- uno Stato

Identificato da: Nome e Cognome.

Stati: attivo, sospeso, cessato.
Stato iniziale: attivo.
Stati finali: cessato.

Regole:
- Il Numero di tessera di un nuovo Socio è il successivo al più alto già assegnato; il primo è "T-00001".
- La Data di iscrizione di un nuovo Socio è oggi.

# Attore: Bibliotecario

Personale della biblioteca. Gestisce catalogo, soci e prestiti.

# Attore: Socio

È: un Socio.

Vede:
- il Catalogo
- solo i propri Prestiti

# Azione: Iscrivi socio

Chi: un Bibliotecario.

Richiede:
- un Nome
- un Cognome
- un Indirizzo email
- un Telefono, facoltativo

Quando:
- nessun Socio ha lo stesso Indirizzo email, altrimenti "Esiste già un socio con questo indirizzo email."

Effetto:
- si crea un Socio con i dati richiesti e Data di iscrizione oggi

Restituisce: il Socio creato.

## Esempi

### Iscrizione
Dato:
- oggi è 2026-02-01
- un Socio "Anna Bianchi" con Numero di tessera "T-00041"
Quando: un Bibliotecario esegue Iscrivi socio con Nome "Mario", Cognome "Rossi",
Indirizzo email "mario.rossi@example.org".
Allora:
- esiste un Socio "Mario Rossi" attivo, con Numero di tessera "T-00042" e Data di iscrizione 2026-02-01

### Indirizzo email già usato, scritto in modo diverso
Dato:
- un Socio "Anna Bianchi" con Indirizzo email "anna.bianchi@example.org"
Quando: un Bibliotecario esegue Iscrivi socio con Nome "Anna", Cognome "Bianchi",
Indirizzo email " Anna.Bianchi@Example.org".
Allora: rifiutata con "Esiste già un socio con questo indirizzo email."

# Azione: Sospendi socio

Chi: un Bibliotecario.

Richiede:
- un Socio

Quando:
- il Socio è attivo, altrimenti "Il socio non è attivo."

Effetto:
- lo Stato del Socio diventa sospeso

## Esempi

### Sospensione
Dato: un Socio "Mario Rossi" attivo.
Quando: un Bibliotecario esegue Sospendi socio con Socio "Mario Rossi".
Allora: lo Stato del Socio "Mario Rossi" è sospeso.

### Socio già sospeso
Dato: un Socio "Mario Rossi" sospeso.
Quando: un Bibliotecario esegue Sospendi socio con Socio "Mario Rossi".
Allora: rifiutata con "Il socio non è attivo."

# Azione: Riattiva socio

Chi: un Bibliotecario.

Richiede:
- un Socio

Quando:
- il Socio è sospeso, altrimenti "Il socio non è sospeso."

Effetto:
- lo Stato del Socio diventa attivo

## Esempi

### Riattivazione
Dato: un Socio "Mario Rossi" sospeso.
Quando: un Bibliotecario esegue Riattiva socio con Socio "Mario Rossi".
Allora: lo Stato del Socio "Mario Rossi" è attivo.

### Socio cessato
Dato: un Socio "Mario Rossi" cessato.
Quando: un Bibliotecario esegue Riattiva socio con Socio "Mario Rossi".
Allora: rifiutata con "Il socio non è sospeso."

# Azione: Cessa socio

Chi: un Bibliotecario.

Richiede:
- un Socio

Quando:
- il Socio non è cessato, altrimenti "Il socio è già cessato."

Effetto:
- lo Stato del Socio diventa cessato

> Nota: un socio con prestiti ancora aperti non può cessare. La regola sta nel modulo
> Prestiti, che conosce i prestiti; vale anche per questa azione (vedi Prestiti, Regole).

## Esempi

### Cessazione
Dato: un Socio "Mario Rossi" sospeso.
Quando: un Bibliotecario esegue Cessa socio con Socio "Mario Rossi".
Allora: lo Stato del Socio "Mario Rossi" è cessato.

### Socio già cessato
Dato: un Socio "Mario Rossi" cessato.
Quando: un Bibliotecario esegue Cessa socio con Socio "Mario Rossi".
Allora: rifiutata con "Il socio è già cessato."

# Interrogazione: Elenco soci

Chi: un Bibliotecario.

Riceve: un testo di ricerca, facoltativo.

Elenca: i Soci il cui Cognome o Numero di tessera contiene il testo di ricerca;
tutti i Soci se il testo di ricerca manca.
Ordinati per: Cognome, alfabetico; poi Nome, alfabetico.
Per ognuno:
- il Nome e il Cognome
- il Numero di tessera
- lo Stato
