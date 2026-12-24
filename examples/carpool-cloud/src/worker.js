// Cloudflare: le pagine sono file statici; `/api/` va all'unico oggetto che conserva il gruppo (D-01).
import { createService } from './service.js';

export default {
  fetch(request, env) {
    if (!new URL(request.url).pathname.startsWith('/api/')) return new Response(null, { status: 404 });
    return env.GROUP.get(env.GROUP.idFromName('group')).fetch(request);
  },
};

export class Group {
  constructor(ctx, env) {
    const db = {
      all: (sql, ...values) => ctx.storage.sql.exec(sql, ...values).toArray(),
      transaction: (fn) => ctx.storage.transactionSync(fn),
    };
    this.handle = createService({ db, installKey: env.INSTALL_KEY });
  }

  fetch(request) {
    return this.handle(request);
  }
}
