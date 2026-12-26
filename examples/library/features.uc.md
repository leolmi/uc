# Modulo: Funzionalità

Che cosa fa il sistema e che cosa ne ottengono bibliotecari e soci.

Usa: Soci, Catalogo, Prestiti.

# Funzionalità: Prestito e restituzione

Un socio porta a casa una copia per 30 giorni, entro il limite di prestiti e solo se è in
regola. Alla restituzione il sistema calcola la multa per il ritardo; l'incasso avviene al
banco. Di ogni copia si vede se è disponibile o chi ce l'ha.

Consulta: Cerca copia.
Azioni: Presta copia, Restituisci copia.

# Funzionalità: Controllo delle scadenze

Il sistema ricorda ai soci la scadenza tre giorni prima, mostra a ciascuno i propri prestiti e
ai bibliotecari quelli in ritardo.

Consulta: Prestiti scaduti, I miei prestiti.
Reazioni: Promemoria di scadenza.

# Funzionalità: Consultazione del catalogo

Bibliotecari e soci cercano un libro per titolo o autore e vedono quante copie sono disponibili.

Consulta: Catalogo.
Servizi: Disponibilità libro.

# Funzionalità: Gestione dei libri e delle copie

I libri in catalogo e la vita di ogni loro copia: l'arrivo, la riparazione, la dismissione.

Azioni: Aggiungi libro, Aggiungi copia, Manda in riparazione, Rientro da riparazione,
Dismetti copia.

# Funzionalità: Gestione dei soci

Le iscrizioni e lo stato di ogni tessera, che decide chi può prendere in prestito.

Consulta: Elenco soci.
Azioni: Iscrivi socio, Sospendi socio, Riattiva socio, Cessa socio.

# Compito: Prestare una copia

Per: un Bibliotecario.
Risultato: il socio esce con la copia e il prestito è registrato.
Consulta: Elenco soci, Cerca copia.
Azioni: Presta copia.

# Compito: Riprendere una copia

Per: un Bibliotecario.
Risultato: la copia è di nuovo disponibile e il socio sa se deve una multa.
Consulta: Cerca copia.
Azioni: Restituisci copia.

# Compito: Sollecitare chi è in ritardo

Per: un Bibliotecario.
Risultato: sa chi non ha restituito che cosa, da quanti giorni, e come contattarlo.
Consulta: Prestiti scaduti.

# Compito: Iscrivere un socio

Per: un Bibliotecario.
Risultato: la persona ha una tessera e può prendere in prestito.
Consulta: Elenco soci.
Azioni: Iscrivi socio.

# Compito: Decidere chi può usare la tessera

Per: un Bibliotecario.
Risultato: chi non deve prendere libri in prestito non può farlo, e chi torna in regola può di
nuovo.
Consulta: Elenco soci.
Azioni: Sospendi socio, Riattiva socio, Cessa socio.

# Compito: Mettere un libro a disposizione

Per: un Bibliotecario.
Risultato: il libro si trova in catalogo e le sue copie si possono prestare.
Consulta: Catalogo.
Azioni: Aggiungi libro, Aggiungi copia.

# Compito: Occuparsi di una copia rovinata

Per: un Bibliotecario.
Risultato: la copia non si presta finché non è riparata, o esce per sempre dal prestito.
Consulta: Catalogo.
Azioni: Manda in riparazione, Rientro da riparazione, Dismetti copia.

# Compito: Trovare un libro da leggere

Per: un Socio.
Risultato: sa se la biblioteca ha il libro e se ne trova una copia disponibile.
Consulta: Catalogo.

# Compito: Restituire in tempo

Per: un Socio.
Risultato: sa che cosa deve riportare ed entro quando, senza doverselo ricordare da sé.
Consulta: I miei prestiti.
Reazioni: Promemoria di scadenza.
