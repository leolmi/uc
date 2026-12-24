# Ordinamento

> Stato: provvisorio (0.1). L'ordine è parte della ripetibilità: due estrazioni dello stesso
> software devono produrre file con le dichiarazioni nello stesso ordine.

## Moduli

- **O-01** Un modulo per area del dominio; le aree si ricavano, in quest'ordine, dalle voci
  del menu dell'interfaccia, dai prefissi delle tabelle, dai pacchetti del codice.
- **O-02** Moduli trasversali, se servono, con questi nomi: `Accessi` (utenti, profili,
  permessi), `Sistemi esterni`, `Interazione` (schermate).
- **O-03** Ordine in `uc.md`: prima il modulo degli attori (`Accessi` o equivalente), poi le
  aree nell'ordine del menu, poi `Sistemi esterni`, poi `Interazione`.

## Dichiarazioni dentro un modulo

- **O-10** Ordine dei tipi: Concetti, Valori, Attori, Azioni, Reazioni, Procedimenti, Interrogazioni,
  Messaggi, Servizi esposti; nel modulo `Interazione`: Schermate, Percorsi; nel modulo
  `Funzionalità`, se c'è: Funzionalità, Compiti.
- **O-11** Concetti in ordine di dipendenza (chi è riferito prima di chi riferisce); a parità,
  nell'ordine del menu.
- **O-12** Azioni nell'ordine del ciclo di vita: creazione, modifica, cambi di stato
  nell'ordine degli Stati, eliminazione.

## Dentro una dichiarazione

- **O-20** Ordine delle clausole di un Concetto: `È un:`, `Custodito da:`, `Ha:` (o
  `Ha anche:`), `Identificato da:`, `Stati:`, `Stato iniziale:`, `Stati finali:`,
  `Storico:`, `Regole:`, `Proprietà:`, `## Esempi`.
- **O-20b** Ordine delle clausole di un Modulo: `Usa:`, `Regole:`, `## Esempi`.
- **O-21** Ordine delle clausole di un'Azione: `Chi:`, `Richiede:`, `Quando:`, `Effetto:`,
  `Restituisce:`, `## Esempi`. Le conferme chieste all'utente stanno nella Schermata (C-76).
- **O-21b** Ordine delle clausole di un'Interrogazione: `Chi:`, `Riceve:`, `Elenca:`,
  `Ordinati per:`, `Per ognuno:`, `## Esempi`. Se le colonne sono quelle di un'altra interrogazione si
  scrive `Per ognuno: come <Interrogazione>.` Le colonne (`Per ognuno:`) fanno parte dello strato 4:
  se l'interfaccia le genera da metadati, si scrivono quando lo strato 4 legge i metadati, e
  fino ad allora si omettono.
- **O-21c** Ordine delle clausole di una Funzionalità: `Consulta:`, `Azioni:`, `Reazioni:`,
  `Servizi:`; di un Compito: `Per:`, `Risultato:`, `Consulta:`, `Azioni:`, `Reazioni:`.
- **O-22** Attributi in `Ha:` nell'ordine del modulo di dettaglio dell'interfaccia; se non c'è,
  nell'ordine delle colonne del database. Un modulo su più colonne si legge una colonna alla
  volta, da sinistra a destra; le schede a linguette nell'ordine delle linguette; i campi non
  presenti nel dettaglio seguono, nell'ordine dell'elenco.
- **O-23** Regole: derivazioni, poi condizioni nominate, poi regole di assegnazione e valori
  iniziali, poi vincoli, poi attese (`Si attende che …`).
- **O-24** Valori di `uno tra:` e Stati nell'ordine in cui l'interfaccia li propone; se non c'è,
  nell'ordine del vincolo `CHECK`.
