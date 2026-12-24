# Ciò che è accidentale

Elementi dell'originale che **non** entrano nel programma. Ognuno va comunque registrato in
`extraction/coverage.md` con il codice della regola, così la copertura resta completa.

Non è mai accidentale ciò che arriva da fuori e governa quello che l'utente può vedere o fare
(menu, permessi, elenchi di valori, configurazione letta da un servizio): vedi C-32b in
`rules/mappings.md`.

| Codice | Elemento | Motivo | Dove resta traccia |
|---|---|---|---|
| A-01 | Chiavi primarie tecniche, sequenze | L'identità è implicita in UC | copertura |
| A-02 | Colonne di versione per la concorrenza ottimistica | La semantica delle azioni UC garantisce coerenza | copertura |
| A-03 | Mappature ORM, DTO, classi di risorsa, conversioni tra strati | Struttura della realizzazione | copertura |
| A-04 | Formato di memorizzazione di date e numeri (testo, numero AAAAMMGG) | UC ha tipi astratti; il formato è una scelta tecnica | copertura; se il formato causa comportamenti (precisione, fuso) → registro |
| A-05 | Lunghezze di colonna non imposte all'utente | Limiti tecnici; si usa la convenzione di progetto | copertura |
| A-06 | Paginazione e dimensione di pagina | Scelta di interfaccia della realizzazione | copertura |
| A-07 | Pixel, classi CSS di griglia, dettagli grafici minuti | Dettaglio incidentale del layout | copertura |
| A-08 | Codice di test, dati di prova, componenti di prova (pagine "test") | Fonte di esempi, non di comportamento | copertura; i test vanno negli esempi |
| A-09 | Configurazioni per ambiente, provider di autenticazione di prova | Appartengono al profilo | profilo "così com'è" |
| A-10 | Codice morto: non raggiunto da nessun punto d'ingresso | Non è comportamento | registro (Codice forse morto), decisione dell'utente |
| A-11 | Infrastruttura: log tecnici, CORS, filtri HTTP, configurazione dei framework | Realizzazione | copertura |
| A-12 | Tabelle e colonne del framework di autenticazione (token, client OAuth) | Realizzazione; la capacità di accesso va nel profilo | copertura |
