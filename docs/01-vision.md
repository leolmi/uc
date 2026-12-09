# Visione e principi

## L'idea

Oggi il software esiste come **codice**: un testo scritto per una macchina in un linguaggio
legato a una tecnologia (Java, TypeScript, COBOL, SQL…). Il significato del software
— che cosa fa, per chi, con quali regole — è sepolto dentro scelte tecniche che con
quel significato non hanno nulla a che fare: framework, database, protocolli, librerie.

UC (Uman-Code) rovescia il rapporto:

- il **programma UC** è la fonte di verità del software ed esprime solo il significato;
- la **realizzazione** (il codice eseguibile) è un prodotto derivato, che l'AI genera
  scegliendo la tecnologia più conveniente rispetto all'obiettivo d'uso;
- cambiare tecnologia non tocca il programma UC: si rigenera la realizzazione.

UC è quindi **l'astrazione totale del software**: prescinde dallo stack tecnologico come
un algoritmo descritto in un libro prescinde dal linguaggio in cui verrà implementato.

## Che cosa UC non è

- **Non è linguaggio naturale libero.** Il linguaggio naturale è ambiguo per natura;
  UC è un *linguaggio naturale controllato*: sembra italiano (o inglese), ma ha un
  vocabolario definito, una struttura fissa e regole che eliminano le ambiguità.
- **Non è un prompt.** Un prompt chiede all'AI di "inventare" il software; un programma UC
  lo *definisce*. Dove il programma tace, l'AI non improvvisa: segnala la lacuna o applica
  una convenzione dichiarata.
- **Non è documentazione.** La documentazione descrive il software e invecchia; il programma
  UC *è* il software, e la realizzazione si verifica contro di esso.
- **Non è low-code.** Non ci sono componenti grafici legati a una piattaforma: c'è testo,
  portabile ovunque, versionabile con git, leggibile senza strumenti.

## I due movimenti

1. **Scrittura (UC → software).** Si scrive il programma UC, si dichiara il profilo di
   realizzazione (dove e come verrà usato), l'AI produce la realizzazione e la verifica.
2. **Estrazione (software → UC).** Un software esistente, scritto in qualsiasi linguaggio,
   viene tradotto in UC. Da quel momento può essere rigenerato su qualunque stack:
   modernizzazione, migrazione, porting diventano una rigenerazione.

## Principi

### P1 — Leggibile da un umano non programmatore
Chi conosce il dominio (un analista, un responsabile di processo, un cliente) deve poter
leggere un programma UC e dire "sì, è così che funziona" oppure "no, qui è sbagliato".
Niente simboli oscuri, niente gergo tecnico obbligatorio.

### P2 — Un solo significato
Ogni frase normativa di un programma UC ha **una e una sola** interpretazione.
Se una frase ne ammette due, è un errore del programma, non una scelta dell'AI.

### P3 — Invariante rispetto alla tecnologia
Nel programma UC non compaiono database, linguaggi, framework, protocolli, formati
interni, architetture. Compaiono solo concetti del dominio, regole, comportamenti,
interazioni. Gli standard entrano solo quando sono **requisiti osservabili**
(es. "esporta in formato CSV", "il codice fiscale è valido secondo le regole dell'Agenzia
delle Entrate"), mai come scelta implementativa.

### P4 — Il cosa nel programma, il come nel profilo
Tutto ciò che dipende dal contesto d'uso (numero di utenti, piattaforme, installazione,
costi, vincoli del cliente) sta nel **profilo di realizzazione**, separato dal programma.
Lo stesso programma con profili diversi produce realizzazioni diverse ed equivalenti.

### P5 — Nessuna ambiguità silenziosa
L'AI non colma mai in silenzio un vuoto del programma. Ogni decisione che il programma
non determina viene o chiesta all'autore, o presa secondo una **convenzione dichiarata**
e registrata in modo visibile.

### P6 — Verificabile
Un programma UC contiene i propri **esempi** e le proprie **proprietà**. Sono loro a dare
senso alla frase "la realizzazione fa esattamente ciò che dice il programma": qualunque
realizzazione, su qualunque stack, deve superarli.

### P7 — Completo per il comportamento osservabile
Il programma UC deve bastare a riprodurre il comportamento del software come lo vede
chi lo usa (persone e altri sistemi). Ciò che non è osservabile dall'esterno non
appartiene al programma.

### P8 — Componibile
I programmi UC si dividono in moduli, si riusano, si estendono, come il codice.

### P9 — Testo semplice
Un programma UC è testo UTF-8, leggibile con qualunque editor, gestibile con git,
confrontabile con un diff. Nessun formato binario, nessuno strumento obbligatorio
per leggerlo.

## Chi scrive UC

- **Analisti e esperti di dominio** scrivono e leggono i concetti, le regole e gli esempi.
- **Sviluppatori** rifiniscono il programma, scrivono i profili, verificano le realizzazioni,
  curano le parti difficili (procedimenti, integrazioni).
- **L'AI** aiuta a scrivere (propone, segnala lacune e contraddizioni), interpreta,
  realizza, verifica, ed estrae UC da software esistente.

L'obiettivo è che analista e sviluppatore lavorino **sullo stesso testo**.
