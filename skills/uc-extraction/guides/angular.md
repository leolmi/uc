# Guida: frontend Angular

Vale da Angular 2 in poi. Inventario: `scripts/inv_angular.py` → `angular.json`, `angular.md`,
`configurations.json`, `messages.json`, `messages.md`.

## Dove sta ogni strato

| Strato | Dove cercare |
|---|---|
| 1. Regole | Validazioni dei moduli (`required`, `maxlength`, validatori), metadati dei campi |
| 2. Comportamento | Servizi che chiamano il backend; logica nei componenti prima delle chiamate (conferme, abilitazioni, calcoli) |
| 4. Verso l'interno | Route e guardie (permessi, conferma all'uscita), menu, componenti di pagina, `*ngIf` che nascondono azioni, testi tradotti |
| 5. Layout | Template, ordine dei campi, griglie, schede a linguette, stili |

## Insidie note

- **Interfacce generate da metadati.** Se i template delle pagine hanno pochi campi, le
  schermate sono costruite da configurazioni (costanti esportate con schemi di campi, tipi,
  lunghezze, obbligatorietà, liste di valori). In quel caso la fonte principale degli strati
  4 e 5 è `configurations.json`, non i template: ordine dei campi, campi nascosti, campi
  obbligatori, campi bloccati, valori predefiniti, filtri.
- **Liste di valori nel frontend** (codici con descrizione): sono le scelte e gli stati del
  dominio; le descrizioni sono chiavi di traduzione → `messages.md` dà le parole (C-11).
- **Percorsi di API costruiti dinamicamente** (`'x/update/{id}'`): l'inventario li elenca in
  "Percorsi di API nei sorgenti"; vanno confrontati con gli endpoint del backend.
- **Manuale utente fra le risorse** (`src/assets/*.pdf`): è la fonte N-S2 dei termini e spiega
  le regole che il codice applica senza nominarle (SKILL.md, passo 4).
- **Permessi per nome logico**: le guardie e i pulsanti controllano nomi come `x.edit`, tradotti
  in codici di funzione da una configurazione (`settings.json`, `proxy`); la tabella dei
  permessi va ricostruita da entrambe.
- **Componenti e pagine di prova** (route `test`, dati di esempio): accidentali (A-08).
- **Logica duplicata** tra frontend e backend (obbligatorietà, abilitazioni): riconciliare;
  le divergenze vanno nel registro.
