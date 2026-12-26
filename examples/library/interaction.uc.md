# Modulo: Interazione

Le schermate con cui bibliotecari e soci usano il sistema. Le azioni e le interrogazioni
sono definite negli altri moduli; qui si dice dove l'utente le trova. Come appaiono lo dicono
i layout (`layouts/`).

Usa: Soci, Catalogo, Prestiti.

# Schermata: Banco

La schermata da cui parte il lavoro del bibliotecario.

Per: un Bibliotecario.
Iniziale: sì.

Mostra:
- il numero di Prestiti scaduti, con l'avviso "Prestiti scaduti" se è maggiore di 0

Permette:
- andare a Elenco soci
- andare a Catalogo
- andare a Restituzione
- andare a Prestiti scaduti

# Schermata: Elenco soci

Per: un Bibliotecario.

Mostra:
- il risultato dell'interrogazione Elenco soci

Permette:
- cercare, cioè eseguire Elenco soci con un testo di ricerca
- Iscrivi socio, poi andare a Scheda socio del Socio creato
- andare a Scheda socio, per ciascun Socio

# Schermata: Scheda socio

Per: un Bibliotecario.
Riguarda: un Socio.

Mostra:
- Nome, Cognome, Numero di tessera, Stato, Indirizzo email, Telefono del Socio
- i Prestiti attivi del Socio, ordinati per Data di scadenza
- un avviso "Prestiti scaduti" se il Socio ha almeno un Prestito scaduto
- il risultato dell'interrogazione Cerca copia
- il risultato di Restituisci copia

Permette:
- cercare, cioè eseguire Cerca copia con un testo di ricerca
- Presta copia, con il Socio già scelto, per ciascuna Copia del risultato di Cerca copia
- Restituisci copia, per ciascun Prestito attivo
- Sospendi socio, Riattiva socio, Cessa socio

# Schermata: Restituzione

Dalla copia che si ha in mano si risale a chi l'ha presa in prestito.

Per: un Bibliotecario.

Mostra:
- il risultato dell'interrogazione Cerca copia
- il risultato di Restituisci copia

Permette:
- cercare, cioè eseguire Cerca copia con un testo di ricerca
- Restituisci copia, per il Prestito attivo di ciascuna Copia
- andare a Scheda socio del Socio del Prestito attivo di ciascuna Copia

# Schermata: Catalogo

Per: un Bibliotecario, un Socio.

Mostra:
- il risultato dell'interrogazione Catalogo

Permette:
- cercare, cioè eseguire Catalogo con un testo di ricerca
- andare a Scheda libro, per ciascun Libro (solo un Bibliotecario)
- Aggiungi libro, poi andare a Scheda libro del Libro creato (solo un Bibliotecario)

# Schermata: Scheda libro

Per: un Bibliotecario.
Riguarda: un Libro.

Mostra:
- Titolo, Autori, Anno di pubblicazione, Genere, Codice ISBN del Libro
- le Copie del Libro, ordinate per Codice inventario; per ognuna Codice inventario e Stato

Permette:
- Aggiungi copia, con il Libro già scelto
- Manda in riparazione, Rientro da riparazione, Dismetti copia, per ciascuna Copia

# Schermata: Prestiti scaduti

Per: un Bibliotecario.

Mostra:
- il risultato dell'interrogazione Prestiti scaduti

Permette:
- andare a Scheda socio del Socio di ciascun Prestito

# Schermata: I miei prestiti

Per: un Socio.
Iniziale: sì.

Mostra:
- il risultato dell'interrogazione I miei prestiti

Permette:
- andare a Catalogo
