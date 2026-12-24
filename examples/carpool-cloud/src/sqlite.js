// Adattatore per `node:sqlite`: test e prova sul proprio computer (D-02).
import { DatabaseSync } from 'node:sqlite';

export function openDatabase(file = ':memory:') {
  const raw = new DatabaseSync(file);
  return {
    all: (sql, ...values) => raw.prepare(sql).all(...values),
    transaction(fn) {
      raw.exec('BEGIN IMMEDIATE');
      try {
        const result = fn();
        raw.exec('COMMIT');
        return result;
      } catch (e) {
        raw.exec('ROLLBACK');
        throw e;
      }
    },
    close: () => raw.close(),
  };
}
