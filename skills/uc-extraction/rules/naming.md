# Nomenclatura

> Stato: provvisoria (0.1).

## Da dove prendere i termini

In quest'ordine di preferenza; si sceglie la prima fonte disponibile:

- **N-S1** Etichetta dell'interfaccia nella lingua del programma (file di traduzione, testo
  dei template).
- **N-S2** Documentazione utente (manuale) e testi normativi citati dal software.
- **N-S3** Commento del database o del codice.
- **N-S4** Nome tecnico, tradotto nella lingua del programma.

I codici N-S… indicano la fonte nel glossario dell'estrazione; i codici N-01… sono le regole
sulla forma dei termini.

Se due fonti danno termini diversi per la stessa cosa, si usa la fonte più alta e si annota
l'altra nel glossario come `detto anche` solo se compare all'utente.

## Forma dei termini

- **N-01** Singolare, iniziale maiuscola, parole successive minuscole: `Data di scadenza`,
  non `Data Di Scadenza` né `DataScadenza`.
- **N-02** Nessuna sigla tecnica (`TMS`, `FK`, `ID`, `DESC`); sigle di dominio ammesse se
  l'utente le usa (`ISBN`, `IBAN`, `CAP`).
- **N-03** Nessun prefisso o numero di tabella (`T001_`, `TB_`).
- **N-04** Un concetto non porta il nome di un altro come prefisso, se non serve a
  distinguerlo: `Titolo` di un Libro, non `Titolo libro`.
  Eccezione: quando il termine da solo sarebbe ambiguo nel modulo.
- **N-05** I valori di stato e di scelta sono parole minuscole, al genere del concetto:
  `disponibile`, `dismessa`.
- **N-06** Il plurale si dichiara solo se irregolare.
- **N-07** Le azioni sono verbi all'imperativo seguiti dall'oggetto, come le direbbe l'utente:
  `Presta copia`, `Cessa socio`. Si preferisce l'etichetta del pulsante.
- **N-08** Le interrogazioni e le schermate sono nomi: `Elenco soci`,
  `Scheda socio`.
- **N-09** I moduli hanno il nome dell'area al plurale o il nome del dominio:
  `Prestiti`, `Soci`, `Catalogo`.

## Glossario

Ogni termine scelto va in `extraction/glossary.md` con: termine, fonte (N-…), origine nel
codice, nome tecnico originale. Il glossario rende ripetibile la scelta: un'estrazione
ripetuta lo riusa.
