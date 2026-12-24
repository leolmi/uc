// Un test per ogni proprietà del programma: molte sequenze casuali di azioni, sempre uguali (seme fisso).
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { fourFamilies } from './world.js';

function random(seed) {
  return (n) => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return Math.floor((seed / 2 ** 32) * n);
  };
}

async function explore(check) {
  let done = 0;
  for (let seed = 1; seed <= 12; seed++) {
    const pick = random(seed);
    const w = await fourFamilies();
    await w.ok('Carla', 'add-child', { name: 'Giulia' });
    const parents = Object.keys(w.links);
    const children = await Promise.all(['Luca', 'Giulia', 'Sara', 'Pietro', 'Marta'].map((c) => w.child(c)));
    for (let step = 0; step < 40; step++) {
      const direction = ['andata', 'ritorno'][pick(2)];
      const run = await w.run(direction);
      const d = await w.detail(direction);
      const ride = d.rides[pick(d.rides.length || 1)]?.id ?? 0;
      const stop = d.rides.flatMap((r) => r.stops)[pick(4)]?.id ?? 0;
      const waiver = d.waivers[0]?.id ?? 0;
      const child = children[pick(children.length)];
      const [action, body] = [
        ['offer-car', { run, seats: 1 + pick(3) }], ['board', { ride, child }], ['board', { ride, child }], ['board', { ride, child }],
        ['alight', { stop }], ['waive', { child, run }], ['request-ride', { waiver }], ['withdraw-car', { ride }],
      ][pick(8)];
      if ((await w.does(parents[pick(parents.length)], action, body)).status === 200) done++;
      for (const x of ['andata', 'ritorno']) check(await w.detail(x));
    }
  }
  assert.ok(done > 60, `solo ${done} azioni riuscite`);
}

test('Concept:Viaggio: le Fermate non superano mai il Numero di posti', () => explore((d) => {
  for (const r of d.rides) assert.ok(r.stops.length <= r.seats);
}));

test('Concept:Fermata: un Figlio non ha mai due Fermate in Viaggi della stessa Corsa', () => explore((d) => {
  const ids = d.rides.flatMap((r) => r.stops.map((s) => s.child.id));
  assert.equal(new Set(ids).size, ids.length);
}));
