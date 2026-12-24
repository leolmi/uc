# Struttura di `<nome>.uc`

Nomi di file e cartelle in inglese; il testo nella lingua del programma.

```
<nome>.uc/
├── uc.md                     punto d'ingresso del programma
├── *.uc.md                   moduli
├── layouts/
│   └── original/             il layout dell'originale (strato 5)
│       ├── layout.uc.md
│       ├── style.uc.md
│       ├── windows.uc.md
│       └── materials/        schermate catturate, di riferimento
├── profiles/
│   └── as-is.profile.uc.md
├── extraction/               NON fa parte del programma
│   ├── origin.md             originale, revisioni, completezza dei sorgenti
│   ├── inventories/          prodotti da run_inventories.py (non si modificano a mano)
│   ├── additional-sources/   fonti fuori dai sorgenti (contratti, risposte di un mock)
│   ├── release/.uc/          la .uc/ ricostruita dell'originale (stack, componenti, scelte)
│   ├── glossary.md           termini scelti e loro fonte
│   ├── decisions.md          decisioni congelate, riusate da ogni estrazione ripetuta
│   ├── register.md           comportamenti incerti
│   ├── traceability.md       elemento UC → punti dell'originale
│   ├── coverage.md           ogni voce di ogni inventario → elemento UC / accidentale / rinviata / da esaminare
│   └── consolidation/        passi (pass-NN.json), riletture (review-NN.md), avvisi motivati
│                             (accepted.md), rinomine (renames.md), rapporto finale (report.md)
├── verification/             test a scatola nera, validi su ogni release
└── journal.md                cronologia dei passi e delle decisioni
```
