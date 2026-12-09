# Guida: script SQL e database Oracle

Inventario: `scripts/inv_sql_ddl.py` → `schema.json`, `schema.md`.

## Dove sta ogni strato

| Strato | Dove cercare |
|---|---|
| 1. Dati e regole | `CREATE TABLE`, `NOT NULL`, `CHECK`, `UNIQUE`, indici unici, chiavi esterne; `COMMENT ON` (spesso contengono significato e formati) |
| 2. Comportamento | Trigger, procedure, funzioni, package; job del database (`DBMS_SCHEDULER`, `DBMS_JOB`) |
| 4. Verso l'interno | Tabelle di utenti, profili, funzioni, menu: spesso i permessi sono **dati** (script DML) |
| Interrogazioni | Viste |

## Insidie note

- **Più script per lo stesso schema** (DDL di progetto, baseline esportate dal database,
  DML): l'inventario li unisce. Le differenze tra script per la stessa tabella vanno nel
  registro.
- **Vincoli incoerenti** (tipo numerico con `CHECK` su testi, colonne `NOT NULL` aggiunte
  dopo con `ALTER … MODIFY`): registro, categoria *Regola divergente*.
- **Date memorizzate come testo o numero** (`varchar2` con formato nel commento, `number(8)`
  AAAAMMGG): il tipo UC si ricava dal commento (C-16); precisione e fuso vanno decisi (registro).
- **Logica che non è negli script**: trigger e job creati a mano nel database. Se possibile,
  esportare il DDL dal database reale e confrontarlo con gli script del repository.
- **Tabelle del framework di autenticazione** (OAuth, sessioni): accidentali (A-12).
