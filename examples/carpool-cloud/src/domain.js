// Il programma Passaggi: regole, azioni, reazioni, interrogazioni. Nessuna dipendenza dal cloud:
// `ctx` = { db: { all(sql, ...valori), transaction(fn) }, now: istante in ms, linkHash }.
import { DAYS, addDays, isDate, isTime, localMoment, mondayOf, weekday } from './time.js';

export class Refused extends Error {}
const refuse = (message) => { throw new Refused(message); };

export const DIRECTIONS = ['andata', 'ritorno'];

// Messaggi del programma, alla lettera.
const M = {
  familyName: 'Scrivi un nome di famiglia non ancora usato, al più 50 caratteri.',
  parentName: 'Scrivi il nome del genitore, al più 50 caratteri.',
  nameInFamily: 'Scrivi un nome non ancora usato in famiglia, al più 50 caratteri.',
  ownChildren: 'Puoi decidere solo per i tuoi figli.',
  place: 'Scrivi il luogo, al più 100 caratteri.',
  endAfterStart: "La fine deve essere dopo l'inizio.",
  organized: 'Ci sono già viaggi organizzati per questo allenamento.',
  seats: 'Indica quanti figli puoi portare, da 1 a 8.',
  twice: 'Guidi già in questa corsa.',
  waivedTwice: 'Hai già indicato che il passaggio non serve.',
  noPractice: "In questa data l'allenamento non c'è.",
  closed: 'Questa corsa è già chiusa.',
  tooFar: 'Si organizzano solo le prossime 4 settimane.',
  covered: 'I posti bastano già per tutti.',
  seatsForOwn: 'I posti devono bastare almeno per i tuoi figli.',
  ownCar: 'Puoi ritirare solo la tua auto.',
  waived: 'Hai indicato che il passaggio non serve.',
  aboard: "Tuo figlio è già su un'auto.",
  full: "Su quest'auto non ci sono più posti.",
  driverSetsTimes: 'Gli orari li fissa chi guida.',
  beforeStart: "All'andata si passa prima dell'inizio dell'allenamento.",
  afterEnd: "Al ritorno si arriva dopo la fine dell'allenamento.",
};

// Testi della release: valori non validi senza messaggio nel programma (elencati in .uc/release.md).
const R = {
  day: 'Scegli il giorno.',
  start: "Indica l'ora di inizio.",
  end: "Indica l'ora di fine.",
  time: "Indica l'orario.",
  run: 'Scegli la corsa.',
  monday: 'Indica il lunedì della settimana.',
  goneFamilyMember: 'Questo figlio non è più nel gruppo.',
  gonePractice: "Questo allenamento non c'è più.",
  goneRide: "Quest'auto non c'è più.",
  goneStop: "Questo figlio non è più sull'auto.",
  goneWaiver: 'Questa rinuncia non c\'è più.',
};

// ---------------------------------------------------------------- letture

const one = (ctx, sql, ...v) => ctx.db.all(sql, ...v)[0];
const RUN = 'practice_id = ? AND date = ? AND direction = ?';
const runKey = (run) => [run.practice.id, run.date, run.direction];

const practiceById = (ctx, id) => one(ctx, 'SELECT * FROM practice WHERE id = ?', id);
const childById = (ctx, id) => one(ctx, 'SELECT * FROM child WHERE id = ?', id);

function rideById(ctx, id) {
  const ride = one(ctx, 'SELECT * FROM ride WHERE id = ?', id);
  return ride && { ...ride, run: { practice: practiceById(ctx, ride.practice_id), date: ride.date, direction: ride.direction } };
}

function stopById(ctx, id) {
  const stop = one(ctx, 'SELECT * FROM stop WHERE id = ?', id);
  return stop && { ...stop, ride: rideById(ctx, stop.ride_id), child: childById(ctx, stop.child_id) };
}

function waiverById(ctx, id) {
  const w = one(ctx, 'SELECT * FROM waiver WHERE id = ?', id);
  return w && { ...w, child: childById(ctx, w.child_id), run: { practice: practiceById(ctx, w.practice_id), date: w.date, direction: w.direction } };
}

// ---------------------------------------------------------------- Module:Viaggi, Regole

/** La Chiusura di una Corsa. */
const closing = (run) => `${run.date} ${run.direction === 'andata' ? run.practice.start : run.practice.end}`;

/** Una Corsa è aperta quando adesso è prima della Chiusura. */
const isOpen = (ctx, run) => localMoment(ctx.now) < closing(run);

/** Figli da portare: quelli senza Esonero per la Corsa. */
const toCarry = (ctx, run) => ctx.db.all(
  `SELECT * FROM child WHERE id NOT IN (SELECT child_id FROM waiver WHERE ${RUN}) ORDER BY id`, ...runKey(run));

/** Figli senza passaggio: da portare, e senza Fermata in un Viaggio della Corsa. */
const withoutRide = (ctx, run) => {
  const aboard = new Set(ctx.db.all(
    `SELECT child_id FROM stop WHERE ride_id IN (SELECT id FROM ride WHERE ${RUN})`, ...runKey(run)).map((x) => x.child_id));
  return toCarry(ctx, run).filter((c) => !aboard.has(c.id));
};

/** Una Corsa è coperta quando i posti offerti bastano per i Figli da portare. */
const isCovered = (ctx, run) =>
  one(ctx, `SELECT COALESCE(SUM(seats), 0) AS n FROM ride WHERE ${RUN}`, ...runKey(run)).n >= toCarry(ctx, run).length;

/** La Disponibilità di un Viaggio. */
const available = (ctx, ride) => ride.seats - one(ctx, 'SELECT COUNT(*) AS n FROM stop WHERE ride_id = ?', ride.id).n;

const today = (ctx) => localMoment(ctx.now).slice(0, 10);

const hasOpenRide = (ctx, practice) => ctx.db.all('SELECT DISTINCT date, direction FROM ride WHERE practice_id = ?', practice.id)
  .some((r) => isOpen(ctx, { practice, ...r }));

/** I vincoli sempre veri: si controllano dopo gli effetti di ogni azione. */
function checkConstraints(ctx) {
  const any = (sql) => ctx.db.all(`${sql} LIMIT 1`).length > 0;
  if (any('SELECT 1 FROM family GROUP BY name_key HAVING COUNT(*) > 1')) refuse(M.familyName);
  if (any('SELECT 1 FROM parent GROUP BY family_id, name_key HAVING COUNT(*) > 1')) refuse(M.nameInFamily);
  if (any('SELECT 1 FROM child GROUP BY family_id, name_key HAVING COUNT(*) > 1')) refuse(M.nameInFamily);
  if (any('SELECT 1 FROM practice WHERE end <= start')) refuse(M.endAfterStart);
  if (any('SELECT 1 FROM ride GROUP BY practice_id, date, direction, driver_id HAVING COUNT(*) > 1')) refuse(M.twice);
  if (any('SELECT 1 FROM waiver GROUP BY practice_id, date, direction, child_id HAVING COUNT(*) > 1')) refuse(M.waivedTwice);
}

// ---------------------------------------------------------------- ingressi

/** Un testo su una riga: vale senza spazi iniziali e finali; vuoto è mancante. */
const text = (max, message) => (ctx, raw) => {
  const t = typeof raw === 'string' ? raw.trim().normalize('NFC') : '';
  return t && [...t].length <= max && !/[\r\n]/.test(t) ? t : refuse(message);
};
const nameKey = (name) => name.toLowerCase();
const time = (message) => (ctx, raw) => (isTime(raw) ? raw : refuse(message));
const day = (ctx, raw) => (DAYS.includes(raw) ? DAYS.indexOf(raw) : refuse(R.day));
const seats = (ctx, raw) => {
  const n = typeof raw === 'string' && /^\s*\d+\s*$/.test(raw) ? Number(raw) : raw;
  return Number.isInteger(n) && n >= 1 && n <= 8 ? n : refuse(M.seats);
};
const element = (find, message) => (ctx, raw) => (Number.isInteger(raw) && find(ctx, raw)) || refuse(message);
const run = (ctx, raw) => {
  if (!raw || !isDate(raw.date) || !DIRECTIONS.includes(raw.direction)) refuse(R.run);
  return { practice: element(practiceById, R.gonePractice)(ctx, raw.practice), date: raw.date, direction: raw.direction };
};
const practiceData = { day, place: text(100, M.place), start: time(R.start), end: time(R.end) };

// ---------------------------------------------------------------- azioni
// `when`: precondizioni nell'ordine del programma; `onInput` = dipende da un valore ancora da scrivere,
// quindi non dice se l'azione è disponibile ora.

const own = (child) => [(ctx, me, i) => child(i).family_id === me.family_id, M.ownChildren];
const open = (of) => [(ctx, me, i) => isOpen(ctx, of(i)), M.closed];
const onDay = [(ctx, me, i) => weekday(i.run.date) === i.run.practice.day, M.noPractice];
const within = [(ctx, me, i) => i.run.date <= addDays(today(ctx), 28), M.tooFar];

const insertParent = (ctx, familyId, name) => one(ctx,
  'INSERT INTO parent (family_id, name, name_key, link_hash) VALUES (?, ?, ?, ?) RETURNING id, name', familyId, name, nameKey(name), ctx.linkHash ?? null);
const insertFamily = (ctx, name) => one(ctx, 'INSERT INTO family (name, name_key) VALUES (?, ?) RETURNING id, name', name, nameKey(name));
const insertStop = (ctx, rideId, childId) => one(ctx, 'INSERT INTO stop (ride_id, child_id) VALUES (?, ?) RETURNING id', rideId, childId);

export const ACTIONS = {
  // Action:Aggiungi famiglia
  'add-family': {
    inputs: { familyName: text(50, M.familyName), parentName: text(50, M.parentName) },
    effect(ctx, me, i) {
      const family = insertFamily(ctx, i.familyName);
      return { ...family, parent: insertParent(ctx, family.id, i.parentName) };
    },
  },
  // Action:Aggiungi genitore
  'add-parent': {
    inputs: { name: text(50, M.nameInFamily) },
    effect: (ctx, me, i) => insertParent(ctx, me.family_id, i.name),
  },
  // Action:Aggiungi figlio
  'add-child': {
    inputs: { name: text(50, M.nameInFamily) },
    effect: (ctx, me, i) => one(ctx, 'INSERT INTO child (family_id, name, name_key) VALUES (?, ?, ?) RETURNING id, name',
      me.family_id, i.name, nameKey(i.name)),
  },
  // Action:Togli figlio
  'remove-child': {
    inputs: { child: element(childById, R.goneFamilyMember) },
    when: [own((i) => i.child)],
    effect(ctx, me, i) {
      ctx.db.all('DELETE FROM child WHERE id = ?', i.child.id);
      childDeleted(ctx, i.child);
    },
  },
  // Action:Aggiungi allenamento
  'add-practice': {
    inputs: practiceData,
    effect: (ctx, me, i) => one(ctx, 'INSERT INTO practice (day, place, start, end) VALUES (?, ?, ?, ?) RETURNING id',
      i.day, i.place, i.start, i.end),
  },
  // Action:Modifica allenamento
  'edit-practice': {
    inputs: { practice: element(practiceById, R.gonePractice), ...practiceData },
    effect(ctx, me, i) {
      const changed = ['day', 'place', 'start', 'end'].some((k) => i[k] !== i.practice[k]);
      if (changed && hasOpenRide(ctx, i.practice)) refuse(M.organized);
      ctx.db.all('UPDATE practice SET day = ?, place = ?, start = ?, end = ? WHERE id = ?', i.day, i.place, i.start, i.end, i.practice.id);
    },
  },
  // Action:Elimina allenamento
  'delete-practice': {
    inputs: { practice: element(practiceById, R.gonePractice) },
    effect(ctx, me, i) {
      if (hasOpenRide(ctx, i.practice)) refuse(M.organized);
      ctx.db.all('DELETE FROM practice WHERE id = ?', i.practice.id);
      practiceDeleted(ctx, i.practice);
    },
  },
  // Action:Offri auto
  'offer-car': {
    inputs: { run, seats },
    when: [
      onDay, open((i) => i.run), within,
      [(ctx, me, i) => !isCovered(ctx, i.run), M.covered],
      [(ctx, me, i) => i.seats >= withoutRide(ctx, i.run).filter((c) => c.family_id === me.family_id).length, M.seatsForOwn, 'onInput'],
    ],
    effect(ctx, me, i) {
      const mine = withoutRide(ctx, i.run).filter((c) => c.family_id === me.family_id);
      const ride = one(ctx, 'INSERT INTO ride (practice_id, date, direction, driver_id, seats) VALUES (?, ?, ?, ?, ?) RETURNING id',
        ...runKey(i.run), me.id, i.seats);
      for (const c of mine) insertStop(ctx, ride.id, c.id);
      return ride;
    },
  },
  // Action:Ritira auto
  'withdraw-car': {
    inputs: { ride: element(rideById, R.goneRide) },
    when: [[(ctx, me, i) => i.ride.driver_id === me.id, M.ownCar], open((i) => i.ride.run)],
    effect(ctx, me, i) {
      ctx.db.all('DELETE FROM stop WHERE ride_id = ?', i.ride.id);
      ctx.db.all('DELETE FROM ride WHERE id = ?', i.ride.id);
    },
  },
  // Action:Fai salire
  board: {
    inputs: { ride: element(rideById, R.goneRide), child: element(childById, R.goneFamilyMember) },
    when: [
      own((i) => i.child), open((i) => i.ride.run),
      [(ctx, me, i) => toCarry(ctx, i.ride.run).some((c) => c.id === i.child.id), M.waived],
      [(ctx, me, i) => withoutRide(ctx, i.ride.run).some((c) => c.id === i.child.id), M.aboard],
      [(ctx, me, i) => available(ctx, i.ride) >= 1, M.full],
    ],
    effect: (ctx, me, i) => insertStop(ctx, i.ride.id, i.child.id),
  },
  // Action:Fai scendere
  alight: {
    inputs: { stop: element(stopById, R.goneStop) },
    when: [own((i) => i.stop.child), open((i) => i.stop.ride.run)],
    effect(ctx, me, i) { ctx.db.all('DELETE FROM stop WHERE id = ?', i.stop.id); },
  },
  // Action:Fissa orario
  'set-time': {
    inputs: { stop: element(stopById, R.goneStop), time: time(R.time) },
    when: [
      [(ctx, me, i) => i.stop.ride.driver_id === me.id, M.driverSetsTimes], open((i) => i.stop.ride.run),
      [(ctx, me, i) => i.stop.ride.run.direction === 'ritorno' || i.time < i.stop.ride.run.practice.start, M.beforeStart, 'onInput'],
      [(ctx, me, i) => i.stop.ride.run.direction === 'andata' || i.time > i.stop.ride.run.practice.end, M.afterEnd, 'onInput'],
    ],
    effect(ctx, me, i) { ctx.db.all('UPDATE stop SET time = ? WHERE id = ?', i.time, i.stop.id); },
  },
  // Action:Rinuncia al passaggio
  waive: {
    inputs: { child: element(childById, R.goneFamilyMember), run },
    when: [own((i) => i.child), onDay, open((i) => i.run), within],
    effect(ctx, me, i) {
      ctx.db.all('INSERT INTO waiver (child_id, practice_id, date, direction) VALUES (?, ?, ?, ?)', i.child.id, ...runKey(i.run));
      ctx.db.all(`DELETE FROM stop WHERE child_id = ? AND ride_id IN (SELECT id FROM ride WHERE ${RUN})`, i.child.id, ...runKey(i.run));
    },
  },
  // Action:Richiedi passaggio
  'request-ride': {
    inputs: { waiver: element(waiverById, R.goneWaiver) },
    when: [own((i) => i.waiver.child), open((i) => i.waiver.run)],
    effect(ctx, me, i) { ctx.db.all('DELETE FROM waiver WHERE id = ?', i.waiver.id); },
  },
};

/** Reaction:Figlio tolto */
function childDeleted(ctx, child) {
  ctx.db.all('DELETE FROM stop WHERE child_id = ?', child.id);
  ctx.db.all('DELETE FROM waiver WHERE child_id = ?', child.id);
}

/** Reaction:Allenamento eliminato */
function practiceDeleted(ctx, practice) {
  ctx.db.all('DELETE FROM stop WHERE ride_id IN (SELECT id FROM ride WHERE practice_id = ?)', practice.id);
  ctx.db.all('DELETE FROM ride WHERE practice_id = ?', practice.id);
  ctx.db.all('DELETE FROM waiver WHERE practice_id = ?', practice.id);
}

/** Esegue un'azione: ingressi, precondizioni, effetti, vincoli; tutto o niente. */
export function perform(ctx, me, id, raw) {
  const action = ACTIONS[id];
  return ctx.db.transaction(() => {
    const input = {};
    for (const [k, parse] of Object.entries(action.inputs)) input[k] = parse(ctx, raw?.[k]);
    for (const [holds, message] of action.when ?? []) if (!holds(ctx, me, input)) refuse(message);
    const result = action.effect(ctx, me, input);
    checkConstraints(ctx);
    return result ?? null;
  });
}

/** Perché l'azione non si può eseguire ora, o null (convenzione "Azioni non eseguibili nelle schermate"). */
function blocked(ctx, me, id, input) {
  for (const [holds, message, onInput] of ACTIONS[id].when) if (!onInput && !holds(ctx, me, input)) return message;
  return null;
}

// ---------------------------------------------------------------- installazione e accesso

/** La prima Famiglia, che nessuna azione può creare (D-04). */
export function installFirstFamily(ctx, raw) {
  return ctx.db.transaction(() => {
    if (one(ctx, 'SELECT 1 FROM family LIMIT 1')) refuse('Il gruppo ha già una famiglia: le altre si aggiungono dal programma.');
    const { inputs, effect } = ACTIONS['add-family'];
    return effect(ctx, null, { familyName: inputs.familyName(ctx, raw?.familyName), parentName: inputs.parentName(ctx, raw?.parentName) });
  });
}

/** Un nuovo collegamento per un Genitore che l'ha perso: il vecchio smette di valere (D-03). */
export function renewLink(ctx, raw) {
  return ctx.db.transaction(() => {
    const key = (x) => nameKey(String(x ?? '').trim().normalize('NFC'));
    const parent = one(ctx, `SELECT p.id, p.name FROM parent p JOIN family f ON f.id = p.family_id
      WHERE p.name_key = ? AND f.name_key = ?`, key(raw?.parentName), key(raw?.familyName));
    if (!parent) refuse('Genitore non trovato.');
    ctx.db.all('UPDATE parent SET link_hash = ? WHERE id = ?', ctx.linkHash, parent.id);
    return parent;
  });
}

export const parentByLink = (ctx, hash) => one(ctx,
  'SELECT p.id, p.name, p.family_id, f.name AS family FROM parent p JOIN family f ON f.id = p.family_id WHERE p.link_hash = ?', hash);

// ---------------------------------------------------------------- interrogazioni e schermate

const byName = (a, b) => a.name.localeCompare(b.name, 'it', { sensitivity: 'accent' });
const showPractice = (p) => ({ id: p.id, day: DAYS[p.day], place: p.place, start: p.start, end: p.end });

function people(ctx) {
  const families = new Map(ctx.db.all('SELECT * FROM family').map((f) => [f.id, f.name]));
  const show = (x) => ({ id: x.id, name: x.name, family: families.get(x.family_id) });
  return {
    child: new Map(ctx.db.all('SELECT * FROM child').map((c) => [c.id, show(c)])),
    parent: new Map(ctx.db.all('SELECT * FROM parent').map((p) => [p.id, show(p)])),
    show,
  };
}

function describeRun(ctx, who, r) {
  const rides = ctx.db.all(`SELECT * FROM ride WHERE ${RUN} ORDER BY id`, ...runKey(r)).map((ride) => {
    const stops = ctx.db.all('SELECT * FROM stop WHERE ride_id = ? ORDER BY id', ride.id);
    return {
      id: ride.id, driver: who.parent.get(ride.driver_id), seats: ride.seats, available: ride.seats - stops.length,
      stops: stops.map((s) => ({ id: s.id, child: who.child.get(s.child_id), time: s.time })),
    };
  });
  return {
    practice: showPractice(r.practice), date: r.date, direction: r.direction, open: isOpen(ctx, r), rides,
    without: withoutRide(ctx, r).map(who.show),
    waivers: ctx.db.all(`SELECT * FROM waiver WHERE ${RUN} ORDER BY id`, ...runKey(r)).map((w) => ({ id: w.id, child: who.child.get(w.child_id) })),
  };
}

/** Query:Settimana. Senza `monday`, la settimana di oggi (Screen:Settimana, all'apertura). */
export function week(ctx, me, monday) {
  const start = monday ?? mondayOf(today(ctx));
  if (!isDate(start) || weekday(start) !== 0) refuse(R.monday);
  const practices = ctx.db.all('SELECT * FROM practice ORDER BY id');
  const runs = practices.flatMap((practice) => DIRECTIONS.map((direction) => ({ practice, date: addDays(start, practice.day), direction })));
  const order = (r) => `${r.date} ${r.practice.start} ${DIRECTIONS.indexOf(r.direction)}`;
  runs.sort((a, b) => (order(a) < order(b) ? -1 : order(a) > order(b) ? 1 : a.practice.id - b.practice.id));
  const who = people(ctx);
  return { monday: start, anyPractice: practices.length > 0, runs: runs.map((r) => describeRun(ctx, who, r)) };
}

/** Screen:Dettaglio corsa, con ciò che chi guarda può fare ora. */
export function runDetail(ctx, me, raw) {
  const r = run(ctx, raw);
  if (weekday(r.date) !== r.practice.day) refuse(M.noPractice);
  const mine = ctx.db.all('SELECT * FROM child WHERE family_id = ? ORDER BY name_key, id', me.family_id);
  const d = describeRun(ctx, people(ctx), r);
  d.rides.sort((a, b) => byName(a.driver, b.driver) || a.id - b.id);
  for (const ride of d.rides) {
    ride.stops.sort((a, b) => (a.time ?? '99').localeCompare(b.time ?? '99') || a.id - b.id);
    const full = rideById(ctx, ride.id);
    ride.mine = full.driver_id === me.id;
    ride.withdraw = blocked(ctx, me, 'withdraw-car', { ride: full });
    ride.board = mine.map((child) => ({ id: child.id, name: child.name, blocked: blocked(ctx, me, 'board', { ride: full, child }) }));
    for (const s of ride.stops) {
      const stop = stopById(ctx, s.id);
      s.alight = blocked(ctx, me, 'alight', { stop });
      s.setTime = blocked(ctx, me, 'set-time', { stop });
    }
  }
  d.without.sort((a, b) => byName(a, b) || a.id - b.id);
  d.waivers.sort((a, b) => byName(a.child, b.child) || a.id - b.id);
  for (const w of d.waivers) w.request = blocked(ctx, me, 'request-ride', { waiver: waiverById(ctx, w.id) });
  d.offer = blocked(ctx, me, 'offer-car', { run: r });
  d.waive = mine.map((child) => ({ id: child.id, name: child.name, blocked: blocked(ctx, me, 'waive', { child, run: r }) }));
  return d;
}

/** Screen:Allenamenti */
export const practices = (ctx) => ctx.db.all('SELECT * FROM practice ORDER BY day, start, id').map(showPractice);

/** Screen:Gruppo */
export function group(ctx, me) {
  const members = (table, id) => ctx.db.all(`SELECT id, name FROM ${table} WHERE family_id = ? ORDER BY id`, id).sort(byName);
  return ctx.db.all('SELECT * FROM family ORDER BY id').sort(byName).map((f) => ({
    id: f.id, name: f.name, mine: f.id === me.family_id, parents: members('parent', f.id), children: members('child', f.id),
  }));
}
