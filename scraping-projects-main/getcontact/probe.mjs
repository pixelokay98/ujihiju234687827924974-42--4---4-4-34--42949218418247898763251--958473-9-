// probe.mjs — probe read-only endpoint kandidat /v2.8 memakai sesi user sendiri.
// Hanya nomor user sendiri (dari file sesi) yang dipakai sebagai target.
// Semua respons disimpan ter-redaksi (token/finalKey tidak pernah ditulis).
import { gtcCall, loadSession } from './getcontact.mjs';
import { writeFileSync, mkdirSync } from 'node:fs';

const creds = loadSession();
if (!creds) {
  console.error('Sesi tidak ditemukan di .session/');
  process.exit(1);
}
const OWN = creds.phoneNumber; // nomor user sendiri, satu-satunya target yang diizinkan
const OUT = new URL('./data/raw/', import.meta.url).pathname;
mkdirSync(OUT, { recursive: true });

const SECRET_KEYS = /token|finalkey|final_key|secret|hmac|password/i;
function redact(v) {
  if (Array.isArray(v)) return v.map(redact);
  if (v && typeof v === 'object') {
    const o = {};
    for (const [k, val] of Object.entries(v)) {
      o[k] = SECRET_KEYS.test(k) ? '[REDACTED]' : redact(val);
    }
    return o;
  }
  if (typeof v === 'string' && (v === creds.token || v === creds.finalKey)) return '[REDACTED]';
  return v;
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function probe(name, endpoint, payload) {
  let rec;
  try {
    const res = await gtcCall(endpoint, payload, creds);
    const d = res.data || {};
    rec = {
      endpoint,
      httpStatus: res.status,
      meta: d.meta
        ? {
            httpStatusCode: d.meta.httpStatusCode ?? null,
            errorCode: d.meta.errorCode ?? null,
            errorMessage: d.meta.errorMessage ?? null
          }
        : null,
      resultKeys: d.result && typeof d.result === 'object' ? Object.keys(d.result) : [],
      response: redact(d)
    };
  } catch (e) {
    rec = { endpoint, httpStatus: null, meta: null, resultKeys: [], error: String(e.message || e) };
  }
  writeFileSync(`${OUT}probe_${name}.json`, JSON.stringify(rec, null, 2), 'utf-8');
  const tag = rec.meta?.errorCode ? `err ${rec.meta.errorCode}: ${rec.meta.errorMessage || ''}` : 'OK?';
  console.log(`${endpoint.padEnd(34)} HTTP ${rec.httpStatus}  ${tag}  keys=[${rec.resultKeys.join(', ')}]`);
  await sleep(700);
  return { name, ...rec, response: undefined };
}

const T = { token: creds.token };
const P = { token: creds.token, phoneNumber: OWN, countryCode: 'id' };

const candidates = [
  // Profil / akun
  ['profile', '/v2.8/profile', T],
  ['my-profile', '/v2.8/my-profile', T],
  ['account', '/v2.8/account', T],
  ['user', '/v2.8/user', T],
  ['user-info', '/v2.8/user-info', T],
  ['get-profile', '/v2.8/get-profile', T],
  ['profile-info', '/v2.8/profile-info', T],
  // Tag milik sendiri
  ['my-tags', '/v2.8/my-tags', T],
  ['tags', '/v2.8/tags', T],
  ['tag-list', '/v2.8/tag-list', T],
  ['my-tag-list', '/v2.8/my-tag-list', T],
  // Spam / statistik nomor sendiri
  ['spam-info', '/v2.8/spam-info', P],
  ['number-info', '/v2.8/number-info', P],
  ['statistics', '/v2.8/statistics', P],
  ['number-statistics', '/v2.8/number-statistics', P],
  ['report-count', '/v2.8/report-count', P],
  ['search-count', '/v2.8/search-count', P],
  ['spam-score', '/v2.8/spam-score', P],
  // Pengaturan / perangkat
  ['settings', '/v2.8/settings', T],
  ['devices', '/v2.8/devices', T],
  ['sessions', '/v2.8/sessions', T],
  ['device-list', '/v2.8/device-list', T],
  // Premium / langganan
  ['premium', '/v2.8/premium', T],
  ['subscription-detail', '/v2.8/subscription-detail', T],
  ['products', '/v2.8/products', T],
  // Siapa melihat / mencari saya (fitur Premium yang diiklankan)
  ['tag-views', '/v2.8/tag-views', T],
  ['profile-views', '/v2.8/profile-views', T],
  ['who-searched', '/v2.8/who-searched', T],
  ['search-history', '/v2.8/search-history', T],
  // Pairing web
  ['getcontact-web', '/v2.8/getcontact-web', T]
];

// Ulangi endpoint yang sudah dikenal dalam bentuk RAW (wrapper lama memangkas field)
const rawCalls = [
  ['raw_search_source_search', '/v2.8/search', { countryCode: 'id', phoneNumber: OWN, source: 'search', token: creds.token }],
  ['raw_search_source_profile', '/v2.8/search', { countryCode: 'id', phoneNumber: OWN, source: 'profile', token: creds.token }],
  ['raw_number-detail_source_profile', '/v2.8/number-detail', { countryCode: 'id', phoneNumber: OWN, source: 'profile', token: creds.token }],
  ['raw_number-detail_source_search', '/v2.8/number-detail', { countryCode: 'id', phoneNumber: OWN, source: 'search', token: creds.token }],
  ['raw_subscription_full', '/v2.8/subscription', { token: creds.token }]
];

const summary = [];
console.log('=== Probe endpoint kandidat ===');
for (const [name, ep, payload] of candidates) summary.push(await probe(name, ep, payload));
console.log('=== Panggilan RAW endpoint dikenal (variasi source) ===');
for (const [name, ep, payload] of rawCalls) summary.push(await probe(name, ep, payload));

writeFileSync(`${OUT}probe_summary.json`, JSON.stringify(summary, null, 2), 'utf-8');
console.log(`\nSelesai: ${summary.length} panggilan. Ringkasan -> data/raw/probe_summary.json`);
