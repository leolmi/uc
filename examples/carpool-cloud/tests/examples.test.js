// Un test per ogni esempio del programma e per ogni riga delle tabelle di casi, con il nome dell'esempio.
import assert from 'node:assert/strict';
import { describe, test } from 'node:test';
import { NORTH, carla, carlaDrives, darioReturns, fourFamilies, fullCar, lucaWaived } from './world.js';

const FAMILY = 'Scrivi un nome di famiglia non ancora usato, al più 50 caratteri.';
const IN_FAMILY = 'Scrivi un nome non ancora usato in famiglia, al più 50 caratteri.';
const OWN = 'Puoi decidere solo per i tuoi figli.';
const CLOSED = 'Questa corsa è già chiusa.';
const ORGANIZED = 'Ci sono già viaggi organizzati per questo allenamento.';
const NO_PRACTICE = "In questa data l'allenamento non c'è.";
const TOO_FAR = 'Si organizzano solo le prossime 4 settimane.';
const CLOSING = '2027-01-12 17:30';

const members = async (w, family, kind) => (await w.sees('Carla', 'group')).find((f) => f.name === family)?.[kind].map((x) => x.name);

describe('Action:Aggiungi famiglia', () => {
  test('Nuova famiglia', async () => {
    const w = await carla();
    await w.ok('Carla', 'add-family', { familyName: 'Bianchi', parentName: 'Dario' });
    assert.deepEqual(await members(w, 'Bianchi', 'parents'), ['Dario']);
  });
  for (const name of ['', 'rossi']) {
    test(`Nome di famiglia non valido: "${name}"`, async () => {
      await (await carla()).rejected('Carla', 'add-family', { familyName: name, parentName: 'Dario' }, FAMILY);
    });
  }
  test('Famiglia senza genitore', async () => {
    await (await carla()).rejected('Carla', 'add-family', { familyName: 'Bianchi', parentName: '' }, 'Scrivi il nome del genitore, al più 50 caratteri.');
  });
});

describe('Action:Aggiungi genitore', () => {
  test('Secondo genitore', async () => {
    const w = await carla();
    await w.ok('Carla', 'add-parent', { name: 'Enrico' });
    assert.deepEqual(await members(w, 'Rossi', 'parents'), ['Carla', 'Enrico']);
  });
  test('Genitore già presente', async () => {
    await (await carla()).rejected('Carla', 'add-parent', { name: 'Carla' }, IN_FAMILY);
  });
});

describe('Action:Aggiungi figlio', () => {
  test('Primo figlio', async () => {
    const w = await carla();
    await w.ok('Carla', 'add-child', { name: 'Luca' });
    assert.deepEqual(await members(w, 'Rossi', 'children'), ['Luca']);
  });
  test('Figlio senza nome', async () => {
    await (await carla()).rejected('Carla', 'add-child', { name: '' }, IN_FAMILY);
  });
});

describe('Action:Togli figlio', () => {
  test('Un figlio lascia la squadra', async () => {
    const w = await carla();
    await w.ok('Carla', 'add-child', { name: 'Luca' });
    await w.ok('Carla', 'remove-child', { child: await w.child('Luca') });
    assert.deepEqual(await members(w, 'Rossi', 'children'), []);
  });
  test("Figlio di un'altra famiglia da togliere", async () => {
    const w = await carla();
    await w.family('Bianchi', 'Dario');
    await w.ok('Dario', 'add-child', { name: 'Sara' });
    await w.rejected('Carla', 'remove-child', { child: await w.child('Sara') }, OWN);
  });
});

describe('Action:Aggiungi allenamento', () => {
  test('Allenamento del martedì', async () => {
    const w = await carla();
    const { id } = await w.ok('Carla', 'add-practice', NORTH);
    assert.deepEqual(await w.sees('Carla', 'practices'), [{ id, ...NORTH }]);
  });
  test("Fine prima dell'inizio", async () => {
    await (await carla()).rejected('Carla', 'add-practice', { ...NORTH, end: '17:00' }, "La fine deve essere dopo l'inizio.");
  });
  test('Allenamento senza luogo', async () => {
    await (await carla()).rejected('Carla', 'add-practice', { ...NORTH, place: '' }, 'Scrivi il luogo, al più 100 caratteri.');
  });
});

describe('Action:Modifica allenamento', () => {
  test('Nuovo orario', async () => {
    const w = await carla();
    const { id } = await w.ok('Carla', 'add-practice', NORTH);
    await w.ok('Carla', 'edit-practice', { practice: id, ...NORTH, start: '18:00', end: '19:30' });
    const p = await w.practice();
    assert.deepEqual([p.start, p.end], ['18:00', '19:30']);
  });
});

describe('Action:Elimina allenamento', () => {
  test('Allenamento che non si fa più', async () => {
    const w = await carla();
    const { id } = await w.ok('Carla', 'add-practice', NORTH);
    await w.ok('Carla', 'delete-practice', { practice: id });
    assert.equal(await w.practice(), undefined);
  });
});

describe('Concept:Viaggio', () => {
  test('Un allenamento con viaggi organizzati non si elimina', async () => {
    const w = await carlaDrives(3);
    await w.rejected('Dario', 'delete-practice', { practice: (await w.practice()).id }, ORGANIZED);
  });
  test('Un allenamento con viaggi organizzati non si modifica', async () => {
    const w = await carlaDrives(3);
    await w.rejected('Dario', 'edit-practice', { practice: (await w.practice()).id, ...NORTH, start: '18:00', end: '19:30' }, ORGANIZED);
  });
});

describe('Action:Offri auto', () => {
  test('Primo genitore che si offre', async () => {
    const w = await fourFamilies();
    await w.offer('Carla', 3);
    const ride = await w.ride('Carla');
    assert.equal(ride.seats, 3);
    assert.deepEqual(ride.stops.map((s) => [s.child.name, s.time]), [['Luca', null]]);
    assert.deepEqual((await w.without()).sort(), ['Marta', 'Pietro', 'Sara']);
  });
  for (const [dario, date, seats, message] of [
    [3, '2027-01-12', 1, null],
    [4, '2027-01-12', 3, 'I posti bastano già per tutti.'],
    [3, '2027-01-12', 0, 'Indica quanti figli puoi portare, da 1 a 8.'],
    [3, '2027-01-05', 3, CLOSED],
    [3, '2027-02-09', 3, TOO_FAR],
    [3, '2027-01-13', 3, NO_PRACTICE],
  ]) {
    test(`Offerta dopo quella di Dario: ${dario}, ${date}, ${seats}`, async () => {
      const w = await fourFamilies();
      await w.offer('Dario', dario);
      const offer = { run: await w.run('andata', date), seats };
      if (message) return w.rejected('Carla', 'offer-car', offer, message);
      await w.ok('Carla', 'offer-car', offer);
      assert.equal((await w.ride('Carla')).seats, 1);
    });
  }
  test('Posti che non bastano per i propri figli', async () => {
    const w = await fourFamilies();
    await w.ok('Carla', 'add-child', { name: 'Giulia' });
    await w.rejected('Carla', 'offer-car', { run: await w.run(), seats: 1 }, 'I posti devono bastare almeno per i tuoi figli.');
  });
  test('Due auto dello stesso genitore', async () => {
    const w = await carlaDrives(3);
    await w.rejected('Carla', 'offer-car', { run: await w.run(), seats: 1 }, 'Guidi già in questa corsa.');
  });
});

describe('Action:Ritira auto', () => {
  test('Chi guida non può più', async () => {
    const w = await fullCar(4);
    await w.ok('Carla', 'withdraw-car', { ride: (await w.ride('Carla')).id });
    assert.equal(await w.ride('Carla'), undefined);
    const without = await w.without();
    assert.ok(without.includes('Luca') && without.includes('Sara'));
  });
  test('Auto di un altro genitore', async () => {
    const w = await fullCar(4);
    await w.rejected('Dario', 'withdraw-car', { ride: (await w.ride('Carla')).id }, 'Puoi ritirare solo la tua auto.');
  });
  test('Ritiro a corsa chiusa', async () => {
    const w = await fullCar(4);
    w.time = CLOSING;
    await w.rejected('Carla', 'withdraw-car', { ride: (await w.ride('Carla')).id }, CLOSED);
  });
});

describe('Action:Fai salire', () => {
  const board = async (w, parent, child, message) =>
    w.rejected(parent, 'board', { ride: (await w.ride('Carla')).id, child: await w.child(child) }, message);

  test('Sara sale con Carla', async () => {
    const w = await fullCar();
    const ride = await w.ride('Carla');
    assert.equal(ride.stops.find((s) => s.child.name === 'Sara').time, null);
    assert.equal(ride.available, 0);
  });
  test('Auto piena', async () => board(await fullCar(), 'Elena', 'Pietro', "Su quest'auto non ci sono più posti."));
  test("Figlio già su un'auto", async () => board(await fullCar(), 'Dario', 'Sara', "Tuo figlio è già su un'auto."));
  test('Figlio che non ha bisogno del passaggio', async () => {
    const w = await carlaDrives();
    await w.ok('Dario', 'waive', { child: await w.child('Sara'), run: await w.run() });
    await board(w, 'Dario', 'Sara', 'Hai indicato che il passaggio non serve.');
  });
  test("Figlio di un'altra famiglia da far salire", async () => board(await carlaDrives(), 'Elena', 'Sara', OWN));
  test('Salita a corsa chiusa', async () => {
    const w = await carlaDrives();
    w.time = CLOSING;
    await board(w, 'Dario', 'Sara', CLOSED);
  });
});

describe('Action:Fai scendere', () => {
  test("Sara lascia l'auto di Carla", async () => {
    const w = await fullCar();
    await w.ok('Dario', 'alight', { stop: (await w.stop('Sara')).id });
    assert.ok((await w.without()).includes('Sara'));
    assert.equal((await w.ride('Carla')).available, 1);
  });
  test("Figlio di un'altra famiglia da far scendere", async () => {
    const w = await fullCar();
    await w.rejected('Elena', 'alight', { stop: (await w.stop('Sara')).id }, OWN);
  });
  test('Discesa a corsa chiusa', async () => {
    const w = await fullCar();
    w.time = CLOSING;
    await w.rejected('Dario', 'alight', { stop: (await w.stop('Sara')).id }, CLOSED);
  });
});

describe('Action:Fissa orario', () => {
  test("Orari dell'andata: 17:05", async () => {
    const w = await fullCar();
    await w.ok('Carla', 'set-time', { stop: (await w.stop('Sara')).id, time: '17:05' });
    assert.equal((await w.stop('Sara')).time, '17:05');
  });
  test("Orari dell'andata: 17:30", async () => {
    const w = await fullCar();
    await w.rejected('Carla', 'set-time', { stop: (await w.stop('Sara')).id, time: '17:30' }, "All'andata si passa prima dell'inizio dell'allenamento.");
  });
  test('Orari del ritorno: 19:20', async () => {
    const w = await darioReturns();
    await w.ok('Dario', 'set-time', { stop: (await w.stop('Luca', 'ritorno')).id, time: '19:20' });
    assert.equal((await w.stop('Luca', 'ritorno')).time, '19:20');
  });
  test('Orari del ritorno: 19:00', async () => {
    const w = await darioReturns();
    await w.rejected('Dario', 'set-time', { stop: (await w.stop('Luca', 'ritorno')).id, time: '19:00' }, "Al ritorno si arriva dopo la fine dell'allenamento.");
  });
  test('Orario fissato da chi non guida', async () => {
    const w = await fullCar();
    await w.rejected('Dario', 'set-time', { stop: (await w.stop('Sara')).id, time: '17:05' }, 'Gli orari li fissa chi guida.');
  });
  test('Orario a corsa chiusa', async () => {
    const w = await fullCar();
    w.time = CLOSING;
    await w.rejected('Carla', 'set-time', { stop: (await w.stop('Sara')).id, time: '17:05' }, CLOSED);
  });
});

describe('Action:Rinuncia al passaggio', () => {
  test('Al ritorno lo prendo io', async () => {
    const w = await darioReturns();
    await w.ok('Carla', 'waive', { child: await w.child('Luca'), run: await w.run('ritorno') });
    const d = await w.detail('ritorno');
    assert.deepEqual(d.waivers.map((x) => x.child.name), ['Luca']);
    assert.ok(!d.without.some((c) => c.name === 'Luca'));
    assert.equal(await w.stop('Luca', 'ritorno'), undefined);
  });
  for (const [child, date, message] of [
    ['Sara', '2027-01-12', OWN], ['Luca', '2027-01-13', NO_PRACTICE], ['Luca', '2027-01-05', CLOSED], ['Luca', '2027-02-09', TOO_FAR],
  ]) {
    test(`Rinunce non accettate: ${child}, ${date}`, async () => {
      const w = await fourFamilies();
      await w.rejected('Carla', 'waive', { child: await w.child(child), run: await w.run('andata', date) }, message);
    });
  }
  test('Rinuncia ripetuta', async () => {
    const w = await lucaWaived();
    await w.rejected('Carla', 'waive', { child: await w.child('Luca'), run: await w.run() }, 'Hai già indicato che il passaggio non serve.');
  });
});

describe('Action:Richiedi passaggio', () => {
  const waiver = async (w) => (await w.detail()).waivers[0].id;
  test('Il passaggio serve di nuovo', async () => {
    const w = await lucaWaived();
    await w.ok('Carla', 'request-ride', { waiver: await waiver(w) });
    assert.ok((await w.without()).includes('Luca'));
  });
  test('Richiesta per il figlio di un altro', async () => {
    const w = await lucaWaived();
    await w.rejected('Dario', 'request-ride', { waiver: await waiver(w) }, OWN);
  });
  test('Richiesta a corsa chiusa', async () => {
    const w = await lucaWaived();
    w.time = CLOSING;
    await w.rejected('Carla', 'request-ride', { waiver: await waiver(w) }, CLOSED);
  });
});

describe('Reaction:Figlio tolto', () => {
  test('Il posto di un figlio tolto si libera', async () => {
    const w = await fullCar();
    await w.ok('Dario', 'remove-child', { child: await w.child('Sara') });
    assert.equal((await w.ride('Carla')).available, 1);
  });
});

describe('Reaction:Allenamento eliminato', () => {
  test("I viaggi passati si eliminano con l'allenamento", async () => {
    const w = await fourFamilies({ now: '2027-01-04 12:00' });
    await w.offer('Carla', 3, 'andata', '2027-01-05');
    w.time = '2027-01-10 12:00';
    assert.equal((await w.sees('Carla', 'week?monday=2027-01-04')).runs[0].rides.length, 1);
    await w.ok('Carla', 'delete-practice', { practice: (await w.practice()).id });
    // Un nuovo allenamento uguale non ritrova viaggi.
    await w.ok('Carla', 'add-practice', NORTH);
    assert.deepEqual((await w.sees('Carla', 'week?monday=2027-01-04')).runs.map((r) => r.rides.length), [0, 0]);
  });
});

describe('Query:Settimana', () => {
  test('Una settimana', async () => {
    const w = await fullCar();
    const { runs } = await w.sees('Elena', 'week?monday=2027-01-11');
    assert.deepEqual(runs.map((r) => [r.date, r.direction, r.rides.length, r.without.map((c) => c.name)]), [
      ['2027-01-12', 'andata', 1, ['Pietro', 'Marta']],
      ['2027-01-12', 'ritorno', 0, ['Luca', 'Sara', 'Pietro', 'Marta']],
    ]);
  });
});
