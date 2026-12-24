# Compiti: raccontarli e ripercorrerli

Guida ai passi 3 e 8 di `uc-new`. Un **compito** è un risultato che qualcuno vuole ottenere con
il software ("sapere chi porta mio figlio giovedì"), non una funzione né una schermata
("gestire i viaggi"). I racconti si scrivono in `draft/tasks.md`, non normativo: servono a
scoprire che cosa deve esserci nel programma e a verificarlo alla fine. A programma scritto,
nome, attore e risultato di ogni compito diventano un `# Compito:` in `features.uc.md` (passo 8;
linguaggio §11.4); il racconto resta in `draft/`.

## Come si scrive un compito

```markdown
## <Compito, con il verbo all'infinito>

Chi: <attore, sistema esterno, oppure nessuno in diretta>
Risultato: <che cosa è vero quando ha finito>
Quanto spesso e in che condizioni: <in piedi, di fretta, dal telefono, una volta l'anno…>

Racconto:
1. <che cosa sa o deve scoprire>
2. <che cosa decide>
3. <che cosa può andare storto, e che cosa fa allora>
```

Il racconto usa le parole dell'utente e **non nomina schermate, pulsanti o pagine**: "vede chi
è senza passaggio", non "apre l'elenco". Se l'utente racconta schermate, si chiede che cosa
cerca di ottenere lì.

Bastano i compiti che giustificano il software, di solito da tre a sette. Più di dieci: quasi
sempre sono passi di uno stesso compito, o funzioni.

## Domande, secondo chi lo svolge

"Migliore" vuol dire cose diverse secondo il destinatario. Si sceglie **per compito**, non per
progetto: quasi tutti i programmi ne hanno di più tipi. Si fanno solo le domande a cui i
materiali non rispondono, sempre con una proposta.

**Una persona**: poche decisioni, l'informazione giusta al momento giusto, errori rimediabili.
- Che cosa ha già in mente quando comincia, e che cosa deve scoprire?
- Che cosa deve vedere per decidere senza sbagliare?
- Quali decisioni prende davvero, e quali si possono dedurre o proporre già pronte?
- Se sbaglia, come se ne accorge e come rimedia?
- Si può interrompere a metà? Che cosa ritrova quando riprende?

**Un altro software**: contratto stabile, esiti espliciti, poche richieste per un risultato.
- Quale risultato gli serve in una sola richiesta?
- Quali esiti deve distinguere, e che cosa fa per ognuno?
- Che cosa accade se ripete la stessa richiesta perché non ha avuto risposta?
- Ha già una forma fissata da rispettare (contratto vincolato)?

**Un agente AI**: come un altro software, ma sceglie leggendo.
- I nomi e le descrizioni bastano per scegliere l'operazione giusta?
- Il messaggio di un rifiuto dice come correggere la richiesta?
- Quali operazioni vogliono la conferma di una persona?

**Nessuno in diretta** (ciò che accade a un'ora fissata o in risposta a un fatto): si deve capire
che cosa è successo.
- Che cosa lo fa partire?
- Chi deve sapere che è avvenuto, o che non è avvenuto?
- Se si interrompe a metà o avviene due volte, che cosa deve valere?

Frequenza e condizioni non entrano nel programma: restano in `draft/tasks.md` e si riprendono
quando si scrive il profilo.

## Dal racconto al programma

- le cose nominate → concetti, attributi, stati;
- ciò che decide o fornisce → `Richiede:` di un'azione;
- ciò che può andare storto → `Quando:` con il suo messaggio, e un esempio;
- ciò che deve sapere per decidere → `Mostra:` o un'interrogazione;
- ciò che accade senza di lui → una reazione.

Il racconto dice **che cosa serve**; **come è strutturato** lo dice il dominio. Un concetto o
un'azione non si modella sulla schermata che lo usa: le schermate cambiano più spesso, e si
trascinerebbero dietro il resto. Prova: se la schermata si dividesse in due, il concetto e
l'azione resterebbero uguali?

## Ripercorrere i compiti

A programma scritto, si prende ogni compito e lo si percorre su ciò che il programma dice, dalla
schermata iniziale dell'attore (o dalla richiesta al Servizio esposto) fino al risultato. Si
mostra all'utente una riga per compito:

| Compito | Cammino | Decisioni | Da sistemare |
|---|---|---|---|
| Prestare una copia | Banco → Elenco soci → Scheda socio → Presta copia | Socio, Copia | lo Stato della Copia serve per decidere ma non si vede |

Si cerca:
- un passo del racconto che nel programma non c'è, o un risultato che non si raggiunge;
- un'informazione che serve per decidere (di solito citata in un `Quando:`) e che lungo il
  cammino non si vede: l'attore la scoprirebbe da un rifiuto;
- una decisione chiesta due volte, o che il programma potrebbe dedurre;
- passaggi di schermata che non aggiungono né informazioni né decisioni;
- una schermata che serve compiti diversi e ne affolla uno con le voci dell'altro;
- un'azione o una schermata che non serve a nessun compito: manca il compito, oppure è di troppo.

Sono indicazioni, non errori: si propone la correzione e decide l'utente. Ciò che riguarda solo
la disposizione (che cosa sta in evidenza, che cosa si apre a richiesta) non cambia il
programma: si annota per il layout. Se si corregge, si ripercorrono i compiti toccati.
