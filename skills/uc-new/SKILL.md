---
name: uc-new
description: >-
  Crea da zero un progetto UC (Uman-Code) intervistando l'utente: intento, attori e
  compiti, concetti, regole, azioni, esempi, schermate o servizi esposti, fino a un programma
  che supera il controllo e su cui ogni compito si può svolgere. Usare quando
  si chiede di "creare un progetto UC", "iniziare un programma UC", "descrivere in UC" un
  software che ancora non esiste. Se il software esiste già e se ne hanno i sorgenti usare
  `uc-extraction`; per lavorare in un progetto UC esistente usare `uc`.
---

# Nuovo progetto UC

Obiettivo: partire da un'idea e arrivare a un programma UC completo abbastanza da essere
realizzato, **scritto con l'utente e non al posto suo**: ogni regola del programma è una
decisione sua.

Riferimenti, nella radice del plugin (`${CLAUDE_PLUGIN_ROOT}`): `docs/03-language.md`
(linguaggio), `docs/07-ontology.md` (ontologia), `docs/02-architecture.md` (struttura del
progetto), `examples/library/` (un programma completo da cui prendere le forme),
`skills/uc-extraction/rules/canonical-forms.md` e `rules/ordering.md` (forma delle frasi e
ordine delle dichiarazioni). Strumenti: `<uc>` è
`python -I "${CLAUDE_PLUGIN_ROOT}/tools/uc.py"` (vedi la skill `uc`).

## Principi

1. **Poche domande per volta**, concrete, con una proposta: "Un socio può avere al più 3
   prestiti: va bene, o il limite è un altro?" è meglio di "Quali sono i limiti?".
2. **Niente tecnologia.** Se l'utente parla di database, framework o cloud, si annota per il
   profilo di realizzazione: non entra nel programma.
3. **Si scrive poco e si controlla spesso**: un modulo per volta, `check` dopo ogni modulo.
4. **Ciò che l'utente non ha deciso non si inventa**: si chiede, oppure si lascia fuori e si
   scrive in `Fuori perimetro:`.
5. **Gli esempi sono la prova** che una regola è stata capita: si scrivono con l'utente, con
   dati veri del suo dominio.
6. **Si parte da chi usa il software e da che cosa deve ottenere**, persona o altro software che
   sia. I compiti dicono che cosa serve; la struttura la dà il dominio, non le schermate.

## Procedimento

0. **L'idea.** Prima domanda, sempre: "Descrivimi l'idea in poche righe, oppure dammi il
   percorso di un file o di una cartella dove l'hai già descritta (testi, elenchi di
   funzionalità, schizzi, mockup)." Si accetta testo, percorsi o entrambi. I materiali si
   copiano nella cartella `draft/` del progetto (il testo dato a voce in `draft/idea.md`):
   restano come fonte dell'intento, non normativi e non controllati. Poi si leggono tutti,
   immagini comprese, e si propone all'utente una **prima mappa**: attori, compiti,
   concetti, schermate, azioni che i materiali mostrano; a parte ciò che riguarda l'aspetto
   (va a un layout, non al programma) e l'elenco di ciò che i materiali non dicono (regole, rifiuti,
   stati, limiti). I passi seguenti partono dalla mappa: si confermano le proposte e si
   chiede solo ciò che manca. Senza materiali si procede con l'intervista dal passo 1.
1. **Intento.** Chi usa il software, che problema ha oggi, che cosa gli serve, che cosa resta
   fuori. Nome del programma e cartella del progetto (in inglese, minuscolo). La lingua del
   programma è una di quelle che hanno un lessico in `tools/lexicon/`.
2. **Scheletro.** Creare la cartella e `uc.md` da `templates/uc.md`. Le convenzioni
   obbligatorie (linguaggio §11.1) non si chiedono una per una: si propongono **in blocco**
   i valori predefiniti del modello, solo quelle che servono (tre sempre; le altre se il
   programma usa giorni, importi, schermate), con il fuso orario dell'utente se è noto.
   "Vanno bene così, o ne cambi qualcuna?": l'utente accetta tutto o corregge una voce.
   Una convenzione che diventa necessaria dopo (per esempio il primo importo) si propone
   allo stesso modo quando serve. Se l'utente non può rispondere, valgono i predefiniti e
   nel riepilogo si elencano come non confermati.
3. **Attori e compiti.** Chi usa il software (persone, altri software, nessuno in diretta) e
   che cosa deve ottenere. Per ogni compito l'utente racconta come lo svolge: che cosa sa, che
   cosa decide, che cosa può andare storto, senza nominare schermate. Si scrivono in
   `draft/tasks.md`; forma e domande, diverse secondo il destinatario, in `guides/tasks.md`.
4. **Concetti e regole.** Dai racconti, le cose di cui il software tiene traccia, con attributi,
   stati e regole. Si divide per area del dominio, non per schermata né per compito: un modulo
   per area, più `external.uc.md` per i sistemi esterni e `interaction.uc.md` per le
   schermate.
5. **Azioni e interrogazioni**, un'area per volta, quelle che i compiti chiedono:
   chi può, che cosa serve, quando è rifiutata e con quale messaggio, che cosa cambia. Per ogni
   azione gli esempi: il caso normale e ogni rifiuto.
6. **Sistemi esterni** (posta, pagamenti, altri software): che cosa sanno fare e con quali
   esiti, mai quale prodotto li realizza.
7. **Interazione**, compito per compito. Per le persone: la schermata iniziale di ogni attore,
   che cosa vede e che cosa può fare in ogni schermata, come ci si sposta. Per gli altri
   software: i Servizi esposti, con le risposte che devono distinguere.
8. **Ripercorrere i compiti**: ogni compito di `draft/tasks.md` si percorre sul programma, dalla
   schermata iniziale o dalla richiesta fino al risultato; si mostra all'utente la tabella dei
   cammini con ciò che manca, è di troppo o si scopre tardi, e si corregge (`guides/tasks.md`,
   "Ripercorrere i compiti"). È il momento in cui l'utente vede il flusso prima della release.
   Poi si scrive `features.uc.md` (linguaggio §11.4), citato per ultimo in `Moduli:`: le
   **Funzionalità**, che cosa fa il sistema, con ogni azione in una sola; e i **Compiti**, dai
   racconti di `draft/tasks.md`, solo quelli il cui `Risultato:` dice più del nome dell'azione. Si
   propongono nomi e raggruppamento, decide l'utente. Se il programma ha poche azioni si può
   omettere. Sotto `# Programma:` va la sintesi: una frase che dice che cosa è il software.
9. **Controllo e rilettura**: `<uc> check <progetto>` senza errori; avvisi corretti o
   motivati; poi la rilettura di ciò che lo strumento non vede (skill `uc`, passo 5).
10. **Riepilogo all'utente**: la mappa da esplorare nel browser (`<uc> map <progetto>`),
    `<uc> index <progetto> --md`, le decisioni rimaste aperte e che
    cosa serve per realizzare: un profilo, anche uno di quelli pronti della skill
    `uc-realize` (`profiles/`), e facoltativamente un layout.

A ogni passo si mostra all'utente ciò che si è scritto e si aspetta la sua conferma prima del
passo successivo. Se l'utente ha già dato tutte le decisioni e non può rispondere, si procede
senza fermarsi: ciò che non ha deciso si lascia fuori e si elenca nel riepilogo finale come
decisione aperta, mai riempito con una scelta propria.

## Dove trovare le forme

| Che cosa | Dove |
|---|---|
| Compiti: racconto, domande, verifica | `guides/tasks.md` di questa skill |
| Funzionalità e Compiti nel programma | `docs/03-language.md` §11.4 e `examples/library/features.uc.md` |
| Attributi, regole, azioni, effetti | `skills/uc-extraction/rules/canonical-forms.md` (valgono per ogni programma, non solo per l'estrazione) |
| Attori (`# Attore:`), schermate, percorsi | `docs/03-language.md` §7 |
| Momenti e periodi (`dal X al Y`, `si sovrappone a`) | `docs/03-language.md` §2.2 e §2.4 |
| Attore come dato (`È:`), attore che ne estende un altro (`È un:`), `il <Attore> che esegue` | `docs/03-language.md` §7.1 e §6.1 |
| Interrogazioni | `docs/03-language.md` §6 e `examples/library/loans.uc.md` |
| Esempi, tabelle di casi | `docs/03-language.md` §9 |
| Convenzioni e moduli | `docs/03-language.md` §11 |
| Ordine delle dichiarazioni in un file | `skills/uc-extraction/rules/ordering.md` (O-10: concetti, valori, attori, azioni…) |

Un controllo senza errori dice che il programma è ben formato, non che è completo: le
condizioni restano testo libero, e lo strumento non sa se una parola come "si sovrappongono" è
stata definita. Per questo il passo 9 comprende la rilettura.

## Quando una forma manca

Se ciò che l'utente vuole dire non ha una forma nel linguaggio, non la si inventa: si propone
la forma più vicina fra quelle esistenti, oppure si scrive il comportamento nella descrizione
(non normativa) e lo si segnala come lacuna del linguaggio.
