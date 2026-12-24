# Tracciabilità

Una riga per ogni elemento di `uc.py index <progetto> --md`, nel suo ordine (programma e
moduli compresi, layout e profili no).
I percorsi sono relativi alla radice della release.

| Elemento | Realizzato in | Provato da |
|---|---|---|
| Program:Saluti | site/index.html (versione), README.md | — |
| Module:Saluti | site/greetings.js | tests/examples.test.js |
| Actor:Visitatore | — (chiunque: nessun accesso, D-03) | — |
| Action:Saluta | site/greetings.js, site/page.js | tests/examples.test.js: Saluto, Nome vuoto o di soli spazi, Spazi intorno al nome; tests/other.test.js |
| Module:Interazione | site/index.html, site/page.js | tests/other.test.js |
| Screen:Benvenuto | site/index.html, site/page.js | tests/other.test.js |
