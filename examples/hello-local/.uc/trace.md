# Tracciabilità

Una riga per ogni elemento di `uc.py index <progetto> --md`, nel suo ordine (programma e
moduli compresi, layout e profili no).
I percorsi sono relativi alla radice della release.

| Elemento | Realizzato in | Provato da |
|---|---|---|
| Program:Saluti | app.py (versione, avvio), README.md | — |
| Module:Saluti | greetings.py | tests/test_examples.py |
| Actor:Visitatore | — (chiunque: nessun accesso, D-03) | — |
| Action:Saluta | greetings.py, app.py | tests/test_examples.py: Saluto, Nome vuoto o di soli spazi, Spazi intorno al nome; tests/test_other.py |
| Module:Interazione | app.py, static/index.html | tests/test_other.py |
| Screen:Benvenuto | static/index.html, app.py | tests/test_other.py |
