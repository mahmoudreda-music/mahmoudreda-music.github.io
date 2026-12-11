// Encrypt the archive payloads with AES-256-GCM. Key = PBKDF2-SHA256(password, salt, 200000).
// Output file layout: salt(16) | iv(12) | tag(16) | ciphertext
import fs from 'fs';
import crypto from 'crypto';

const password = process.env.ARCHIVE_PASSWORD || 'kahraba2026';
const jobs = [
  ['/downloads/clips-file/src/clips.json', '/downloads/archive-static/a/k7m2x9q4t6v8b3n1/data/used.bin', 'used'],
  ['/downloads/clips-file/src/clips.json', '/downloads/archive-static/a/k7m2x9q4t6v8b3n1/data/unused.bin', 'unused'],
];

fs.mkdirSync('/downloads/archive-static/a/k7m2x9q4t6v8b3n1/data', { recursive: true });

for (const [src, out, kind] of jobs) {
  const raw = JSON.parse(fs.readFileSync(src, 'utf8'));
  const songs = raw.songs
    .map((s) => ({ slug: s.slug, title: s.title, items: s[kind] }))
    .filter((s) => s.items.length);
  const payload = JSON.stringify({ kind, songs });
  const salt = Buffer.from('6b6168726162612d617263686976652d73616c742121', 'hex'); // fixed so a rebuild keeps existing unlocks working
  const iv = crypto.randomBytes(12);
  const key = crypto.pbkdf2Sync(password, salt, 200000, 32, 'sha256');
  const cipher = crypto.createCipheriv('aes-256-gcm', key, iv);
  const ct = Buffer.concat([cipher.update(payload, 'utf8'), cipher.final()]);
  const tag = cipher.getAuthTag();
  fs.writeFileSync(out, Buffer.concat([salt, iv, tag, ct]));
  console.log(out, 'songs', songs.length, 'bytes', 16 + 12 + 16 + ct.length);
}
