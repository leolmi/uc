# Modulo: Catalogo

I libri e le loro copie fisiche.

Usa: Soci.

# Concetto: Libro

Un titolo presente nel catalogo, indipendentemente da quante copie fisiche ne esistono.

Ha:
- un Codice ISBN (codice ISBN), unico
- un Titolo (testo di al più 300 caratteri)
- uno o più Autori (testo)
- un Anno di pubblicazione (numero intero), facoltativo
- un Genere (uno tra: romanzo, saggio, poesia, ragazzi, altro)
- zero o più Copie

Identificato da: Titolo.

Regole:
- Il numero di Copie disponibili di un Libro è il numero delle Copie del Libro con Stato disponibile.

# Concetto: Copia (plurale: Copie)

Un esemplare fisico di un Libro, con la sua etichetta sul dorso.

Ha:
- un Codice inventario (testo, formato "C-" e un numero progressivo di almeno 3 cifre), unico, assegnato dal sistema
- un Libro
- uno Stato

Identificato da: Codice inventario.

Stati: disponibile, in prestito, in riparazione, dismessa.
Stato iniziale: disponibile.
Stati finali: dismessa.

Regole:
- Il Codice inventario di una nuova Copia è il successivo al più alto già assegnato; il primo è "C-001".

# Azione: Aggiungi libro

Chi: un Bibliotecario.

Richiede:
- un Codice ISBN
- un Titolo
- uno o più Autori
- un Anno di pubblicazione, facoltativo
- un Genere

Quando:
- nessun Libro ha lo stesso Codice ISBN, altrimenti "Il libro è già in catalogo."

Effetto:
- si crea un Libro con i dati richiesti

Restituisce: il Libro creato.

## Esempi

### Nuovo libro
Dato: nessun Libro.
Quando: un Bibliotecario esegue Aggiungi libro con Codice ISBN "9788845200014",
Titolo "Il nome della rosa", Autori "Umberto Eco", Anno di pubblicazione 1980, Genere romanzo.
Allora: esiste un Libro "Il nome della rosa" senza Copie.

### Libro già in catalogo
Dato: un Libro "Il nome della rosa" con Codice ISBN "9788845200014".
Quando: un Bibliotecario esegue Aggiungi libro con Codice ISBN "9788845200014",
Titolo "Il nome della rosa (nuova edizione)", Autori "Umberto Eco", Genere romanzo.
Allora: rifiutata con "Il libro è già in catalogo."

# Azione: Aggiungi copia

Chi: un Bibliotecario.

Richiede:
- un Libro

Effetto:
- si crea una Copia con Libro il Libro

Restituisce: la Copia creata.

## Esempi

### Nuova copia
Dato:
- un Libro "Il nome della rosa" con una Copia "C-041"
Quando: un Bibliotecario esegue Aggiungi copia con Libro "Il nome della rosa".
Allora: esiste una Copia "C-042" disponibile del Libro "Il nome della rosa".

# Azione: Manda in riparazione

Chi: un Bibliotecario.

Richiede:
- una Copia

Quando:
- la Copia è disponibile, altrimenti "Solo una copia disponibile può andare in riparazione."

Effetto:
- lo Stato della Copia diventa in riparazione

## Esempi

### Riparazione
Dato: una Copia "C-001" disponibile.
Quando: un Bibliotecario esegue Manda in riparazione con Copia "C-001".
Allora: lo Stato della Copia "C-001" è in riparazione.

### Riparazione di una copia in prestito
Dato: una Copia "C-001" in prestito.
Quando: un Bibliotecario esegue Manda in riparazione con Copia "C-001".
Allora: rifiutata con "Solo una copia disponibile può andare in riparazione."

# Azione: Rientro da riparazione

Chi: un Bibliotecario.

Richiede:
- una Copia

Quando:
- la Copia è in riparazione, altrimenti "La copia non è in riparazione."

Effetto:
- lo Stato della Copia diventa disponibile

## Esempi

### Rientro
Dato: una Copia "C-001" in riparazione.
Quando: un Bibliotecario esegue Rientro da riparazione con Copia "C-001".
Allora: lo Stato della Copia "C-001" è disponibile.

### Copia non in riparazione
Dato: una Copia "C-001" disponibile.
Quando: un Bibliotecario esegue Rientro da riparazione con Copia "C-001".
Allora: rifiutata con "La copia non è in riparazione."

# Azione: Dismetti copia

Chi: un Bibliotecario.

Richiede:
- una Copia

Quando:
- la Copia non è in prestito, altrimenti "Una copia in prestito non può essere dismessa."
- la Copia non è dismessa, altrimenti "La copia è già dismessa."

Effetto:
- lo Stato della Copia diventa dismessa

## Esempi

### Dismissione dalla riparazione
Dato: una Copia "C-001" in riparazione.
Quando: un Bibliotecario esegue Dismetti copia con Copia "C-001".
Allora: lo Stato della Copia "C-001" è dismessa.

### Dismissione di una copia in prestito
Dato: una Copia "C-001" in prestito.
Quando: un Bibliotecario esegue Dismetti copia con Copia "C-001".
Allora: rifiutata con "Una copia in prestito non può essere dismessa."

### Dismissione di una copia già dismessa
Dato: una Copia "C-001" dismessa.
Quando: un Bibliotecario esegue Dismetti copia con Copia "C-001".
Allora: rifiutata con "La copia è già dismessa."

# Interrogazione: Catalogo

Chi: un Bibliotecario, un Socio.

Riceve: un testo di ricerca, facoltativo.

Elenca: i Libri il cui Titolo o uno degli Autori contiene il testo di ricerca;
tutti i Libri se il testo di ricerca manca.
Ordinati per: Titolo, alfabetico.
Per ognuno:
- il Titolo
- gli Autori
- il numero di Copie disponibili

## Esempi

### Ricerca per autore
Dato:
- un Libro "Il nome della rosa" di "Umberto Eco" con 2 Copie disponibili
- un Libro "Il pendolo di Foucault" di "Umberto Eco" con 1 Copia in prestito
- un Libro "Se questo è un uomo" di "Primo Levi" con 1 Copia disponibile
Quando: un Socio esegue Catalogo con testo di ricerca "eco".
Allora: il risultato è

| Titolo                 | Autori      | Copie disponibili |
|------------------------|-------------|------------------:|
| Il nome della rosa     | Umberto Eco | 2                 |
| Il pendolo di Foucault | Umberto Eco | 0                 |

# Servizio esposto: Disponibilità libro

Per: sistemi esterni autorizzati (per esempio il portale del comune).
Riceve: un Codice ISBN.
Risponde: il numero di Copie disponibili del Libro; "sconosciuto" se il Libro non esiste.

## Esempi

### Libro presente
Dato: un Libro con Codice ISBN "9788845200014" con 2 Copie disponibili e 1 Copia in prestito.
Quando: si chiede Disponibilità libro con Codice ISBN "9788845200014".
Allora: la risposta è 2.

### Libro sconosciuto
Dato: nessun Libro con Codice ISBN "9788804000013".
Quando: si chiede Disponibilità libro con Codice ISBN "9788804000013".
Allora: la risposta è "sconosciuto".
