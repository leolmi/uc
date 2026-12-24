# Architettura

## Gli artefatti

```
   ┌──────────────────┐   ┌──────────────────┐   ┌───────────────────────┐
   │  Programma UC    │   │  Layout          │   │ Profilo di realizz.   │
   │  (il COSA)       │   │  (l'ASPETTO)     │   │ (il CONTESTO d'uso)   │
   │  invariante      │   │  uno o più       │   │ uno o più             │
   └────────┬─────────┘   └────────┬─────────┘   └───────────┬───────────┘
            │                      │                         │
            ▼                      │                         │
   ┌──────────────────┐            │                         │
   │ Interpretazione  │            │                         │
   │ (uc.lock)        │            │                         │
   └────────┬─────────┘            │                         │
            ▼                      ▼                         ▼
   ┌───────────────────────────────────────────────────────────────────┐
   │ Release: un profilo + un layout + scelte tecniche (.uc/)          │
   │ codice, test, rilascio                                            │
   └───────────────────────────────────────────────────────────────────┘
```

Programma, layout e profili stanno nel **progetto UC**; ogni release è un progetto a sé.
Lo sviluppatore lavora solo sul progetto UC (programma e layout): le modifiche arrivano di
riflesso alle release che ne derivano.

Il profilo sta nel progetto UC, e non nella release, perché è un ingresso e non un
prodotto: la release è derivata e rigenerabile, e ciò che serve a rigenerarla non può
stare dentro ciò che si rigenera. Descrive il contesto d'uso, non la soluzione: viene
prima della release e le dà il nome. Accanto al programma, i profili si confrontano fra
loro e con le regole che possono indebolire. La release ne conserva in `.uc/` solo la
versione da cui deriva, e le scelte tecniche che ne discendono.

### 1. Programma UC
Il testo scritto dagli umani. Descrive concetti, regole, azioni, interazioni, esempi.
È l'unico artefatto che esprime il significato del software. È invariante: non cambia
se cambia la tecnologia.

### 2. Layout
Una soluzione grafica completa del programma: **solo grafica**, indipendente dai componenti e
dalle librerie di terze parti. Dà l'impronta a tutte le finestre simili (elenchi, schede,
finestre sovrapposte…) e contiene ciò che serve a concepirla: lo stile, la disposizione di
ogni tipo di finestra, i materiali (mockup, immagini, video, descrizioni). Un progetto può
avere più layout (es. classico, compatto per il telefono); ogni release ne sceglie uno.
Il layout non aggiunge contenuto: che cosa si vede e che cosa si può fare lo dice il
programma. Dettagli in [Linguaggio §7.5](03-language.md).

### 3. Profilo di realizzazione
Descrive il **contesto d'uso**, non la soluzione:

- chi e quanti lo useranno, da dove, con che frequenza;
- su quali dispositivi (browser, telefono, desktop, terminale, dispositivo embedded…);
- dove deve girare (cloud, server del cliente, offline sul dispositivo…);
- vincoli oggettivi: residenza dei dati, norme, budget, tempi di risposta legati alla scala,
  competenze del team che lo manterrà, tecnologie imposte dal cliente;
- collegamenti concreti con i sistemi esterni dichiarati nel programma
  (quale servizio di pagamento, quale directory utenti…);
- priorità tra obiettivi in conflitto (costo vs prestazioni, semplicità vs scalabilità).

Lo stesso programma può avere più profili (es. versione di prova, versione aziendale,
versione mobile offline).

### 4. Interpretazione
La traduzione del programma UC in una **forma canonica** strutturata, priva di ambiguità
e indipendente dalla lingua naturale in cui il programma è scritto.

L'interpretazione serve a tre cose:

- **rendere esplicito** come l'AI ha capito ogni frase: la si può riformulare
  ("parafrasi canonica") e mostrare all'autore per conferma;
- **congelare** le scelte: le convenzioni applicate e le risposte dell'autore alle lacune
  vengono registrate in un file di blocco (`uc.lock`), così che rigenerare non produca
  un'interpretazione diversa;
- **disaccoppiare** lingua e significato: due programmi UC, uno in italiano e uno in
  inglese, sono equivalenti se hanno la stessa interpretazione.

### 5. Release (realizzazione)
Il software eseguibile, generato dall'AI a partire da interpretazione, un profilo e un
layout. È un progetto a sé, con nel nome la specifica che lo individua
(`mio-progetto-<specifica>`). Contiene:

- la cartella **`.uc/`**, persistita, con l'impronta e le scelte della release:
  - le versioni del programma, del profilo e del layout da cui deriva, e il programma
    realizzato come lo ha letto lo strumento (il modello): è il termine di confronto per
    sapere che cosa è cambiato da allora;
  - la **tracciabilità**: per ogni elemento del programma, i file che lo realizzano e i test
    che lo provano;
  - le **decisioni tecnologiche**, architetturali e verticali, con le loro motivazioni (in
    stile ADR), riconducibili ciascuna a un punto del profilo o del layout;
  - la corrispondenza fra il layout e i componenti grafici scelti: le librerie grafiche
    compaiono qui e solo qui;
  - i dettagli grafici trattati nella release e non riportati nel layout;
  - l'approvazione dell'aspetto da parte dell'utente (E4);
- il codice;
- i **test derivati** dagli esempi e dalle proprietà del programma;
- le istruzioni o gli automatismi di installazione e rilascio;
- l'eventuale migrazione dei dati da una release precedente.

La release è un prodotto derivato: si può buttare e rigenerare dal progetto UC più la sua
`.uc/`. Un dettaglio deciso nella release può essere **promosso** nel layout (o nel
programma), così diventa vincolante anche per le altre release.

## Il ciclo di interpretazione e realizzazione

1. **Lettura** — struttura del programma: moduli, sezioni, termini definiti.
2. **Controllo** — diagnostica deterministica e assistita:
   termini usati ma non definiti, sinonimi, pronomi, regole in conflitto,
   stati irraggiungibili, azioni senza esempi, valori senza tipo, ecc.
3. **Interpretazione** — ogni frase normativa diventa forma canonica.
4. **Risoluzione delle lacune** — ciò che il programma non determina viene chiesto
   all'autore o risolto con una convenzione dichiarata; tutto finisce in `uc.lock`.
5. **Conferma** — l'autore rilegge la parafrasi canonica dove serve.
6. **Progettazione** — dal profilo e dal layout, l'AI sceglie l'architettura, lo stack e i
   componenti grafici, motivando; le scelte vanno nella `.uc/` della release.
7. **Generazione** — codice, dati, interfacce, test.
8. **Verifica** — la realizzazione deve superare tutti gli esempi e le proprietà.
9. **Consegna** — rilascio secondo il profilo.

I passi 1–5 dipendono solo dal programma. I passi 6–9 dipendono dal profilo e dal layout.

## Equivalenza: che cosa vuol dire "esattamente lo stesso software"

Due realizzazioni dello stesso programma su stack diversi non avranno lo stesso codice.
"Lo stesso software" va quindi definito sul **comportamento osservabile**.

Livelli di equivalenza (proposta):

| Livello | Che cosa deve coincidere | Come si verifica |
|---|---|---|
| **E1 — Funzionale** | A parità di stato e di richieste, stessi risultati, stessi rifiuti, stessi messaggi, stesse notifiche | Esempi del programma eseguiti come test |
| **E2 — Dati** | Stessi concetti, stessi valori, stesse regole di arrotondamento e confronto; i dati di una realizzazione si migrano nell'altra senza perdite | Proprietà + migrazione di prova |
| **E3 — Interazione** | Stesse schermate/funzioni disponibili agli stessi attori, stessi contenuti, stessi passi; contratti vincolati rispettati alla lettera | Esempi d'interazione; confronto automatico dei contratti |
| **E4 — Aspetto** | La release rispetta il layout scelto: disposizione delle finestre (regioni, ordine, importanza, adattamento); colori, rapporti dimensionali e rapporti visivi coerenti con lo stile e con i materiali di riferimento | Confronto strutturale delle schermate; approvazione dell'utente, registrata nella `.uc/` della release |
| **E5 — Qualità** | Stessi livelli garantiti di sicurezza, affidabilità, prestazioni | Proprietà di qualità + profilo |

L'AI è non deterministica; la garanzia **non** sta nel codice generato ma nella verifica:
una realizzazione è conforme se e solo se supera esempi e proprietà. Più esempi e proprietà
contiene il programma, più stretta è l'equivalenza.

## Sistemi esterni

Nessun software vive da solo. Il programma UC dichiara i sistemi esterni come
**capacità astratte** ("un Servizio di pagamento sa addebitare un Importo su una Carta e
risponde: riuscito, rifiutato, in sospeso"). Il profilo collega ogni capacità a un sistema
concreto. La realizzazione costruisce l'adattatore.

Se un sistema esterno impone un formato o un protocollo osservabile (es. un tracciato
bancario standard), quello è un **requisito** e sta nel programma, come standard citato.

## Estrazione (software esistente → UC)

Un software esistente, in qualunque linguaggio, si traduce in UC estraendo cinque strati:
logica di business, logica funzionale, interazione verso l'esterno (servizi esposti e
usati), interazione verso l'interno (utente), layout. Il quinto strato produce il layout
`original`. L'estrazione produce anche il profilo "così com'è", la `.uc/` dell'originale, il registro dei comportamenti incerti e la mappa di tracciabilità
verso il codice originale.

Dettagli in [Estrazione](06-extraction.md).

## Evoluzione

Una modifica al programma UC produce un **diff di significato** (sull'interpretazione,
non sul testo). Da lì:

- **aggiornamento incrementale** della realizzazione esistente, con migrazione dei dati;
- oppure **rigenerazione completa**, utile anche come prova che il programma è completo.

## Struttura di un progetto UC (proposta)

```
progetti/
├── mio-progetto/                 progetto UC: l'unica fonte di verità
│   ├── uc.md                     punto d'ingresso: identità, intento, ordine di lettura,
│   │                             convenzioni, garanzie
│   ├── <area>.uc.md              un modulo per area del dominio: concetti, regole,
│   │                             azioni, interrogazioni, esempi
│   ├── external.uc.md            sistemi esterni usati da più aree
│   ├── interaction.uc.md         schermate e percorsi: che cosa si vede e si può fare
│   ├── features.uc.md            funzionalità e compiti: la chiave di lettura del programma
│   ├── contracts/                contratti vincolati allegati (OpenAPI, tracciati…)
│   ├── draft/                    l'idea di partenza: testi, schizzi, mockup, compiti (non normativi)
│   ├── layouts/                  soluzioni grafiche, una cartella ciascuna
│   │   └── <nome>/
│   │       ├── layout.uc.md      intento, dispositivi, rimandi
│   │       ├── style.uc.md       colori, caratteri, forme, densità, tono
│   │       ├── windows.uc.md     impronta di ogni tipo di finestra
│   │       └── materials/        mockup, immagini, video (di riferimento)
│   ├── profiles/                 uno per contesto d'uso
│   │   └── *.profile.uc.md
│   └── uc.lock                   interpretazione congelata (generato, versionato)
├── mio-progetto-<specifica>/     release
│   ├── .uc/                      impronta e scelte della release
│   └── …                         codice, build, test
└── mio-progetto-<altra>/         altra release
```

**Nomi di file e cartelle in inglese.** Il testo dei file è nella lingua scelta da chi
genera e mantiene il progetto (`Lingua:` in `uc.md`); i nomi di file e cartelle sono sempre
in inglese, come `uc.md`.

La divisione consigliata è **per area del dominio**, con moduli a parte solo per le parti
trasversali (vedi [Linguaggio §11.2](03-language.md)). Nei programmi grandi le aree
possono diventare cartelle. La divisione in cartelle è una convenzione: il linguaggio non la impone.

### Programma estratto da un software esistente: `<nome>.uc`

Quando il programma nasce dall'estrazione di un software esistente, l'originale diventa la
**prima release** del progetto UC. Poiché il nome appartiene già all'originale, il progetto
UC prende lo stesso nome con il suffisso `.uc`:

```
progetti/
├── gestionale/              software originale: la prima release, di sola lettura
│                            durante l'estrazione
├── gestionale.uc/           progetto UC
│   ├── uc.md
│   ├── *.uc.md
│   ├── layouts/original/    il layout dell'originale (strato 5)
│   ├── profiles/            tra cui il profilo "così com'è"
│   ├── extraction/          prodotti dell'estrazione (non fanno parte del programma),
│   │                        tra cui la .uc/ ricostruita dell'originale
│   ├── verification/        test a scatola nera, validi su ogni release
│   └── journal.md           diario dell'estrazione
└── gestionale-<specifica>/  release rigenerata, con i propri strumenti di build
```

Perché un progetto parallelo e non il programma dentro l'originale:

- il programma è la **fonte di verità** e il codice ne è una release: il programma dentro
  il codice direbbe il contrario;
- il programma **sopravvive** all'originale, che dopo la rigenerazione può essere dismesso;
- le release sono **più d'una** (l'originale e le nuove), e il programma non appartiene a
  nessuna di esse;
- l'originale resta **intatto** durante l'estrazione: la sua `.uc/` si ricostruisce in
  `extraction/` e si copia nell'originale solo se chi lo possiede lo decide.

La `.uc/` di una release non contraddice questa scelta: non contiene il programma, ne
registra solo l'impronta e le scelte della release.

Il suffisso `.uc` è una convenzione per le persone; gli strumenti riconoscono un programma
dal file `uc.md`.

