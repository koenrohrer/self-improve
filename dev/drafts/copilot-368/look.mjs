// Reads VS Code's own Copilot runtime as text, on GitHub's Windows machine: which tools run a command or write a file, and what a hook's matcher is compared with.
//   node look.mjs <VS Code folder> <word>...      every place a word stands, with what is around it. Runs nothing of what it reads.
import fs from 'node:fs'; import path from 'node:path';
const [root, ...words] = process.argv.slice(2), files = [];
const walk = d => { for (const e of fs.readdirSync(d, {withFileTypes: true})) { const p = path.join(d, e.name); if (e.isDirectory()) walk(p); else if (/copilot/i.test(p) && /\.(m?js|cjs|node|exe|dll|json|md)$/.test(p) && fs.statSync(p).size < 400e6) files.push(p); } };
walk(root);
for (const f of files) {
  if (/[\\/]@github[\\/]copilot|copilot-sdk/.test(f) && /package\.json$/.test(f)) { try { const j = JSON.parse(fs.readFileSync(f)); if (j.version && /copilot/.test(j.name)) console.log('PACKAGE', j.name, j.version, f); } catch {} }
  const t = fs.readFileSync(f).toString('latin1');
  for (const w of words) { let n = 0, at = -1, last = -9999; while ((at = t.indexOf(w, at + 1)) >= 0 && n < 12) { if (at - last < 500) continue; last = at; n++; console.log(`\n== ${w} | ${path.relative(root, f)} @${at}\n${t.slice(Math.max(0, at - 350), at + 450).replace(/[^\x20-\x7e]+/g, ' ')}`); } }
}
