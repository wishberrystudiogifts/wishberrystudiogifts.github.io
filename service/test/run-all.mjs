// Runs everything that must pass before a push:  node service/test/run-all.mjs   (or: npm test, from service/)
import { spawnSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const steps = [
  ['settings are consistent', ['node', path.join(here, '..', 'tools', 'check-consistency.mjs')]],
  ['the Worker builds (dry run, nothing is deployed)', ['npx', 'wrangler', 'deploy', '--dry-run', '--outdir', '.wrangler/dry-run']],
  ['API tests', ['node', path.join(here, 'api.test.mjs')]],
  ['changes of our Etsy listings', ['node', path.join(here, 'listings.test.mjs')]],
  ['new listings as drafts', ['node', path.join(here, 'drafts.test.mjs')]],
  ['browser tests', ['node', path.join(here, 'site.test.mjs')]],
  ['guest list (RSVP) API tests', ['node', path.join(here, 'rsvp.test.mjs')]],
  ['wedding website API tests', ['node', path.join(here, 'wedding-site.test.mjs')]],
  ['guest list (RSVP) browser test on the LAB product', ['node', path.join(here, 'rsvp-site.test.mjs')]],
  ['guest list words "memory" (70th) in the browser', ['node', path.join(here, 'rsvp-memory.test.mjs')]],
  ['guest list words "song" (40th) in the browser', ['node', path.join(here, 'rsvp-song.test.mjs')]],
  ['guest list words "decade" (80th) in the browser', ['node', path.join(here, 'rsvp-decade.test.mjs')]],
  ['guest list words "secret" (surprise 40th) in the browser', ['node', path.join(here, 'rsvp-secret.test.mjs')]],
  ['guest list words "bring" / "drink" (Galentine\'s) in the browser', ['node', path.join(here, 'rsvp-bring.test.mjs')]],
  ['the public demo (Galentine\'s bare address; the reply form sends nothing)', ['node', path.join(here, 'rsvp-demo.test.mjs')]],
  ['wedding website: the couple\'s pages, the guests\' page, the demo', ['node', path.join(here, 'wedding-pages.test.mjs')]],
  ['second Galentine\'s: the form, the photo strip, a link for each guest, the sample', ['node', path.join(here, 'galentines2-pages.test.mjs')]],
  ['New Year card: the buyer\'s page and the card', ['node', path.join(here, 'new-year-card.test.mjs')]],
  ['worked example: a card turned into a new-standard product', ['node', path.join(here, 'card-recipe.test.mjs')]],
];
let failed = 0;
for (const [name, cmd] of steps) {
  console.log('\n######## ' + name);
  const r = spawnSync(cmd[0], cmd.slice(1), { cwd: path.join(here, '..'), stdio: 'inherit', env: { ...process.env, WRANGLER_SEND_METRICS: 'false', CI: '1' } });
  if (r.status !== 0) { failed++; console.log('######## FAILED: ' + name); }
}
console.log(failed ? '\n' + failed + ' step(s) failed.' : '\nAll steps passed.');
process.exit(failed ? 1 : 0);
