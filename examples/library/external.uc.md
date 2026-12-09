# Modulo: Sistemi esterni

I sistemi con cui la biblioteca collabora, descritti per ciò che sanno fare.
Quale sistema concreto li realizzi lo dice ogni profilo (`Collegamenti:`).

# Sistema esterno: Posta

Sa fare:
- Invia messaggio a un indirizzo email, con un oggetto e un testo.
  Esiti: inviato, non recapitabile.

Se non risponde: si riprova; il messaggio non va perso.
Se non recapitabile: si registra l'esito; non si riprova.
