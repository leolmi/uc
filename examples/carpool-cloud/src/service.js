// Le richieste: riconosce chi esegue (D-03), chiama il dominio, risponde in JSON. Lo stesso codice
// gira nel Durable Object e in locale.
import * as domain from './domain.js';
import { SCHEMA } from './schema.js';

const COOKIE = 'passaggi';
const YEAR = 60 * 60 * 24 * 365;

const hex = (bytes) => [...new Uint8Array(bytes)].map((b) => b.toString(16).padStart(2, '0')).join('');
const hash = async (secret) => hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(secret)));
const newSecret = () => hex(crypto.getRandomValues(new Uint8Array(20)));

const json = (status, body, headers = {}) => new Response(JSON.stringify(body), {
  status, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff', ...headers },
});

function cookie(request) {
  const m = new RegExp(`(?:^|;\\s*)${COOKIE}=([0-9a-f]+)`).exec(request.headers.get('Cookie') ?? '');
  return m?.[1];
}

/** @param db adattatore SQLite; @param installKey segreto di chi installa; @param clock istante corrente in ms */
export function createService({ db, installKey, clock = Date.now }) {
  for (const statement of SCHEMA) db.all(statement);
  const context = (extra) => ({ db, now: clock(), ...extra });

  async function route(request) {
    const url = new URL(request.url);
    const path = url.pathname.replace(/^\/api\//, '');
    const q = url.searchParams;

    if (request.method === 'POST') {
      // Solo dalla pagina stessa: un altro sito non può far eseguire azioni a chi è collegato.
      const origin = request.headers.get('Origin');
      if (origin && origin !== url.origin) return json(403, {});
      if (!(request.headers.get('Content-Type') ?? '').startsWith('application/json')) return json(415, {});
      const raw = await request.text();
      if (raw.length > 10_000) return json(413, {});
      let body;
      try { body = JSON.parse(raw || '{}'); } catch { return json(400, {}); }

      if (path === 'enter') {
        const secret = typeof body?.key === 'string' ? body.key : '';
        const me = domain.parentByLink(context(), await hash(secret));
        if (!me) return json(401, {});
        const secure = url.protocol === 'https:' ? '; Secure' : '';
        return json(200, { result: { name: me.name, family: me.family } },
          { 'Set-Cookie': `${COOKIE}=${secret}; Path=/api; Max-Age=${YEAR}; HttpOnly; SameSite=Strict${secure}` });
      }

      const secret = newSecret();
      const linkHash = await hash(secret);
      if (path === 'install/first-family' || path === 'install/new-link') {
        const given = (request.headers.get('Authorization') ?? '').replace(/^Bearer /, '');
        if (!installKey || (await hash(given)) !== (await hash(installKey))) return json(401, {});
        const run = path === 'install/new-link' ? domain.renewLink : domain.installFirstFamily;
        return json(200, { result: run(context({ linkHash }), body), key: secret });
      }

      const me = await performer(request);
      if (!me) return json(401, {});
      if (!Object.hasOwn(domain.ACTIONS, path)) return json(404, {});
      const result = domain.perform(context({ linkHash }), me, path, body);
      // Il collegamento del nuovo Genitore si dà una volta sola, a chi l'ha aggiunto.
      return json(200, path === 'add-family' || path === 'add-parent' ? { result, key: secret } : { result });
    }

    if (request.method !== 'GET') return json(405, {});
    const me = await performer(request);
    if (!me) return json(401, {});
    const ctx = context();
    switch (path) {
      case 'me': return json(200, { result: { name: me.name, family: me.family } });
      case 'week': return json(200, { result: domain.week(ctx, me, q.get('monday') ?? undefined) });
      case 'run': return json(200, { result: domain.runDetail(ctx, me, { practice: Number(q.get('practice')), date: q.get('date'), direction: q.get('direction') }) });
      case 'practices': return json(200, { result: domain.practices(ctx) });
      case 'group': return json(200, { result: domain.group(ctx, me) });
      default: return json(404, {});
    }
  }

  async function performer(request) {
    const secret = cookie(request);
    return secret && domain.parentByLink(context(), await hash(secret));
  }

  return async function handle(request) {
    try {
      return await route(request);
    } catch (e) {
      if (e instanceof domain.Refused) return json(409, { refused: e.message });
      console.error(e);
      return json(500, {});
    }
  };
}
