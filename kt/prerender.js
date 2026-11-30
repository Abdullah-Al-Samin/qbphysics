// Pre-render $...$ / $$...$$ math to KaTeX HTML so the page needs no math library at runtime.
const fs = require('fs'), path = require('path'), katex = require('katex');
const [,, inFile, outFile, cssOut] = process.argv;
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let errors = 0;
function tex(src, display) {
  try { return katex.renderToString(src, {displayMode: display, throwOnError: true, strict: false, output: 'html'}); }
  catch (e) { errors++; return katex.renderToString(src, {displayMode: display, throwOnError: false, strict: false, output: 'html'}); }
}
function md(s) {
  s = String(s ?? ''); let out = '', i = 0;
  const re = /\$\$([\s\S]+?)\$\$|\$([^$]+?)\$/g; let m;
  while ((m = re.exec(s))) {
    out += esc(s.slice(i, m.index));
    out += m[1] !== undefined ? tex(m[1], true) : tex(m[2], false);
    i = re.lastIndex;
  }
  return out + esc(s.slice(i));
}
const data = JSON.parse(fs.readFileSync(inFile, 'utf8'));
for (const p of data) {
  p.qh = md(p.question);
  p.ah = `<ol>${(p.steps || []).map(s => `<li>${md(s)}</li>`).join('')}</ol>` +
    (p.final_answer ? `<div class="final">উত্তর: ${md(p.final_answer)}</div>` : '') +
    (p.book_answer ? `<div class="meta">বইয়ের উত্তর: ${md(p.book_answer)}</div>` : '') +
    (p.note ? `<div class="note">${md(p.note)}</div>` : '');
  p.search = (p.question + ' ' + (p.board || '')).toLowerCase();
  for (const k of ['question', 'steps', 'final_answer', 'book_answer', 'note']) delete p[k];
}
fs.writeFileSync(outFile, JSON.stringify(data));
// KaTeX CSS with the commonly used fonts inlined as data URIs (others dropped)
const dist = path.join(__dirname, 'node_modules/katex/dist');
let css = fs.readFileSync(path.join(dist, 'katex.min.css'), 'utf8');
const keep = ['AMS-Regular','Main-Regular','Main-Bold','Main-Italic','Math-Italic','Size1-Regular','Size2-Regular','Size3-Regular','Size4-Regular'];
css = css.replace(/@font-face\{[^}]*\}/g, block => {
  const m = block.match(/fonts\/KaTeX_([A-Za-z0-9-]+)\.woff2/);
  if (!m || !keep.includes(m[1])) return '';
  const b64 = fs.readFileSync(path.join(dist, 'fonts', `KaTeX_${m[1]}.woff2`)).toString('base64');
  return block.replace(/src:[^;}]*/, `src:url(data:font/woff2;base64,${b64}) format("woff2")`);
});
fs.writeFileSync(cssOut, css);
console.log('math errors:', errors);
