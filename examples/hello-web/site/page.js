// Screen:Benvenuto: collega il modulo all'azione Saluta. Tutto avviene nel browser.
'use strict';

document.getElementById('greet-form').addEventListener('submit', (event) => {
  event.preventDefault();
  const outcome = greet(document.getElementById('name').value);
  // textContent: il nome è sempre testo, mai HTML.
  document.getElementById('refusal').textContent = outcome.refused ?? '';
  document.getElementById('result').textContent = outcome.result ?? '';
});
