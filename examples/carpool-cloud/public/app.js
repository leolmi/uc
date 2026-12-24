// Le quattro schermate (Module:Interazione). Ogni schermata ha il suo indirizzo dopo `#`.
const screen = document.getElementById('screen');
const toastBox = document.getElementById('toast');
const DAYS = ['lunedì', 'martedì', 'mercoledì', 'giovedì', 'venerdì', 'sabato', 'domenica'];

// ---------------------------------------------------------------- mattoni

function h(tag, props = {}, ...children) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (k in el && k !== 'list') el[k] = v;
    else el.setAttribute(k, v);
  }
  el.append(...children.flat(Infinity).filter((c) => c !== null && c !== undefined && c !== false));
  return el;
}

const card = (...c) => h('section', { className: 'card' }, ...c);
const row = (...c) => h('div', { className: 'row' }, ...c);
const list = (items, show) => h('ul', {}, items.map((x) => h('li', {}, show(x))));
const link = (hash, label) => h('a', { href: hash }, label);
/** Una persona: Nome e Nome della Famiglia (`Identificato da:`). */
const person = (p) => h('span', {}, p.name, ' ', h('span', { className: 'soft small' }, p.family));

let toastTimer;
function toast(message) {
  toastBox.textContent = message;
  toastBox.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { toastBox.hidden = true; }, 5000);
}

function confirmed(message) {
  const box = document.getElementById('confirm');
  box.querySelector('p').textContent = message;
  return new Promise((resolve) => {
    let answer = false;
    for (const b of box.querySelectorAll('button')) b.onclick = () => { answer = b.value === 'yes'; box.close(); };
    box.onclose = () => resolve(answer);
    box.showModal();
  });
}

const utc = (date) => new Date(`${date}T00:00:00Z`);
const longDate = (date) => new Intl.DateTimeFormat('it-IT', { timeZone: 'UTC', weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }).format(utc(date));
const shortDate = (date) => new Intl.DateTimeFormat('it-IT', { timeZone: 'UTC', day: 'numeric', month: 'long' }).format(utc(date));
const plusDays = (date, n) => new Date(utc(date).getTime() + n * 864e5).toISOString().slice(0, 10);

// ---------------------------------------------------------------- richieste

class Refused extends Error {}

async function call(path, body) {
  let res;
  try {
    res = await fetch(`/api/${path}`, body && { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  } catch {
    throw new Refused('Collegamento non riuscito: riprova.');
  }
  if (res.status === 401) throw new Refused('Per entrare apri il tuo collegamento personale.');
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Refused(data.refused ?? 'Qualcosa non ha funzionato: riprova.');
  return data;
}

// ---------------------------------------------------------------- azioni

/** Un pulsante; se `blocked`, si vede non disponibile e premendolo dice perché. */
function button(label, blocked, act, props = {}) {
  return h('button', {
    type: 'button', ...props, 'aria-disabled': blocked ? 'true' : 'false', title: blocked ?? '',
    onclick: () => (blocked ? toast(blocked) : act()),
  }, label);
}

/** Esegue un'azione e rilegge la schermata: ciò che si vede corrisponde ai dati (linguaggio §7.2). */
async function act(id, body, question) {
  if (question && !(await confirmed(question))) return;
  if (!(await mayLeave())) return;
  try {
    await call(id, body);
  } catch (e) {
    toast(e.message);
  }
  await render();
}

/** Un modulo: campi, un pulsante, e il rifiuto accanto. `done` riceve la risposta. */
function form(label, fields, submit, { blocked = null, done } = {}) {
  const error = h('p', { className: 'error', role: 'alert' });
  const el = h('form', {
    noValidate: true,
    oninput: () => { el.dataset.dirty = '1'; },
    onsubmit: async (ev) => {
      ev.preventDefault();
      if (blocked) return toast(blocked);
      error.textContent = '';
      const send = el.querySelector('button');
      send.disabled = true;
      try {
        const answer = await submit(Object.fromEntries(new FormData(el)));
        delete el.dataset.dirty;
        if (await mayLeave()) await render();
        done?.(answer);
      } catch (e) {
        if (!(e instanceof Refused)) throw e;
        error.textContent = e.message;
      } finally {
        send.disabled = false;
      }
    },
  }, h('div', { className: 'fields' }, fields,
    h('button', { className: blocked ? '' : 'main', 'aria-disabled': blocked ? 'true' : 'false', title: blocked ?? '' }, label)), error);
  return el;
}

const field = (label, name, props = {}) => h('label', {}, label, h('input', { name, autocomplete: 'off', ...props }));

// ---------------------------------------------------------------- modifiche non salvate

const dirty = () => screen.querySelector('form[data-dirty]') !== null;
const mayLeave = async () => !dirty() || confirmed('I dati che hai scritto e non inviato andranno persi. Continuare?');
window.addEventListener('beforeunload', (e) => { if (dirty()) e.preventDefault(); });

// ---------------------------------------------------------------- Screen:Settimana

async function weekScreen(monday) {
  const { result: w } = await call(monday ? `week?monday=${monday}` : 'week');
  const days = [...new Set(w.runs.map((r) => r.date))];
  return ['Settimana', [
    h('h1', {}, `Settimana dal ${shortDate(w.monday)} al ${shortDate(plusDays(w.monday, 6))}`),
    h('nav', { className: 'row' }, link(`#/week/${plusDays(w.monday, -7)}`, '← Settimana precedente'), link(`#/week/${plusDays(w.monday, 7)}`, 'Settimana seguente →')),
    !w.anyPractice && h('p', { className: 'warn' }, 'Non ci sono allenamenti: aggiungine uno.'),
    days.map((date) => [h('h2', {}, longDate(date)), w.runs.filter((r) => r.date === date).map(weekRun)]),
    h('nav', { className: 'row' }, link('#/practices', 'Allenamenti'), link('#/group', 'Gruppo')),
  ]];
}

function weekRun(r) {
  return card(
    h('div', { className: 'row spread' }, h('h3', {}, link(runHash(r), `${r.direction} · ${r.practice.place}`)), h('span', { className: 'soft' }, `${r.practice.start}–${r.practice.end}`)),
    r.open && r.without.length > 0 && h('p', { className: 'warn' }, 'Qualcuno è senza passaggio'),
    h('p', { className: 'soft' }, `Viaggi: ${r.rides.length}`),
    list(r.rides, (ride) => [
      h('p', {}, person(ride.driver), ` · Disponibilità: ${ride.available}`),
      ride.stops.map((s) => h('p', { className: 'small' }, person(s.child), s.time ? ` · ${s.time}` : '')),
    ]),
    names('Senza passaggio', r.without),
    names('Esoneri', r.waivers.map((x) => x.child)),
  );
}

const names = (label, people) => people.length > 0 && h('p', {}, h('span', { className: 'soft' }, `${label}: `), people.map((p, i) => [i ? ', ' : '', person(p)]).flat());

// ---------------------------------------------------------------- Screen:Dettaglio corsa

const runHash = (r) => `#/run/${r.practice.id}/${r.date}/${r.direction}`;

async function runScreen(practice, date, direction) {
  const { result: r } = await call(`run?${new URLSearchParams({ practice, date, direction })}`);
  const run = { practice: r.practice.id, date, direction };
  return ['Dettaglio corsa', [
    h('nav', {}, link(`#/week/${plusDays(date, -((utc(date).getUTCDay() + 6) % 7))}`, '← Settimana')),
    h('h1', {}, `${r.direction} · ${longDate(r.date)}`),
    h('p', {}, `${r.practice.place}, ${r.practice.start}–${r.practice.end}`),

    h('h2', {}, 'Viaggi'),
    r.rides.length ? r.rides.map(rideCard) : h('p', { className: 'soft' }, 'Nessuno'),
    card(h('h3', {}, 'Offri auto'), form('Offri auto', [field('Numero di posti', 'seats', { inputMode: 'numeric', size: 4 })],
      (v) => call('offer-car', { run, seats: v.seats }), { blocked: r.offer })),

    h('h2', {}, 'Figli senza passaggio'),
    r.without.length ? card(list(r.without, person)) : h('p', { className: 'soft' }, 'Nessuno'),

    h('h2', {}, 'Esoneri'),
    card(
      list(r.waivers, (w) => h('div', { className: 'row spread' }, person(w.child), button('Richiedi passaggio', w.request, () => act('request-ride', { waiver: w.id })))),
      r.waive.length > 0 && row(h('span', { className: 'soft' }, 'Rinuncia al passaggio:'), r.waive.map((c) => button(c.name, c.blocked, () => act('waive', { child: c.id, run }), { ariaLabel: `Rinuncia al passaggio: ${c.name}` }))),
    ),
  ]];
}

function rideCard(ride) {
  return card(
    h('div', { className: 'row spread' }, h('h3', {}, person(ride.driver)), h('span', { className: 'soft' }, `Numero di posti: ${ride.seats} · Disponibilità: ${ride.available}`)),
    list(ride.stops, (s) => [
      h('div', { className: 'row spread' },
        h('span', {}, person(s.child), ' · ', s.time ?? h('span', { className: 'soft' }, 'orario da fissare')),
        button('Fai scendere', s.alight, () => act('alight', { stop: s.id }), { ariaLabel: `Fai scendere ${s.child.name}` })),
      s.setTime
        ? button('Fissa orario', s.setTime, () => {}, { ariaLabel: `Fissa orario ${s.child.name}` })
        : form('Fissa orario', [field('Orario', 'time', { type: 'time', value: s.time ?? '' })], (v) => call('set-time', { stop: s.id, time: v.time })),
    ]),
    ride.board.length > 0 && row(h('span', { className: 'soft' }, 'Fai salire:'), ride.board.map((c) => button(c.name, c.blocked, () => act('board', { ride: ride.id, child: c.id }), { ariaLabel: `Fai salire ${c.name}` }))),
    ride.mine && h('p', {}, button('Ritira auto', ride.withdraw, () => act('withdraw-car', { ride: ride.id }, 'Ritirare la tua auto? I figli a bordo resteranno senza passaggio.'))),
  );
}

// ---------------------------------------------------------------- Screen:Allenamenti

const practiceFields = (p = {}) => [
  h('label', {}, 'Giorno', h('select', { name: 'day' }, [h('option', { value: '' }, '—'), ...DAYS.map((d) => h('option', { value: d, selected: d === p.day }, d))])),
  field('Luogo', 'place', { value: p.place ?? '' }),
  field('Inizio', 'start', { type: 'time', value: p.start ?? '' }),
  field('Fine', 'end', { type: 'time', value: p.end ?? '' }),
];

async function practicesScreen() {
  const { result: all } = await call('practices');
  return ['Allenamenti', [
    h('nav', {}, link('#/', '← Settimana')),
    h('h1', {}, 'Allenamenti'),
    all.map((p) => card(
      h('h3', {}, `${p.day} · ${p.place} · ${p.start}–${p.end}`),
      h('details', {}, h('summary', {}, 'Modifica allenamento'), form('Modifica allenamento', practiceFields(p), (v) => call('edit-practice', { practice: p.id, ...v }))),
      h('p', {}, button('Elimina allenamento', null, () => act('delete-practice', { practice: p.id }, "Eliminare l'allenamento? Non comparirà più nelle settimane."))),
    )),
    card(h('h3', {}, 'Aggiungi allenamento'), form('Aggiungi allenamento', practiceFields(), (v) => call('add-practice', v))),
  ]];
}

// ---------------------------------------------------------------- Screen:Gruppo

async function groupScreen() {
  const { result: families } = await call('group');
  return ['Gruppo', [
    h('nav', {}, link('#/', '← Settimana')),
    h('h1', {}, 'Gruppo'),
    families.map((f) => card(
      h('h3', {}, f.name),
      h('p', {}, h('span', { className: 'soft' }, 'Genitori: '), f.parents.map((p) => p.name).join(', ')),
      f.mine ? [h('p', { className: 'soft' }, 'Figli:'), list(f.children, (c) => h('div', { className: 'row spread' }, c.name,
        button('Togli figlio', null, () => act('remove-child', { child: c.id }, `Togliere ${c.name} dalla squadra?`), { ariaLabel: `Togli figlio ${c.name}` })))]
        : h('p', {}, h('span', { className: 'soft' }, 'Figli: '), f.children.map((c) => c.name).join(', ')),
    )),
    card(h('h3', {}, 'Aggiungi figlio'), form('Aggiungi figlio', [field('Nome', 'name')], (v) => call('add-child', v))),
    card(h('h3', {}, 'Aggiungi genitore'), form('Aggiungi genitore', [field('Nome', 'name')], (v) => call('add-parent', v), { done: (a) => showLink(a.result.name, a.key) })),
    card(h('h3', {}, 'Aggiungi famiglia'), form('Aggiungi famiglia', [field('Nome della famiglia', 'familyName'), field('Nome del genitore', 'parentName')],
      (v) => call('add-family', v), { done: (a) => showLink(a.result.parent.name, a.key) })),
  ]];
}

/** Il collegamento del nuovo Genitore (D-03): si vede una volta sola. */
function showLink(name, key) {
  const address = `${location.origin}/#k=${key}`;
  const box = h('section', { className: 'card link-card', tabIndex: -1 },
    h('h3', {}, `Collegamento personale di ${name}`),
    h('p', { className: 'small' }, 'Mandalo solo a questa persona: serve per entrare e non si vedrà più.'),
    h('p', { className: 'link' }, address),
    button('Copia', null, async () => {
      try { await navigator.clipboard.writeText(address); toast('Copiato.'); } catch { toast('Copia non riuscita: seleziona il testo.'); }
    }));
  screen.querySelector('h1').after(box);
  box.focus();
}

// ---------------------------------------------------------------- navigazione

let current = location.hash;
let turn = 0;
let entered = false;

async function render() {
  const mine = ++turn;
  const [, name, ...args] = current.replace(/^#/, '').split('/').map(decodeURIComponent);
  let title, content;
  try {
    if (name === 'run') [title, content] = await runScreen(...args);
    else if (name === 'practices') [title, content] = await practicesScreen();
    else if (name === 'group') [title, content] = await groupScreen();
    else [title, content] = await weekScreen(name === 'week' ? args[0] : undefined);
  } catch (e) {
    if (!(e instanceof Refused)) throw e;
    title = 'Passaggi';
    content = [h('h1', {}, 'Passaggi'), h('p', {}, e.message), current.length > 2 && h('nav', {}, link('#/', '← Settimana'))];
  }
  if (mine !== turn) return;
  document.title = title === 'Passaggi' ? title : `${title} · Passaggi`;
  screen.replaceChildren(...content.flat(Infinity).filter(Boolean));
}

async function enter() {
  const key = /^#k=([0-9a-f]+)$/.exec(location.hash)?.[1];
  if (!key) return false;
  history.replaceState(null, '', '#/');
  current = '#/';
  try { await call('enter', { key }); } catch (e) { toast(e.message); }
  return true;
}

window.addEventListener('hashchange', async () => {
  if (await enter()) return render();
  const next = location.hash;
  if (next === current) return;
  if (!(await mayLeave())) return history.replaceState(null, '', current || '#/');
  current = next;
  scrollTo(0, 0);
  await render();
});
document.addEventListener('visibilitychange', () => {
  // Tornando sulla pagina si rilegge, senza toccare ciò che si sta scrivendo né un collegamento appena mostrato.
  if (entered && !document.hidden && !dirty() && !screen.querySelector('.link-card, details[open]')) render();
});

await enter();
entered = true;
await render();
