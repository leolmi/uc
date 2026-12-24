// Per chi installa (D-03, D-04). Il segreto sta nella variabile INSTALL_KEY.
//   node tools/admin.js <indirizzo> first-family "<Famiglia>" "<Genitore>"
//   node tools/admin.js <indirizzo> new-link     "<Famiglia>" "<Genitore>"
const [address, command, familyName, parentName] = process.argv.slice(2);
if (!['first-family', 'new-link'].includes(command) || !familyName || !parentName || !process.env.INSTALL_KEY) {
  console.error('uso: INSTALL_KEY=… node tools/admin.js <indirizzo> first-family|new-link "<Famiglia>" "<Genitore>"');
  process.exit(2);
}
const base = new URL(address).origin;
const res = await fetch(`${base}/api/install/${command}`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${process.env.INSTALL_KEY}` },
  body: JSON.stringify({ familyName, parentName }),
});
const body = await res.json();
if (!res.ok) {
  console.error(body.refused ?? `Non riuscito (${res.status}).`);
  process.exit(1);
}
console.log(`Collegamento personale di ${parentName} (${familyName}):\n${base}/#k=${body.key}`);
