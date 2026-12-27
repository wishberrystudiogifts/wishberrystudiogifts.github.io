// Prepares a new listing for the service (service/listing-drafts.json).
//   node service/tools/prepare-draft.mjs <id> <spec.json> <commit>
// spec.json: { name, like, price, title, tags: [13], description | descriptionFile, images: [{ path, alt }], video: path,
//              files: [{ path, name }], attributes?, taxonomy_id? }. taxonomy_id = the Etsy category (2818 = Website Templates, for wedding
//              websites); without it the category of "like" is used. Paths are inside the repository; the files must be in <commit> and that commit on GitHub.
import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { draftMistakes } from '../src/listing-rules.js';

const REPO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const [id, specFile, ref] = process.argv.slice(2);
if (!ref) { console.error('usage: node service/tools/prepare-draft.mjs <id> <spec.json> <commit>'); process.exit(2); }
const git = (...a) => execFileSync('git', ['-C', REPO, ...a], { maxBuffer: 64 * 1024 * 1024 });
const commit = git('rev-parse', ref + '^{commit}').toString().trim();
const spec = JSON.parse(fs.readFileSync(specFile, 'utf8'));
const seal = (f) => { const b = git('show', commit + ':' + f.path); return { ...f, bytes: b.length, sha256: createHash('sha256').update(b).digest('hex') }; };
const description = (spec.description || git('show', commit + ':' + spec.descriptionFile).toString()).trim();
const d = { name: spec.name, like: spec.like, ...(spec.taxonomy_id !== undefined ? { taxonomy_id: spec.taxonomy_id } : {}), price: spec.price, title: spec.title, tags: spec.tags, description, commit,
  images: spec.images.map(seal), ...(spec.video ? { video: seal({ path: spec.video }) } : {}), files: spec.files.map(seal), ...(spec.attributes ? { attributes: spec.attributes } : {}) };
const bad = draftMistakes(d);
if (bad.length) { console.error('NOT saved:\n- ' + bad.join('\n- ')); process.exit(1); }
const out = path.join(REPO, 'service', 'listing-drafts.json');
const all = JSON.parse(fs.readFileSync(out, 'utf8'));
all.drafts[id] = d;
fs.writeFileSync(out, JSON.stringify(all, null, 2) + '\n');
console.log(`"${id}" is prepared: ${d.images.length} images, ${d.video ? 'video, ' : ''}${d.files.length} buyer files, from commit ${commit.slice(0, 7)}${d.taxonomy_id ? ', category ' + d.taxonomy_id : ''}.`);
