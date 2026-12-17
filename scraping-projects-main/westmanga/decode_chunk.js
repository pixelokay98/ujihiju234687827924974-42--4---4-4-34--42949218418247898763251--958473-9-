// Decode an obfuscated ESM chunk: stub its imports, eval the whole chunk
// (runs the string-array rotation), then replay every literal decoder call
// site in the same scope and print readable strings.
const fs = require('fs');
const file = process.argv[2];
let src = fs.readFileSync(file, 'utf8');

// collect call sites BEFORE stripping
const callRe = /([A-Za-z_$][\w$]*)\(\s*"([^"]{2,8})"\s*,\s*(-?\d+)\s*\)|([A-Za-z_$][\w$]*)\(\s*(-?\d+)\s*,\s*"([^"]{2,8})"\s*\)/g;
const calls = [];
let m;
while ((m = callRe.exec(src))) {
  if (m[1]) calls.push([m[1], m[2], parseInt(m[3])]);
  else calls.push([m[4], parseInt(m[5]), m[6]]);
}

// stub imports: import{a as b, c}from"..." -> const b=__stub, c=__stub;
src = src.replace(/import\s*\{([^}]*)\}\s*from\s*"[^"]*";?/g, (all, names) => {
  const decls = names.split(',').map(s => s.trim()).filter(Boolean).map(s => {
    const parts = s.split(/\s+as\s+/);
    return `const ${parts[parts.length - 1].trim()} = __stub;`;
  });
  return decls.join('\n');
});
src = src.replace(/^import[^;]+;/gm, '');
src = src.replace(/export\s*\{[^}]*\};?/g, '');

const stub = `const __stub = new Proxy(function(){}, { get: (t,k)=> (k===Symbol.toPrimitive? ()=>0 : __stub), apply: ()=> __stub, construct: ()=> __stub });\n`;
const replay = `
;globalThis.__out = new Set();
for (const [__name, __a, __b] of ${JSON.stringify(calls)}) {
  try {
    const __fn = eval(__name);
    if (typeof __fn !== 'function') continue;
    for (const __args of [[__a, __b], [__b, __a]]) {
      try {
        const __v = __fn(__args[0], __args[1]);
        if (typeof __v === 'string' && __v.length >= 2 && /^[\\x20-\\x7e]+$/.test(__v)) globalThis.__out.add(__v);
      } catch (e) {}
    }
  } catch (e) {}
}`;
try {
  new Function(stub + src + replay)();
} catch (e) {
  console.error('EVAL ERROR:', e.message);
}
const out = globalThis.__out ? [...globalThis.__out].sort() : [];
console.log(out.join('\n'));
console.error('decoded unique strings:', out.length, 'call sites:', calls.length);
