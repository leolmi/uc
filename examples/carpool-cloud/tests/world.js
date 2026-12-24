// Il mondo degli esempi: si costruisce e si guarda solo con le richieste, come farebbe un Genitore.
import assert from 'node:assert/strict';
import { createService } from '../src/service.js';
import { openDatabase } from '../src/sqlite.js';

const KEY = 'chiave-di-prova';
/** Un'ora di gennaio nel fuso di progetto (UTC+1). */
export const at = (moment) => Date.parse(`${moment.replace(' ', 'T')}:00+01:00`);

export class World {
  constructor({ now = '2027-01-10 12:00', db = openDatabase() } = {}) {
    this.now = at(now);
    this.handle = createService({ db, installKey: KEY, clock: () => this.now });
    this.links = {};
  }

  set time(moment) { this.now = at(moment); }

  async request(path, { body, link, headers = {} } = {}) {
    const res = await this.handle(new Request(`http://prova.test/api/${path}`, {
      method: body ? 'POST' : 'GET',
      headers: { ...(body && { 'Content-Type': 'application/json' }), ...(link && { Cookie: `passaggi=${link}` }), ...headers },
      body: body && JSON.stringify(body),
    }));
    return { status: res.status, headers: res.headers, ...(await res.json()) };
  }

  install(command, body, key = KEY) {
    return this.request(`install/${command}`, { body, headers: { Authorization: `Bearer ${key}` } });
  }

  /** `un Genitore … della Famiglia …`: il primo dall'installazione, gli altri aggiunti da lui. */
  async family(familyName, parentName) {
    const first = Object.keys(this.links).length === 0;
    const r = first ? await this.install('first-family', { familyName, parentName })
      : await this.does(Object.keys(this.links)[0], 'add-family', { familyName, parentName });
    this.links[parentName] = r.key;
    return r;
  }

  does(parent, action, body = {}) {
    return this.request(action, { body, link: this.links[parent] });
  }

  async ok(parent, action, body) {
    const r = await this.does(parent, action, body);
    assert.equal(r.status, 200, `${action}: ${r.refused}`);
    return r.result;
  }

  async rejected(parent, action, body, message) {
    const r = await this.does(parent, action, body);
    assert.deepEqual([r.status, r.refused], [409, message]);
  }

  async sees(parent, path) {
    const r = await this.request(path, { link: this.links[parent] });
    assert.equal(r.status, 200, r.refused);
    return r.result;
  }

  async practice(place = 'Palestra Nord') {
    return (await this.sees('Carla', 'practices')).find((p) => p.place === place);
  }

  async child(name) {
    return (await this.sees('Carla', 'group')).flatMap((f) => f.children).find((c) => c.name === name)?.id;
  }

  async run(direction = 'andata', date = '2027-01-12') {
    return { practice: (await this.practice()).id, date, direction };
  }

  async detail(direction, date) {
    return this.sees('Carla', `run?${new URLSearchParams(await this.run(direction, date))}`);
  }

  async ride(driver, direction) {
    return (await this.detail(direction)).rides.find((r) => r.driver.name === driver);
  }

  async stop(child, direction) {
    return (await this.detail(direction)).rides.flatMap((r) => r.stops).find((s) => s.child.name === child);
  }

  async without(direction) {
    return (await this.detail(direction)).without.map((c) => c.name);
  }

  async offer(driver, seats, direction, date) {
    return this.ok(driver, 'offer-car', { run: await this.run(direction, date), seats });
  }

  async board(parent, child, driver, direction) {
    return this.ok(parent, 'board', { ride: (await this.ride(driver, direction)).id, child: await this.child(child) });
  }
}

/** `un Genitore "Carla" della Famiglia "Rossi"` */
export async function carla(options) {
  const w = new World(options);
  await w.family('Rossi', 'Carla');
  return w;
}

export const NORTH = { day: 'martedì', place: 'Palestra Nord', start: '17:30', end: '19:00' };

/** Dato di "Primo genitore che si offre". */
export async function fourFamilies(options) {
  const w = await carla(options);
  await w.ok('Carla', 'add-practice', NORTH);
  await w.ok('Carla', 'add-child', { name: 'Luca' });
  for (const [family, parent, child] of [['Bianchi', 'Dario', 'Sara'], ['Verdi', 'Elena', 'Pietro'], ['Neri', 'Fabio', 'Marta']]) {
    await w.family(family, parent);
    await w.ok(parent, 'add-child', { name: child });
  }
  return w;
}

/** Dato di "Sara sale con Carla". */
export async function carlaDrives(seats = 2) {
  const w = await fourFamilies();
  await w.offer('Carla', seats);
  return w;
}

/** Dato di "Auto piena". */
export async function fullCar(seats = 2) {
  const w = await carlaDrives(seats);
  await w.board('Dario', 'Sara', 'Carla');
  return w;
}

/** Dato di "Orari del ritorno". */
export async function darioReturns() {
  const w = await fourFamilies();
  await w.offer('Dario', 4, 'ritorno');
  await w.board('Carla', 'Luca', 'Dario', 'ritorno');
  return w;
}

/** Dato di "Rinuncia ripetuta". */
export async function lucaWaived() {
  const w = await fourFamilies();
  await w.ok('Carla', 'waive', { child: await w.child('Luca'), run: await w.run() });
  return w;
}
