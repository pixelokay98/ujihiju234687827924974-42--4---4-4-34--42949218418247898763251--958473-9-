// Hitung subdomain gambar hitomi memakai gg.js asli (dievaluasi apa adanya).
const fs = require('fs');
let src = fs.readFileSync(process.argv[2], 'utf8');
src = src.replace(/'use strict';/, '').replace('gg = {', 'globalThis.ggobj = {');
eval(src);
const gg = globalThis.ggobj;

const hash = process.argv[3];
// subdomain_from_url(): regex pada URL menelan 61 hex, tangkap 2 + 1 hex terakhir hash
const g = parseInt(hash.slice(63) + hash.slice(61, 63), 16);
const m = gg.m(g);
console.log('g =', g, '| gg.m(g) =', m, '| gg.s(hash) =', gg.s(hash), '| gg.b =', gg.b);
console.log('thumb host (base tn):', String.fromCharCode(97 + m) + 'tn.gold-usergeneratedcontent.net');
console.log('thumb path (real_full_path_from_hash):', 'tn/' + hash.slice(63) + '/' + hash.slice(61, 63) + '/' + hash + '.webp');
console.log('full host (webp):', 'w' + (1 + m) + '.gold-usergeneratedcontent.net');
console.log('full path (full_path_from_hash):', gg.b + gg.s(hash) + '/' + hash + '.webp');
