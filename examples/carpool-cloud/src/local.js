// Prova sul proprio computer: `node src/local.js [porta]`. Dati in `data/passaggi.db`.
import { createServer } from 'node:http';
import { mkdirSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createService } from './service.js';
import { openDatabase } from './sqlite.js';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const FILES = { '/': ['index.html', 'text/html'], '/app.js': ['app.js', 'text/javascript'], '/style.css': ['style.css', 'text/css'] };
const port = Number(process.argv[2] ?? 8787);
const file = process.env.PASSAGGI_DB ?? join(ROOT, 'data', 'passaggi.db');
mkdirSync(dirname(file), { recursive: true });
const handle = createService({ db: openDatabase(file), installKey: process.env.INSTALL_KEY });

createServer(async (req, res) => {
  const path = req.url.split('?')[0];
  if (path.startsWith('/api/')) {
    const chunks = [];
    for await (const c of req) chunks.push(c);
    const body = ['GET', 'HEAD'].includes(req.method) ? undefined : Buffer.concat(chunks);
    const out = await handle(new Request(`http://${req.headers.host}${req.url}`, { method: req.method, headers: req.headers, body }));
    res.writeHead(out.status, Object.fromEntries(out.headers));
    res.end(await out.text());
  } else if (FILES[path]) {
    res.writeHead(200, { 'Content-Type': `${FILES[path][1]}; charset=utf-8` });
    res.end(readFileSync(join(ROOT, 'public', FILES[path][0])));
  } else {
    res.writeHead(404);
    res.end();
  }
}).listen(port, '127.0.0.1', () => console.log(`Passaggi 0.1: http://127.0.0.1:${port}/  (Ctrl+C per chiudere)`));
