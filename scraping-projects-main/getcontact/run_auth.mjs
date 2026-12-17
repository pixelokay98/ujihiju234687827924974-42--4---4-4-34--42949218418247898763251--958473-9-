import { initAuth, checkAuth, search, getTags, getQuota } from './getcontact.mjs';

const [cmd, arg] = process.argv.slice(2);

if (cmd === 'init') {
  const s = await initAuth(arg);
  console.log(JSON.stringify({ ok: true, deeplink: s.deeplink, reference: s.reference }, null, 2));
} else if (cmd === 'check') {
  const r = await checkAuth();
  console.log(JSON.stringify({ ok: true, verified: r.verified, message: r.message }, null, 2));
} else if (cmd === 'lookup') {
  const info = await search(arg);
  const tags = await getTags(arg).catch((e) => ({ error: e.message }));
  const quota = await getQuota().catch((e) => ({ error: e.message }));
  console.log(JSON.stringify({ ok: true, info, tags, quota }, null, 2));
} else {
  console.error('usage: node run_auth.mjs init|check|lookup [phone]');
  process.exit(1);
}
