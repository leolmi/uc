// Tabelle: un concetto per tabella. `id` crescente = ordine di creazione (linguaggio §6.5).
// `name_key` è il nome come si confronta (convenzione "Confronto testi").
export const SCHEMA = [
  `CREATE TABLE IF NOT EXISTS family (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, name_key TEXT NOT NULL)`,
  `CREATE TABLE IF NOT EXISTS parent (id INTEGER PRIMARY KEY AUTOINCREMENT, family_id INTEGER NOT NULL,
     name TEXT NOT NULL, name_key TEXT NOT NULL, link_hash TEXT)`,
  `CREATE UNIQUE INDEX IF NOT EXISTS parent_link ON parent (link_hash)`,
  `CREATE TABLE IF NOT EXISTS child (id INTEGER PRIMARY KEY AUTOINCREMENT, family_id INTEGER NOT NULL,
     name TEXT NOT NULL, name_key TEXT NOT NULL)`,
  `CREATE TABLE IF NOT EXISTS practice (id INTEGER PRIMARY KEY AUTOINCREMENT, day INTEGER NOT NULL,
     place TEXT NOT NULL, start TEXT NOT NULL, end TEXT NOT NULL)`,
  // Value:Corsa = practice_id + date + direction
  `CREATE TABLE IF NOT EXISTS ride (id INTEGER PRIMARY KEY AUTOINCREMENT, practice_id INTEGER NOT NULL,
     date TEXT NOT NULL, direction TEXT NOT NULL, driver_id INTEGER NOT NULL, seats INTEGER NOT NULL)`,
  `CREATE INDEX IF NOT EXISTS ride_run ON ride (practice_id, date, direction)`,
  `CREATE TABLE IF NOT EXISTS stop (id INTEGER PRIMARY KEY AUTOINCREMENT, ride_id INTEGER NOT NULL,
     child_id INTEGER NOT NULL, time TEXT)`,
  `CREATE INDEX IF NOT EXISTS stop_ride ON stop (ride_id)`,
  `CREATE TABLE IF NOT EXISTS waiver (id INTEGER PRIMARY KEY AUTOINCREMENT, child_id INTEGER NOT NULL,
     practice_id INTEGER NOT NULL, date TEXT NOT NULL, direction TEXT NOT NULL)`,
  `CREATE INDEX IF NOT EXISTS waiver_run ON waiver (practice_id, date, direction)`,
];
