<p align="center">
  <img src="docs/assets/hero.svg" alt="UC — Uman-Code: scrivi che cosa fa il software, l'AI sceglie come farlo" width="100%">
</p>

<p align="center">
  <b>Il software si descrive. Il codice si genera.</b><br>
  <sub>Linguaggio 0.1 · in definizione · plugin per Claude Code</sub>
</p>

---

**UC (Uman-Code)** è un linguaggio naturale strutturato per programmare.
Si scrive in italiano (o in inglese), si legge come un documento e ha **un solo significato**.
Un programma UC dice **che cosa** fa il software: concetti, regole, azioni, schermate, esempi.
Non dice **mai** con quale tecnologia farlo.
Il codice lo genera l'AI, sullo stack più adatto, e lo verifica contro il programma.

> Il codice UC è invariante rispetto alle scelte tecnologiche.
> Installazione, scala, piattaforma e portabilità cambiano la realizzazione, mai il programma.

## Il codice sorgente è il nuovo codice macchina

<p align="center">
  <img src="docs/assets/abstraction.svg" alt="La scala dell'astrazione: codice macchina, assembly, codice sorgente, UC" width="100%">
</p>

Nessuno scrive più in binario: lo fa il compilatore. UC parte da un'ipotesi semplice e radicale:
**con l'AI anche il codice sorgente diventa un prodotto derivato.** Il lavoro sale di un piano e
arriva dove sta il significato: che cosa deve fare il software, per chi e con quali regole.

Ne seguono due conseguenze.

- **Lo stack smette di essere una scelta per sempre.** Java o TypeScript, cloud o server in
  sede, web o telefono diventano dettagli di una *release*. Li decide l'AI in base al contesto
  d'uso e li rifà quando il contesto cambia. Il programma resta com'è.
- **Il software non invecchia insieme alla sua tecnologia.** Un gestionale di vent'anni fa,
  estratto in UC, si rigenera sullo stack di oggi, e domani su quello di domani.

## Com'è fatto un programma UC

```markdown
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

## Esempi

### Limite raggiunto
Dato:
- un Socio "Anna Bianchi" attivo con 5 Prestiti attivi non scaduti
- una Copia "C-002" disponibile
Quando: un Bibliotecario esegue Presta copia con Socio "Anna Bianchi" e Copia "C-002".
Allora: rifiutata con "Il socio ha raggiunto il limite di prestiti."
```

Un bibliotecario lo legge e dice *"sì, funziona così"*. Un'AI lo legge e non deve indovinare
niente: ogni termine con la maiuscola è definito, ogni rifiuto ha il suo messaggio, ogni esempio
diventa un test. Il testo viene da [examples/library](examples/library/loans.uc.md).

## Un programma, tante realizzazioni

<p align="center">
  <img src="docs/assets/flow.svg" alt="Programma, layout e profilo producono release su stack diversi; il software esistente si estrae in UC" width="100%">
</p>

| | Che cosa contiene | Quando cambia |
|---|---|---|
| **Programma** | il *cosa*: concetti, regole, azioni, schermate, esempi | quando cambia il dominio |
| **Layout** | l'*aspetto*: disposizione e stile, senza componenti né librerie | quando cambia la grafica |
| **Profilo** | il *contesto d'uso*: quanti utenti, dove, con quali vincoli e priorità | quando cambia chi lo usa |
| **Release** | codice, test e la cartella `.uc/`, con ogni decisione tecnica motivata e tracciata | si rigenera |

"Esattamente lo stesso software" non è una promessa sul codice: si **verifica**. Ogni
realizzazione, su qualunque stack, deve superare gli esempi e le proprietà del programma.

## Andata e ritorno

- **Scrittura (UC → software).** Si descrive il software, anche facendosi intervistare
  dall'AI. Si sceglie un profilo e un layout, e l'AI realizza una release. Le modifiche
  successive arrivano alla release in modo mirato, guidate dal *diff semantico* del programma
  e non da quello delle righe.
- **Estrazione (software → UC).** Un software esistente (Java/Spring, SQL/Oracle, Angular…)
  si traduce in UC in modo ripetibile: inventari deterministici, regole fisse, decisioni
  congelate, tracciabilità verso il codice originale. L'originale diventa la prima release, e
  modernizzarlo vuol dire rigenerarlo.

## I principi

| | |
|---|---|
| **Leggibile da chi conosce il dominio** | niente simboli oscuri, niente gergo tecnico obbligatorio |
| **Un solo significato** | una frase che ne ammette due è un errore del programma, non una scelta dell'AI |
| **Invariante rispetto alla tecnologia** | nessun database, framework o protocollo nel programma |
| **Nessuna ambiguità silenziosa** | dove il programma tace, l'AI chiede o applica una convenzione dichiarata |
| **Verificabile** | esempi e proprietà fanno parte del programma e diventano test |
| **Testo semplice** | Markdown, git, diff: nessuno strumento obbligatorio per leggerlo |

**Non è** un prompt: lo definisce, non chiede di inventarlo. **Non è** documentazione: *è* il
software. **Non è** low-code: non dipende da nessuna piattaforma. **Non è** COBOL: le parole
sono italiane, ma il contenuto è il *cosa*, non il *come*.

## Perché adesso

L'idea di descrivere il software senza la tecnologia è vecchia quanto l'informatica: COBOL,
MDA, UML eseguibile ci hanno provato. Mancava qualcosa che colmasse la distanza fra la
descrizione e il codice. Oggi c'è: un'AI che **legge** il linguaggio naturale, **scrive** codice
su qualunque stack e **verifica** il risultato. UC è il linguaggio che le dà un testo senza
ambiguità da cui partire. Lezioni e differenze sono in [Precedenti](docs/05-prior-art.md).

## Stato

UC è in **fase di definizione** (linguaggio 0.1). Oggi ci sono:

- la definizione del linguaggio e la sua [ontologia](docs/07-ontology.md);
- gli [strumenti deterministici del nucleo](tools/README.md): parser, controllo, indice, diff
  semantico (solo Python standard);
- un plugin per Claude Code con le skill per creare, mantenere, realizzare, evolvere ed
  estrarre un progetto UC;
- un esempio completo, la [Biblioteca](examples/library/uc.md), con due profili opposti.

Prossimi passi: l'interpretazione congelata (`uc.lock`), l'esecutore degli esempi e il primo
esperimento completo, cioè lo stesso programma su due stack diversi che superano gli stessi
esempi.

## Provalo (Claude Code)

```
/plugin marketplace add leolmi/uc
/plugin install uc@uman-code
```

Serve Python 3 (solo libreria standard). Dopo ogni scrittura di un file `.uc.md` il plugin
esegue il controllo e riporta all'AI gli errori di quel file.

| Skill | A che cosa serve |
|---|---|
| [uc-new](skills/uc-new/SKILL.md) | creare un progetto UC da zero, intervistando l'utente |
| [uc](skills/uc/SKILL.md) | lavorare in un progetto UC: orientarsi, modificare, controllare, vedere il diff semantico |
| [uc-realize](skills/uc-realize/SKILL.md) | realizzare una release: codice, test derivati dagli esempi, cartella `.uc/` |
| [uc-evolve](skills/uc-evolve/SKILL.md) | portare in una release le modifiche al programma, in modo puntuale |
| [uc-extraction](skills/uc-extraction/SKILL.md) | estrarre in modo ripetibile un programma UC da un software esistente |

## Documentazione

| Documento | Contenuto |
|---|---|
| [Visione e principi](docs/01-vision.md) | Che cos'è UC, perché, quali principi lo guidano |
| [Architettura](docs/02-architecture.md) | Programma, layout, profilo, interpretazione, release e `.uc/`, equivalenza |
| [Linguaggio (bozza 0.1)](docs/03-language.md) | Lessico, tipi, costrutti, sintassi, diagnostica |
| [Estrazione](docs/06-extraction.md) | Da software esistente a UC: i cinque strati, il procedimento, la verifica |
| [Ontologia](docs/07-ontology.md) | Il metamodello: classi, proprietà, vincoli, lessico |
| [Idee, dubbi, proposte](docs/04-ideas-doubts-proposals.md) | Questioni aperte, rischi, prossimi passi |
| [Precedenti e lezioni](docs/05-prior-art.md) | Linguaggi e approcci simili, e che cosa insegnano |
| [Glossario](docs/glossary.md) | I termini usati nella documentazione |

## Partecipa

UC è un'idea ambiziosa e ancora aperta. Le questioni da decidere, i dubbi e i rischi sono
raccolti in [Idee, dubbi, proposte](docs/04-ideas-doubts-proposals.md), ognuno con un codice
da citare. Critiche, casi reali e programmi d'esempio sono i contributi più preziosi.
