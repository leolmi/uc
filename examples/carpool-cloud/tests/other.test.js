// Prove non derivate da esempi (contate a parte): accesso, installazione, ordinamenti, atomicità, casi limite.
import assert from 'node:assert/strict';
import { describe, test } from 'node:test';
import { DatabaseSync } from 'node:sqlite';
import worker, { Group } from '../src/worker.js';
import { localMoment, mondayOf } from '../src/time.js';
import { NORTH, World, carla, carlaDrives, fourFamilies, fullCar, lucaWaived } from './world.js';

describe('Accesso (D-03)', () => {
  test('senza collegamento non si vede e non si fa niente', async () => {
    const w = await fourFamilies();
    for (const path of ['me', 'week', 'practices', 'group']) assert.equal((await w.request(path)).status, 401);
    assert.equal((await w.request('add-child', { body: { name: 'X' } })).status, 401);
    assert.equal((await w.request('week', { link: 'abc123' })).status, 401);
  });
  test('il collegamento apre la porta e resta fuori dalla portata della pagina', async () => {
    const w = await carla();
    const r = await w.request('enter', { body: { key: w.links.Carla } });
    assert.deepEqual(r.result, { name: 'Carla', family: 'Rossi' });
    assert.match(r.headers.get('Set-Cookie'), /HttpOnly; SameSite=Strict/);
    assert.equal((await w.request('enter', { body: { key: 'sbagliato' } })).status, 401);
  });
  test('un nuovo genitore entra con il collegamento dato a chi lo aggiunge', async () => {
    const w = await carla();
    w.links.Enrico = (await w.does('Carla', 'add-parent', { name: 'Enrico' })).key;
    assert.deepEqual(await w.sees('Enrico', 'me'), { name: 'Enrico', family: 'Rossi' });
  });
  test('un sito diverso non può far eseguire azioni', async () => {
    const w = await carla();
    const r = await w.request('add-child', { body: { name: 'X' }, link: w.links.Carla, headers: { Origin: 'http://altro.test' } });
    assert.equal(r.status, 403);
  });
  test('una richiesta sconosciuta non esegue niente', async () => {
    const w = await carla();
    for (const path of ['toString', 'constructor', 'niente']) assert.equal((await w.does('Carla', path)).status, 404);
  });
});

describe('Installazione (D-04)', () => {
  test('la prima famiglia si carica una volta sola, con il segreto', async () => {
    const w = new World();
    const names = { familyName: 'Rossi', parentName: 'Carla' };
    assert.equal((await w.install('first-family', names, 'sbagliata')).status, 401);
    assert.equal((await w.install('first-family', names)).status, 200);
    assert.equal((await w.install('first-family', { familyName: 'Altri', parentName: 'Ugo' })).status, 409);
  });
  test('un collegamento rifatto sostituisce il vecchio', async () => {
    const w = await carla();
    const { key } = await w.install('new-link', { familyName: 'rossi', parentName: 'carla' });
    assert.equal((await w.request('me', { link: w.links.Carla })).status, 401);
    assert.equal((await w.request('me', { link: key })).status, 200);
  });
});

describe('Testi e valori', () => {
  test('50 caratteri sì, 51 no; gli spazi intorno non contano', async () => {
    const w = await carla();
    await w.ok('Carla', 'add-child', { name: `  ${'à'.repeat(50)} ` });
    assert.deepEqual((await w.sees('Carla', 'group'))[0].children.map((c) => c.name), ['à'.repeat(50)]);
    await w.rejected('Carla', 'add-child', { name: 'b'.repeat(51) }, 'Scrivi un nome non ancora usato in famiglia, al più 50 caratteri.');
  });
  test('stesso nome in famiglie diverse', async () => {
    const w = await carla();
    await w.family('Bianchi', 'Dario');
    await w.ok('Carla', 'add-child', { name: 'Luca' });
    await w.ok('Dario', 'add-child', { name: 'Luca' });
  });
  test('valori mancanti o non validi: rifiutati senza effetti', async () => {
    const w = await carla();
    await w.rejected('Carla', 'add-practice', { ...NORTH, day: '' }, 'Scegli il giorno.');
    await w.rejected('Carla', 'add-practice', { ...NORTH, start: '' }, "Indica l'ora di inizio.");
    await w.rejected('Carla', 'add-practice', { ...NORTH, end: '25:00' }, "Indica l'ora di fine.");
    assert.deepEqual(await w.sees('Carla', 'practices'), []);
    assert.equal((await w.request('week?monday=2027-01-12', { link: w.links.Carla })).status, 409);
  });
  test('posti: 8 sì, 9 no, 2,5 no', async () => {
    const w = await fourFamilies();
    for (const seats of [9, 2.5, '', 'tre', null]) {
      await w.rejected('Carla', 'offer-car', { run: await w.run(), seats }, 'Indica quanti figli puoi portare, da 1 a 8.');
    }
    await w.offer('Carla', '8');
  });
});

describe('Regole che nessun esempio copre', () => {
  test('un rifiuto dopo gli effetti non lascia tracce', async () => {
    const w = await carla();
    await w.rejected('Carla', 'add-family', { familyName: 'ROSSI', parentName: 'Ugo' }, 'Scrivi un nome di famiglia non ancora usato, al più 50 caratteri.');
    assert.equal((await w.sees('Carla', 'group')).length, 1);
  });
  test("l'andata si chiude all'inizio, il ritorno alla fine", async () => {
    const w = await fourFamilies();
    w.time = '2027-01-12 17:29';
    assert.deepEqual([(await w.detail('andata')).open, (await w.detail('ritorno')).open], [true, true]);
    w.time = '2027-01-12 17:30';
    assert.deepEqual([(await w.detail('andata')).open, (await w.detail('ritorno')).open], [false, true]);
    w.time = '2027-01-12 19:00';
    assert.equal((await w.detail('ritorno')).open, false);
  });
  test('28 giorni sì, 29 no', async () => {
    const w = await fourFamilies({ now: '2027-01-12 12:00' });
    await w.offer('Carla', 3, 'andata', '2027-02-09');
    w.time = '2027-01-11 12:00';
    await w.rejected('Dario', 'offer-car', { run: await w.run('andata', '2027-02-09'), seats: 3 }, 'Si organizzano solo le prossime 4 settimane.');
  });
  test('con viaggi solo passati un allenamento si modifica', async () => {
    const w = await carlaDrives();
    w.time = '2027-01-12 17:30';
    await w.ok('Dario', 'edit-practice', { practice: (await w.practice()).id, ...NORTH, end: '19:30' });
  });
  test('una rinuncia abbassa i posti necessari', async () => {
    const w = await fourFamilies();
    await w.offer('Dario', 3);
    await w.ok('Carla', 'waive', { child: await w.child('Luca'), run: await w.run() });
    await w.rejected('Elena', 'offer-car', { run: await w.run(), seats: 1 }, 'I posti bastano già per tutti.');
  });
  test('due genitori vogliono insieme l\'ultimo posto: uno solo sale', async () => {
    const w = await carlaDrives();
    const ride = (await w.ride('Carla')).id;
    const [sara, pietro] = [await w.child('Sara'), await w.child('Pietro')];
    const r = await Promise.all([w.does('Dario', 'board', { ride, child: sara }), w.does('Elena', 'board', { ride, child: pietro })]);
    assert.deepEqual(r.map((x) => x.status).sort(), [200, 409]);
  });
});

describe('Schermate', () => {
  test("Dettaglio corsa: ordini, e ciò che non si può fare ora con il motivo", async () => {
    const w = await fullCar(3);
    await w.ok('Carla', 'set-time', { stop: (await w.stop('Sara')).id, time: '17:05' });
    await w.offer('Elena', 1);
    const d = await w.sees('Dario', `run?${new URLSearchParams(await w.run())}`);
    assert.deepEqual(d.rides.map((r) => r.driver.name), ['Carla', 'Elena']);
    const [car] = d.rides;
    assert.deepEqual(car.stops.map((s) => s.child.name), ['Sara', 'Luca']); // senza Orario in fondo
    assert.equal(car.mine, false);
    assert.deepEqual(car.stops.map((s) => s.alight), [null, 'Puoi decidere solo per i tuoi figli.']);
    assert.equal(car.stops[0].setTime, 'Gli orari li fissa chi guida.');
    assert.deepEqual(car.board, [{ id: await w.child('Sara'), name: 'Sara', blocked: "Tuo figlio è già su un'auto." }]);
    assert.equal(d.offer, 'I posti bastano già per tutti.');
  });
  test('Dettaglio corsa: dopo la chiusura', async () => {
    const w = await lucaWaived();
    w.time = '2027-01-12 17:30';
    const d = await w.detail();
    assert.deepEqual([d.offer, d.waive[0].blocked, d.waivers[0].request], Array(3).fill('Questa corsa è già chiusa.'));
  });
  test('Settimana: per data, inizio, verso; di oggi se non si dice quale', async () => {
    const w = await carla();
    for (const p of [{ ...NORTH, day: 'giovedì' }, { ...NORTH, place: 'B', start: '18:00' }, { ...NORTH, place: 'A' }]) await w.ok('Carla', 'add-practice', p);
    const week = await w.sees('Carla', 'week');
    assert.equal(week.monday, '2027-01-04');
    assert.deepEqual(week.runs.map((r) => `${r.date.slice(8)} ${r.practice.place} ${r.direction}`),
      ['05 A andata', '05 A ritorno', '05 B andata', '05 B ritorno', '07 Palestra Nord andata', '07 Palestra Nord ritorno']);
  });
  test('Allenamenti dal lunedì; Gruppo per nome', async () => {
    const w = await fourFamilies();
    await w.ok('Carla', 'add-practice', { ...NORTH, day: 'lunedì', place: 'Piscina' });
    assert.deepEqual((await w.sees('Carla', 'practices')).map((p) => p.place), ['Piscina', 'Palestra Nord']);
    assert.deepEqual((await w.sees('Carla', 'group')).map((f) => f.name), ['Bianchi', 'Neri', 'Rossi', 'Verdi']);
  });
});

test('Fuso orario: Roma, anche con l\'ora legale', () => {
  assert.equal(localMoment(Date.parse('2027-01-12T16:30:00Z')), '2027-01-12 17:30');
  assert.equal(localMoment(Date.parse('2027-07-12T22:30:00Z')), '2027-07-13 00:30');
  assert.equal(mondayOf('2027-01-10'), '2027-01-04');
});

test('Cloudflare simulato: le richieste arrivano all\'oggetto del gruppo', async () => {
  // Il vero ambiente non è provato qui: si imita solo la parte di storage che src/worker.js usa.
  const raw = new DatabaseSync(':memory:');
  const storage = {
    sql: { exec: (sql, ...v) => { const rows = raw.prepare(sql).all(...v); return { toArray: () => rows }; } },
    transactionSync(fn) {
      raw.exec('BEGIN');
      try { const r = fn(); raw.exec('COMMIT'); return r; } catch (e) { raw.exec('ROLLBACK'); throw e; }
    },
  };
  const object = new Group({ storage }, { INSTALL_KEY: 'k' });
  const env = { GROUP: { idFromName: (n) => n, get: () => object } };
  const res = await worker.fetch(new Request('https://passaggi.test/api/install/first-family', {
    method: 'POST', headers: { 'Content-Type': 'application/json', Authorization: 'Bearer k' }, body: JSON.stringify({ familyName: 'Rossi', parentName: 'Carla' }),
  }), env);
  const { key } = await res.json();
  const entered = await worker.fetch(new Request('https://passaggi.test/api/enter', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ key }) }), env);
  assert.match(entered.headers.get('Set-Cookie'), /; Secure$/);
  assert.equal((await worker.fetch(new Request('https://passaggi.test/altro'), env)).status, 404);
});
