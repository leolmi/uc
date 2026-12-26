# Modulo: Prestiti

Prestiti, restituzioni, multe e promemoria.

Usa: Soci, Catalogo, Sistemi esterni.

# Concetto: Prestito

Registra che un Socio ha portato a casa una Copia.

Ha:
- un Socio
- una Copia
- una Data di inizio (data)
- una Data di restituzione (data), facoltativa
- una Multa (importo), facoltativa

Regole:
- La Data di scadenza di un Prestito è la Data di inizio più 30 giorni.
- Un Prestito è attivo quando non ha Data di restituzione.
- Un Prestito è scaduto quando è attivo e la Data di scadenza è prima di oggi.
- Un Socio non può avere più di 5 Prestiti attivi,
  altrimenti "Il socio ha raggiunto il limite di prestiti."
- Un Socio cessato non può avere Prestiti attivi,
  altrimenti "Il socio ha ancora prestiti da restituire."

Proprietà:
- Una Copia non è mai in due Prestiti attivi.
- Una Copia è in prestito se e solo se esiste un Prestito attivo di quella Copia.

## Esempi

### Un socio con prestiti aperti non può cessare
La regola sui soci cessati vale anche per l'azione Cessa socio del modulo Soci.

Dato:
- un Socio "Mario Rossi" attivo con un Prestito attivo
Quando: un Bibliotecario esegue Cessa socio con Socio "Mario Rossi".
Allora: rifiutata con "Il socio ha ancora prestiti da restituire."

# Azione: Presta copia

Chi: un Bibliotecario.

Richiede:
- un Socio
- una Copia

Quando:
- il Socio è attivo, altrimenti "La tessera del socio non è attiva."
- il Socio non ha Prestiti scaduti, altrimenti "Il socio ha prestiti scaduti da restituire."
- la Copia è disponibile, altrimenti "La copia non è disponibile."

Effetto:
- si crea un Prestito con Socio il Socio, Copia la Copia, Data di inizio oggi
- lo Stato della Copia diventa in prestito

Restituisce: il Prestito creato.

## Esempi

### Prestito normale
Dato:
- oggi è 2026-03-10
- un Socio "Mario Rossi" attivo, senza Prestiti
- una Copia "C-001" disponibile del Libro "Il nome della rosa"
Quando: un Bibliotecario esegue Presta copia con Socio "Mario Rossi" e Copia "C-001".
Allora:
- esiste un Prestito di "Mario Rossi" per "C-001" con Data di scadenza 2026-04-09
- lo Stato della Copia "C-001" è in prestito

### Limite raggiunto
Dato:
- un Socio "Anna Bianchi" attivo con 5 Prestiti attivi non scaduti
- una Copia "C-002" disponibile
Quando: un Bibliotecario esegue Presta copia con Socio "Anna Bianchi" e Copia "C-002".
Allora: rifiutata con "Il socio ha raggiunto il limite di prestiti."

### Più motivi di rifiuto: vale il primo
Dato:
- un Socio "Luca Verdi" sospeso
- una Copia "C-003" in riparazione
Quando: un Bibliotecario esegue Presta copia con Socio "Luca Verdi" e Copia "C-003".
Allora: rifiutata con "La tessera del socio non è attiva."

### Socio con un prestito scaduto
Dato:
- oggi è 2026-04-12
- un Socio "Mario Rossi" attivo con un Prestito attivo con Data di inizio 2026-03-10
- una Copia "C-002" disponibile
Quando: un Bibliotecario esegue Presta copia con Socio "Mario Rossi" e Copia "C-002".
Allora: rifiutata con "Il socio ha prestiti scaduti da restituire."

### Copia non disponibile
Dato:
- un Socio "Mario Rossi" attivo, senza Prestiti
- una Copia "C-003" in riparazione
Quando: un Bibliotecario esegue Presta copia con Socio "Mario Rossi" e Copia "C-003".
Allora: rifiutata con "La copia non è disponibile."

# Azione: Restituisci copia

Chi: un Bibliotecario.

Richiede:
- un Prestito

Quando:
- il Prestito è attivo, altrimenti "Il prestito è già stato chiuso."

Effetto:
- la Data di restituzione del Prestito diventa oggi
- la Multa del Prestito diventa il risultato di Calcola multa per il Prestito
- lo Stato della Copia del Prestito diventa disponibile

Restituisce: la Multa del Prestito.

## Esempi

### Restituzione in ritardo
Dato:
- un Prestito attivo di "Mario Rossi" per "C-001" con Data di inizio 2026-03-10
- oggi è 2026-04-12
Quando: un Bibliotecario esegue Restituisci copia con il Prestito di "Mario Rossi" per "C-001".
Allora:
- la Multa del Prestito è 1,50 €
- lo Stato della Copia "C-001" è disponibile

### Restituzione puntuale
Dato:
- un Prestito attivo di "Mario Rossi" per "C-001" con Data di inizio 2026-03-10
- oggi è 2026-04-09
Quando: un Bibliotecario esegue Restituisci copia con il Prestito di "Mario Rossi" per "C-001".
Allora:
- la Multa del Prestito è 0,00 €
- il Prestito non è attivo

### Prestito già chiuso
Dato:
- un Prestito di "Mario Rossi" per "C-001" con Data di restituzione 2026-04-01
Quando: un Bibliotecario esegue Restituisci copia con il Prestito di "Mario Rossi" per "C-001".
Allora: rifiutata con "Il prestito è già stato chiuso."

# Procedimento: Calcola multa

Riceve: un Prestito.
Restituisce: un importo.

Passi:
1. Sia Ritardo il numero di giorni dalla Data di scadenza alla Data di restituzione del Prestito.
2. Se Ritardo è al più 0, restituisci 0,00 €.
3. Restituisci il minore tra Ritardo × 0,50 € e 20,00 €.

## Esempi

### Multe
| Giorni di ritardo | Multa   |
|------------------:|--------:|
| -5                | 0,00 €  |
| 0                 | 0,00 €  |
| 1                 | 0,50 €  |
| 39                | 19,50 € |
| 40                | 20,00 € |
| 100               | 20,00 € |

# Reazione: Promemoria di scadenza

Ogni giorno alle 08:00.

Per ogni Prestito attivo con Data di scadenza fra 3 giorni:
- si invia al Socio del Prestito, tramite Posta, il messaggio Promemoria scadenza

## Esempi

### Promemoria solo a chi scade fra 3 giorni
Dato:
- oggi è 2026-04-06
- un Prestito attivo di "Mario Rossi" per "C-001" con Data di inizio 2026-03-10
- un Prestito attivo di "Anna Bianchi" per "C-002" con Data di inizio 2026-03-12
Quando: sono le 08:00.
Allora:
- si invia a "Mario Rossi" il messaggio Promemoria scadenza, con Data di scadenza 2026-04-09
- non si invia nulla ad "Anna Bianchi"

# Interrogazione: Cerca copia

Chi: un Bibliotecario.

Riceve: un testo di ricerca.

Elenca: le Copie non dismesse il cui Codice inventario, o il Titolo del Libro, contiene il testo di ricerca.
Ordinati per: Codice inventario.
Per ognuno:
- il Codice inventario
- il Titolo del Libro
- lo Stato
- il Nome e il Cognome del Socio e la Data di scadenza del Prestito attivo della Copia, se esiste

## Esempi

### Chi ha la copia
Dato:
- una Copia "C-001" del Libro "Il nome della rosa"
- una Copia "C-002" disponibile del Libro "Il nome della rosa"
- una Copia "C-003" dismessa del Libro "Il nome della rosa"
- una Copia "C-004" disponibile del Libro "Se questo è un uomo"
- un Prestito attivo di "Mario Rossi" per "C-001" con Data di inizio 2026-03-10
Quando: un Bibliotecario esegue Cerca copia con testo di ricerca "rosa".
Allora: il risultato è

| Codice inventario | Titolo             | Stato       | Socio       | Data di scadenza |
|-------------------|--------------------|-------------|-------------|------------------|
| C-001             | Il nome della rosa | in prestito | Mario Rossi | 2026-04-09       |
| C-002             | Il nome della rosa | disponibile |             |                  |

# Messaggio: Promemoria scadenza

Oggetto: "Il tuo prestito scade il {Data di scadenza}"
Testo:
"Ciao {Nome del Socio}, ti ricordiamo di restituire «{Titolo del Libro della Copia}»
entro il {Data di scadenza}."

# Interrogazione: Prestiti scaduti

Chi: un Bibliotecario.

Elenca: i Prestiti scaduti.
Ordinati per: Data di scadenza, dal meno recente; poi Cognome del Socio, alfabetico.
Per ognuno:
- il Nome e il Cognome del Socio
- il Titolo del Libro della Copia
- la Data di scadenza
- i giorni di ritardo

# Interrogazione: I miei prestiti

Chi: un Socio.

Elenca: i Prestiti attivi del Socio che esegue l'interrogazione.
Ordinati per: Data di scadenza, dal meno recente.
Per ognuno:
- il Titolo del Libro della Copia
- la Data di scadenza
- "scaduto" se il Prestito è scaduto
