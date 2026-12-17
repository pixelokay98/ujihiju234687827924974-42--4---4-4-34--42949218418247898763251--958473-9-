// usage: node decode2.js <chunk.js> <fnName>
// Evals the chunk with stubbed imports, then replays only fnName's literal
// call sites and prints readable decoded strings (one per line).
const fs = require('fs');
const [file, target] = process.argv.slice(2);
let src = fs.readFileSync(file, 'utf8');
const callRe = /([A-Za-z_$][\w$]*)\(\s*"([^"]{2,8})"\s*,\s*(-?\d+)\s*\)|([A-Za-z_$][\w$]*)\(\s*(-?\d+)\s*,\s*"([^"]{2,8})"\s*\)/g;
const calls = [];
let m;
while ((m = callRe.exec(src))) {
  if (m[1] === target) calls.push([m[2], parseInt(m[3])]);
  else if (m[4] === target) calls.push([parseInt(m[5]), m[6]]);
}
src = src.replace(/import\s*\{([^}]*)\}\s*from\s*"[^"]*";?/g, (a, names) =>
  names.split(',').map(s => s.trim()).filter(Boolean).map(s => {
    const p = s.split(/\s+as\s+/);
    return 'const ' + p[p.length - 1].trim() + ' = __stub;';
  }).join('\n'));
src = src.replace(/export\s*\{[^}]*\};?/g, '');
const stub = 'const __stub = new Proxy(function(){}, { get: (t,k)=> (k===Symbol.toPrimitive? ()=>0 : __stub), apply: ()=> __stub, construct: ()=> __stub });\n';
const replay = `
;{
  const __out = new Set();
  let __fn;
  try { __fn = eval(${JSON.stringify(target)}); } catch (e) {}
  if (typeof __fn === 'function') {
    for (const [__a, __b] of ${JSON.stringify(calls)}) {
      for (const __args of [[__a, __b], [__b, __a]]) {
        try {
          const __v = __fn(__args[0], __args[1]);
          if (typeof __v === 'string' && __v.length >= 2 && /^[\\x20-\\x7e]+$/.test(__v)) __out.add(__v);
        } catch (e) {}
      }
    }
  }
  console.log([...__out].join('\\n'));
}`;
new Function(stub + src + replay)();
