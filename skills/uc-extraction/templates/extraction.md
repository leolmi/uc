# Modelli dei file di `extraction/`

## origin.md

```markdown
# Origine dell'estrazione

## Software originale
Percorso: `../<nome>` — sola lettura.

| Parte | Controllo di versione | Revisione di riferimento |
|---|---|---|

## Completezza dei sorgenti
| Mancanza | Come si è vista | Strati bloccati | Stato |
|---|---|---|---|

## Riservatezza
(vincoli dichiarati dall'utente)
```

## glossary.md

```markdown
| Termine | Fonte (N-S…) | Origine | Nome tecnico |
|---|---|---|---|
```

## decisions.md

```markdown
| # | Data | Ambito | Domanda | Decisione | Regola della skill |
|---|---|---|---|---|---|
```
`Regola della skill`: il codice della regola nata o applicata (C-…, N-…, F-…), oppure
"solo progetto" se la decisione non è generalizzabile.

## register.md

```markdown
| # | Categoria | Origine | Provenienza | Descrizione | Decisione |
|---|---|---|---|---|---|
```
Categorie: Difetto probabile, Regola divergente, Regola implicita della tecnologia, Calcolo
numerico, Tempo, Codice forse morto, Esito non gestito, Concorrenza, Comportamento storico.
Provenienza: letto, ricostruito, osservato, osservato (simulato), dedotto.

## traceability.md

```markdown
| Elemento UC | Origine | Regola |
|---|---|---|
```

## coverage.md

```markdown
| Inventario | Voce | Esito | Elemento UC o regola A-… |
|---|---|---|---|
```
Esito: `ricondotta`, `accidentale`, `da esaminare`.
