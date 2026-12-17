// Ambil payload flight RSC penuh untuk halaman hasil lookup nomor user sendiri,
// meniru request navigasi client Next.js (RSC: 1 + Next-Router-State-Tree).
import { writeFileSync } from 'node:fs';

const tree = ['', { children: [['locale', 'id', 'd', null], { children: ['p', { children: [['phoneNumber', '6289670900624', 'd', null], { children: ['__PAGE__', {}] }] }] }] }, null, null, true];
const url = 'https://getcontact.com/number-lookup/id/p/6289670900624';
const res = await fetch(url, {
  headers: {
    'User-Agent': 'Mozilla/5.0 (Linux; Android 13; SM-G977N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36',
    'RSC': '1',
    'Next-Router-State-Tree': encodeURIComponent(JSON.stringify(tree)),
    'Next-Url': '/id/p/6289670900624'
  }
});
const text = await res.text();
console.log('HTTP', res.status, '| size', text.length, '| content-type:', res.headers.get('content-type'));
writeFileSync(new URL('./data/raw/lookup_rsc_full.txt', import.meta.url).pathname, text, 'utf-8');
console.log('contains Fairul:', text.includes('Fairul'));
console.log('contains lookupapi:', text.includes('lookupapi'));
console.log('head:', text.slice(0, 300).replace(/\n/g, ' '));
