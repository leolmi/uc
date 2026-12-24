// Modulo Saluti: l'azione Saluta (Action:Saluta). Script semplice, usabile dalla pagina e dai test.
'use strict';

const NAME_MAX_LENGTH = 50;
// Il messaggio dell'ingresso vale quando manca o non è valido (linguaggio §6.1).
const MSG_NAME = 'Scrivi il tuo nome, al più 50 caratteri.';

// Action:Saluta. Chi: un Visitatore (Actor:Visitatore), cioè chiunque: nessun controllo di permesso.
// Restituisce { result } oppure, se rifiutata, { refused } con il messaggio da mostrare.
function greet(name) {
  if (typeof name !== 'string') return { refused: MSG_NAME };
  // Un testo inserito vale senza spazi iniziali e finali; vuoto = ingresso mancante (linguaggio §6.1).
  const value = name.trim();
  // Si contano i caratteri, non le unità UTF-16: un'emoji semplice vale uno.
  if (value === '' || Array.from(value).length > NAME_MAX_LENGTH) return { refused: MSG_NAME };
  return { result: `Ciao, ${value}!` };
}

if (typeof module !== 'undefined') module.exports = { greet };
