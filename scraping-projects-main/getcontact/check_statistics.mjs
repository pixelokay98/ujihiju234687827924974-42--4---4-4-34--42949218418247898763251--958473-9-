// Cek mentah /v2.8/statistics: status + content-type + potongan body,
// memakai header bertanda tangan yang sama seperti gtcCall (tanpa dekripsi).
import { createHmac, createCipheriv } from 'node:crypto';
import { loadSession } from './getcontact.mjs';

const creds = loadSession();
const payload = { token: creds.token, phoneNumber: creds.phoneNumber, countryCode: 'id' };
const raw = JSON.stringify(payload);
const ts = String(Date.now());
const HMAC_KEY = '31426764382a642f3a6665497235466f3d236d5d785b722b4c657457442a495b494524324866782a2364292478587a78662d7a7b7578593f71703e2b7e365762';
const signature = createHmac('sha256', Buffer.from(HMAC_KEY, 'hex')).update(`${ts}-${raw}`).digest('base64');
const cipher = createCipheriv('aes-256-ecb', Buffer.from(creds.finalKey, 'hex'), null);
const enc = Buffer.concat([cipher.update(raw, 'utf8'), cipher.final()]).toString('base64');

const res = await fetch('https://pbssrv-centralevents.com/v2.8/statistics', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'x-os': 'android 9',
    'x-app-version': '8.4.0',
    'x-client-device-id': creds.clientDeviceId,
    'x-lang': 'en_US',
    'x-req-timestamp': ts,
    'x-country-code': 'id',
    'x-encrypted': '1',
    'x-req-signature': signature,
    'x-token': creds.token,
    'User-Agent': 'okhttp/4.12.0'
  },
  body: JSON.stringify({ data: enc })
});
const text = await res.text();
console.log('HTTP', res.status, '| content-type:', res.headers.get('content-type'));
console.log('body[0:300]:', text.slice(0, 300).replace(/\n/g, ' '));
