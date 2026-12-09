# UC — Uman-Code

UC è un linguaggio per descrivere il software in una forma **comprensibile agli umani**
e **interpretabile senza ambiguità da un'AI**.

Un programma UC dice *che cosa* fa il software, mai *con quale tecnologia* lo fa.
L'AI legge il programma UC, sceglie lo stack più adatto agli obiettivi d'uso e
produce una realizzazione il cui comportamento è verificabilmente lo stesso,
qualunque sia la tecnologia scelta.

> Il codice UC è invariante rispetto alle scelte tecnologiche.
> Installazione, scala, piattaforma e portabilità cambiano la realizzazione, mai il programma UC.

## Stato

Fase di definizione (linguaggio 0.1). Ci sono gli strumenti deterministici del nucleo
([tools](tools/README.md): parser, controllo, indice, diff semantico) e un plugin per Claude Code
con le skill per creare, mantenere, estrarre, realizzare ed evolvere un progetto UC.

## Installazione (Claude Code)

```
/plugin marketplace add leolmi/uc
/plugin install uc@uman-code
```

Serve Python 3 (solo libreria standard). Dopo ogni scrittura di un file `.uc.md` il plugin
esegue il controllo e riporta all'AI gli errori di quel file.

## Documentazione

| Documento | Contenuto |
|---|---|
| [Visione e principi](docs/01-vision.md) | Che cos'è UC, perché, quali principi lo guidano |
| [Architettura](docs/02-architecture.md) | Programma UC, layout, profilo, interpretazione, release e `.uc/`, equivalenza |
| [Definizione del linguaggio (bozza 0.1)](docs/03-language.md) | Lessico, tipi, costrutti, sintassi |
| [Estrazione](docs/06-extraction.md) | Da software esistente a UC: i cinque strati, fonti, procedimento, prodotti, verifica |
| [Ontologia](docs/07-ontology.md) | Il metamodello: classi, proprietà, vincoli; identificatori in inglese e lessico italiano |
| [Idee, dubbi, proposte](docs/04-ideas-doubts-proposals.md) | Questioni aperte, rischi, proposte da valutare |
| [Precedenti e lezioni](docs/05-prior-art.md) | Linguaggi e approcci simili e cosa ci insegnano |
| [Glossario](docs/glossary.md) | Termini usati in questa documentazione |

## Skill

- [uc](skills/uc/SKILL.md) — lavorare in un progetto UC: orientarsi con l'indice, modificare,
  controllare, vedere la differenza semantica.
- [uc-new](skills/uc-new/SKILL.md) — creare un progetto UC da zero, intervistando l'utente.
- [uc-realize](skills/uc-realize/SKILL.md) — realizzare una release: codice, test derivati dagli
  esempi e la cartella `.uc/` con impronta, decisioni e tracciabilità.
- [uc-evolve](skills/uc-evolve/SKILL.md) — portare in una release le modifiche al programma, in
  modo puntuale: differenza semantica, solo il codice tracciato, migrazione dei dati.
- [uc-extraction](skills/uc-extraction/SKILL.md) — estrazione ripetibile di un programma UC da
  un software esistente: script di inventario deterministici e regole di corrispondenza,
  nomenclatura, forme canoniche e ordinamento.

## Esempi

- [Biblioteca](examples/library/uc.md) — un programma UC con due profili di realizzazione diversi
  (biblioteca di quartiere e rete nazionale): stesso UC, stack opposti. Il funzionamento
  offline della rete nazionale indebolisce però una regola del programma: è il caso aperto C4.
