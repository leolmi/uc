# Passaggi — release `carpool-cloud`

Realizzazione del programma UC [Passaggi](../carpool/uc.md) 0.1 per il profilo
[Piccolo gruppo, in rete](../carpool/profiles/small-team.profile.uc.md).

Un servizio Cloudflare Workers con i dati in un solo Durable Object (SQLite). Nessuna libreria.
**Da completare**: mai pubblicato, provato solo sul proprio computer (vedi `.uc/release.md`).

## Prova sul proprio computer

Serve Node.js 24, senza pacchetti da installare. In PowerShell:

```powershell
$env:INSTALL_KEY = "una-chiave-di-prova"
npm start
```

In un altro terminale, con la stessa `INSTALL_KEY`, si crea la prima famiglia:

```powershell
node tools/admin.js http://127.0.0.1:8787 first-family "Rossi" "Carla"
```

Lo strumento scrive il collegamento personale di Carla: aprirlo per entrare. Le altre famiglie
si aggiungono dalla schermata Gruppo. Se la porta è occupata: `node src/local.js 8900`.
I dati stanno in `data/` (o nel file indicato da `PASSAGGI_DB`).

## Test

```
node --test
```

`tests/examples.test.js` contiene gli esempi del programma, `tests/properties.test.js` le
proprietà, `tests/other.test.js` le altre prove.

## Pubblicazione

Servono un account Cloudflare e lo strumento `wrangler`.

1. `wrangler deploy`
2. `wrangler secret put INSTALL_KEY`, con un valore lungo e casuale
3. `node tools/admin.js https://<indirizzo> first-family "<Famiglia>" "<Genitore>"`

Il servizio conserva nomi di minori: decidere prima chi ne risponde e informare le famiglie.

## Collegamenti personali

Chi ha il collegamento agisce come quel Genitore. Se si perde, o finisce in mani sbagliate, se
ne fa uno nuovo e il vecchio smette di valere:

```
node tools/admin.js <indirizzo> new-link "<Famiglia>" "<Genitore>"
```

La cartella `.uc/` registra da che cosa è nata la release (vedi `.uc/release.md`).
