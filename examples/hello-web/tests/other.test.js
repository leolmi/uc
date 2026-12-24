// Prove non derivate da esempi (contate a parte): regole che nessun esempio copre, e la pagina.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { greet } = require('../site/greetings.js');

const REFUSAL = 'Scrivi il tuo nome, al più 50 caratteri.';
const read = (file) => fs.readFileSync(path.join(__dirname, '..', 'site', file), 'utf8');

test('Nome di 50 caratteri', () => {
  assert.deepEqual(greet('a'.repeat(50)), { result: `Ciao, ${'a'.repeat(50)}!` });
});
test('Nome di 51 caratteri', () => {
  assert.deepEqual(greet('a'.repeat(51)), { refused: REFUSAL });
});
test('50 caratteri fuori dal piano base valgono 50', () => {
  assert.deepEqual(greet('😀'.repeat(50)), { result: `Ciao, ${'😀'.repeat(50)}!` });
});
test('Nome mancante', () => {
  assert.deepEqual(greet(undefined), { refused: REFUSAL });
});
test('Benvenuto: titolo, ingresso e azione', () => {
  const page = read('index.html');
  assert.match(page, /<h1>Benvenuto<\/h1>/);
  assert.match(page, /<label for="name">Nome<\/label>/);
  assert.match(page, /<button type="submit">Saluta<\/button>/);
});
test('Nessuna risorsa esterna e nessun invio in rete', () => {
  for (const file of ['index.html', 'page.js', 'greetings.js']) {
    assert.doesNotMatch(read(file), /https?:\/\/|fetch\(|XMLHttpRequest|sendBeacon|localStorage|cookie/);
  }
});
