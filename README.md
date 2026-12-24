<p align="center">
  <img src="docs/assets/hero.svg" alt="UC — Uman-Code: write what the software does, AI chooses how to build it" width="100%">
</p>

<p align="center">
  <b>Software is described. Code is generated.</b><br>
  <sub>Language 0.1 · work in progress · plugin for Claude Code</sub>
</p>

---

**UC (Uman-Code)** is a structured natural language for programming.
It is written in the words of your own language, reads like a document and has **only one meaning**.
A UC program says **what** the software does: concepts, rules, actions, screens, examples.
It **never** says which technology to use.
AI generates the code, on the most suitable stack, and verifies it against the program.

> UC code does not change with technology choices.
> Installation, scale, platform and portability change the realization, never the program.

## Source code is the new machine code

<p align="center">
  <img src="docs/assets/abstraction.svg" alt="The ladder of abstraction: machine code, assembly, source code, UC" width="100%">
</p>

Nobody writes binary anymore: the compiler does. UC starts from a simple, radical hypothesis:
**with AI, source code becomes a derived product too.** The work moves up one floor, to where
the meaning is: what the software must do, for whom and by which rules.

Two consequences follow.

- **The stack is no longer a choice for life.** Java or TypeScript, cloud or on-premises server,
  web or phone become details of a *release*. AI decides them from the context of use, and
  decides again when the context changes. The program stays as it is.
- **Software does not age along with its technology.** A twenty-year-old business application,
  extracted into UC, can be regenerated on today's stack, and tomorrow on tomorrow's.

## What a UC program looks like

```markdown
# Action: Lend copy

Who: a Librarian.

Requires:
- a Member
- a Copy

When:
- the Member is active, otherwise "The member's card is not active."
- the Member has no overdue Loans, otherwise "The member has overdue loans to return."
- the Copy is available, otherwise "The copy is not available."

Effect:
- a Loan is created with Member the Member, Copy the Copy, Start date today
- the Status of the Copy becomes on loan

## Examples

### Limit reached
Given:
- an active Member "Anna Bianchi" with 5 active Loans that are not overdue
- an available Copy "C-002"
When: a Librarian performs Lend copy with Member "Anna Bianchi" and Copy "C-002".
Then: rejected with "The member has reached the loan limit."
```

A librarian reads it and says *"yes, that's how it works"*. An AI reads it and has nothing to
guess: every capitalized term is defined, every rejection has its message, every example becomes
a test.

> This is an English rendering of an excerpt from [examples/library](examples/library/loans.uc.md),
> which is written in Italian. Keywords are designed to be localized, but **today the tools only
> read Italian programs**: the English lexicon does not exist yet.

## One program, many realizations

<p align="center">
  <img src="docs/assets/flow.svg" alt="Program, layout and profile produce releases on different stacks; existing software is extracted into UC" width="100%">
</p>

| | What it contains | When it changes |
|---|---|---|
| **Program** | the *what*: concepts, rules, actions, screens, examples | when the domain changes |
| **Layout** | the *look*: arrangement and style, with no components or libraries | when the visual design changes |
| **Profile** | the *context of use*: how many users, where, with which constraints and priorities | when the people using it change |
| **Release** | code, tests and the `.uc/` folder, with every technical decision justified and traced | it is regenerated |

"Exactly the same software" is not a promise about the code: it is **verified**. Every
realization, on any stack, must pass the program's examples and properties.

## There and back

- **Writing (UC → software).** You describe the software, letting the AI interview you if you
  like. You choose a profile and a layout, and the AI builds a release. Later changes reach the
  release in a targeted way, driven by the *semantic diff* of the program rather than a
  line-by-line one.
- **Extraction (software → UC).** Existing software (Java/Spring, SQL/Oracle, Angular…) is
  translated into UC in a repeatable way: deterministic inventories, fixed rules, frozen
  decisions, traceability back to the original code. The original becomes the first release, and
  modernizing it means regenerating it.

## Principles

| | |
|---|---|
| **Readable by those who know the domain** | no obscure symbols, no mandatory technical jargon |
| **Only one meaning** | a sentence that allows two is an error in the program, not a choice for the AI |
| **Technology-independent** | no database, framework or protocol in the program |
| **No silent ambiguity** | where the program is silent, the AI asks or applies a declared convention |
| **Verifiable** | examples and properties are part of the program and become tests |
| **Plain text** | Markdown, git, diff: no tool is required to read it |

**It is not** a prompt: it defines the software, it does not ask for it to be invented. **It is
not** documentation: it *is* the software. **It is not** low-code: it depends on no platform.
**It is not** COBOL: the words are those of a natural language, but the content is the *what*,
not the *how*.

## Why now

The idea of describing software without its technology is as old as computing: COBOL, MDA and
executable UML all tried. Something was missing to bridge the gap between the description and the
code. Now it exists: an AI that **reads** natural language, **writes** code on any stack and
**verifies** the result. UC is the language that gives it an unambiguous text to start from.
Lessons and differences are in [Prior art](docs/05-prior-art.md).

## Status

UC is **being defined** (language 0.1). Today there are:

- the language definition and its [ontology](docs/07-ontology.md);
- the [deterministic core tools](tools/README.md): parser, checker, index, semantic diff
  (standard Python only);
- a plugin for Claude Code with skills to create, maintain, realize, evolve and extract a UC
  project;
- a complete example, the [Library](examples/library/uc.md), with two opposite profiles.

Next steps: the frozen interpretation (`uc.lock`), the example runner and the first complete
experiment, that is, the same program on two different stacks passing the same examples.

## Try it (Claude Code)

```
/plugin marketplace add leolmi/uc
/plugin install uc@uman-code
```

To update it, from the terminal:

```
claude plugin marketplace update uman-code
claude plugin update uc@uman-code
```

The plugin has no version number: every commit is a new version, so an update always sees it.

Python 3 is required (standard library only). Every time a `.uc.md` file is written, the plugin
runs the checker and reports that file's errors to the AI.

| Skill | What it is for |
|---|---|
| [uc-new](skills/uc-new/SKILL.md) | create a UC project from scratch by interviewing the user |
| [uc](skills/uc/SKILL.md) | work in a UC project: find your way around, edit, check, see the semantic diff |
| [uc-realize](skills/uc-realize/SKILL.md) | build a release: code, tests derived from the examples, `.uc/` folder |
| [uc-evolve](skills/uc-evolve/SKILL.md) | bring program changes into a release, touching only what changed |
| [uc-extraction](skills/uc-extraction/SKILL.md) | extract a UC program from existing software in a repeatable way |

## Documentation

The documentation is currently in Italian.

| Document | Contents |
|---|---|
| [Vision and principles](docs/01-vision.md) | What UC is, why, and the principles that guide it |
| [Architecture](docs/02-architecture.md) | Program, layout, profile, interpretation, release and `.uc/`, equivalence |
| [Language (draft 0.1)](docs/03-language.md) | Lexicon, types, constructs, syntax, diagnostics |
| [Extraction](docs/06-extraction.md) | From existing software to UC: the five layers, the procedure, verification |
| [Ontology](docs/07-ontology.md) | The metamodel: classes, properties, constraints, lexicon |
| [Ideas, doubts, proposals](docs/04-ideas-doubts-proposals.md) | Open questions, risks, next steps |
| [Prior art and lessons](docs/05-prior-art.md) | Similar languages and approaches, and what they teach |
| [Glossary](docs/glossary.md) | The terms used in the documentation |

## Get involved

UC is an ambitious idea and still an open one. The decisions to make, the doubts and the risks
are collected in [Ideas, doubts, proposals](docs/04-ideas-doubts-proposals.md), each with a code
to cite. Criticism, real cases and example programs are the most valuable contributions.

## License

Copyright 2026 leolmi. Released under the [Apache License 2.0](LICENSE).
