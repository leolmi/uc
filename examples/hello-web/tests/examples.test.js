// Un test per ogni esempio del programma e per ogni riga delle tabelle di casi (Action:Saluta).
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const { greet } = require('../site/greetings.js');

const REFUSAL = 'Scrivi il tuo nome, al più 50 caratteri.';

test('Saluto', () => {
  assert.deepEqual(greet('Anna'), { result: 'Ciao, Anna!' });
});
test('Nome vuoto o di soli spazi: ""', () => {
  assert.deepEqual(greet(''), { refused: REFUSAL });
});
test('Nome vuoto o di soli spazi: "   "', () => {
  assert.deepEqual(greet('   '), { refused: REFUSAL });
});
test('Spazi intorno al nome', () => {
  assert.deepEqual(greet('  Anna '), { result: 'Ciao, Anna!' });
});
