
{
const DATA=JSON.parse(document.getElementById('data').textContent);
const CH=DATA.chapters;
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const bn=n=>String(n).replace(/\d/g,d=>'০১২৩৪৫৬৭৮৯'[d]);
const LOCK='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>';
const OPEN='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 7.5-2"/></svg>';
/* Store: the one place student data is read/written. Shape: {v:1, open:[ids], mine:[ids], updated:ms}.
   Today it is this browser's localStorage. To add accounts later, replace load()/save() with calls to
   a server (e.g. Netlify Identity + a Function + database) that returns/accepts the same shape. */
const Store={
  key:'khata-v1',
  load(){let d={};try{d=JSON.parse(localStorage.getItem(this.key)||'{}')}catch(e){}
    if(!d.open){try{d.open=JSON.parse(localStorage.getItem('khata-all-open')||'[]')}catch(e){d.open=[]}}
    return {v:1,open:d.open||[],mine:d.mine||[],updated:d.updated||0}},
  save(d){try{localStorage.setItem(this.key,JSON.stringify(d))}catch(e){}}
};
const st0=Store.load();
let opened=new Set(st0.open),mine=new Set(st0.mine);
const save=()=>Store.save({v:1,open:[...opened],mine:[...mine],updated:Date.now()});
const $=id=>document.getElementById(id);
const done=c=>{let n=0;for(const i of opened)if(i.startsWith(c.id+':'))n++;return n};
const nmine=c=>{let n=0;for(const i of mine)if(i.startsWith(c.id+':'))n++;return n};
let book='all',view='home',pendingJump=null,cur=null,page='all',q='',sheets=[],byId=new Map();

function chapMenu(){
  $('chaps').innerHTML=`<a class="chip" href="#home" ${!cur?'aria-current="page"':''}>হোম</a>`+
    CH.map(c=>`<a class="chip" href="#${esc(c.id)}" ${cur===c?'aria-current="page"':''}>${esc(bn(c.no))}. ${esc(c.short||c.title)}</a>`).join('')+
    `<a class="chip warn" href="#errors" ${view==='errors'?'aria-current="page"':''}>⚠ ত্রুটি</a>`;
}
function home(){
  $('title').textContent='উচ্চতর গণিত ২য় পত্র — সমাধান খাতা';
  $('sub').textContent='কেতাব ও অসীম কুমার সাহা (অক্ষরপত্র) বইয়ের অনুশীলনীর পূর্ণাঙ্গ সমাধান (MCQ বাদে)। দুই বইয়ে একই প্রশ্ন থাকলে একবারই দেওয়া, পাশে দুই বইয়ের নাম। একটি অধ্যায় বেছে নিন।';
  $('tools-home').hidden=false;
  $('shelf').innerHTML=CH.map(c=>{const n=c.count,d=Math.min(done(c),n),s=c.stars;
    return `<a class="book" href="#${esc(c.id)}"><div class="no">অধ্যায় ${esc(bn(c.no))}</div><h2>${esc(c.title)}</h2>
    <div class="st">${esc(c.section)} · ${bn(n)}টি প্রশ্ন · ★ ${bn(s)}টি</div><div class="st">খোলা ${bn(d)} / ${bn(n)}${nmine(c)?` · আমার তালিকায় ${bn(nmine(c))}টি`:''}</div>
    <div class="pm"><i style="width:${n?d/n*100:0}%"></i></div></a>`}).join('');
}
function card(x){
  const o=opened.has(x.id);
  return `<article class="sheet${o?' open':''}${x.star?' imp':''}${mine.has(x.id)?' mine':''}" data-id="${esc(x.id)}">
  <div class="lab">${esc(bn(x.qno||''))}<br>${esc(x.label||'')}</div>
  <p class="q">${x.star?'<span class="star" title="গুরুত্বপূর্ণ">★</span> ':''}${x.qh}</p>
  <div class="meta"><span class="src">${(x.tags||['কেতাব']).map(g=>`<button class="tag${g.startsWith('অসীম')?' os':''}" data-b="${g.startsWith('অসীম')?'o':'k'}" title="এই বইয়ের সব প্রশ্ন দেখুন">${esc(g)}</button>`).join('')}${x.board?`<span>[${esc(x.board)}]</span>`:''}</span>${x.incomplete?'<span class="inc">প্রশ্ন অসম্পূর্ণ</span>':''}<button class="mark" aria-pressed="${mine.has(x.id)}" title="নিজের গুরুত্বপূর্ণ তালিকায় রাখুন">${mine.has(x.id)?'✓ আমার তালিকায় আছে':'+ আমার তালিকায় রাখো'}</button></div>
  <button class="lock" aria-expanded="${o}">${o?OPEN+'আবার লক করুন':LOCK+'উত্তর দেখুন'}</button>
  <div class="ans">${o?x.ah:''}</div></article>`;
}
async function load(c){
  if(c.problems)return true;
  $('list').innerHTML='<p class="empty">লোড হচ্ছে…</p>';sheets=[];
  try{const r=await fetch('data/'+c.id+'.json');if(!r.ok)throw 0;c.problems=await r.json();return true}
  catch(e){$('list').innerHTML='<p class="empty">অধ্যায়টি লোড করা যায়নি। পেজটি রিফ্রেশ করুন।</p>';return false}
}
function openChapter(c){
  page='all';q='';$('find').value='';setBook('all');
  $('title').textContent=`${c.title} — সমাধান খাতা`;
  $('sub').textContent=`অধ্যায় ${bn(c.no)} · ${c.section}${c.extra||''} (MCQ বাদে)। উত্তর লক করা আছে, দেখতে লক বাটনে চাপুন। ★ = গুরুত্বপূর্ণ (একাধিক বোর্ড/সালে এসেছে)।`;
  const qnos=[...new Set(c.problems.map(x=>x.qno))];
  $('chips').innerHTML=['all','star','mine','board',...qnos].map(v=>`<button class="chip" data-p="${esc(v)}" aria-pressed="${v==='all'}">${v==='all'?'সব':v==='star'?'★ গুরুত্বপূর্ণ':v==='mine'?'আমার তালিকা':v==='board'?'সাল দেওয়া':esc(bn(v))}</button>`).join('');
  byId=new Map(c.problems.map(x=>[x.id,x]));
  $('list').innerHTML=c.problems.map(card).join('');
  sheets=[...$('list').children];
  filter();
}
function setBook(b){book=b;$('bk').querySelectorAll('.chip').forEach(k=>k.setAttribute('aria-pressed',k.dataset.k===b))}
function filter(){
  let n=0;
  for(const el of sheets){const x=byId.get(el.dataset.id);
    const tg=x.tags||['কেতাব'];const ok=(page==='all'||(page==='star'?x.star:page==='mine'?mine.has(x.id):page==='board'?!!(x.board&&x.board.trim()):String(x.qno)===String(page)))&&(!q||x.search.includes(q))&&(book==='all'||(book==='k'?tg.includes('কেতাব'):tg.some(g=>g.startsWith('অসীম'))));
    el.hidden=!ok;if(ok)n++}
  $('empty').hidden=n>0;prog();
}
function prog(){if(!cur||!cur.problems)return;const n=Math.min(done(cur),cur.problems.length),t=cur.problems.length;$('prog').textContent=`খোলা ${bn(n)} / ${bn(t)}`;$('mt').style.width=(t?n/t*100:0)+'%'}
function toggle(el,on,quiet){
  const x=byId.get(el.dataset.id);const b=el.querySelector('.lock'),a=el.querySelector('.ans');
  if(on){opened.add(x.id);el.classList.add('open');a.innerHTML=x.ah;b.innerHTML=OPEN+'আবার লক করুন';b.setAttribute('aria-expanded','true')}
  else{opened.delete(x.id);el.classList.remove('open');a.innerHTML='';b.innerHTML=LOCK+'উত্তর দেখুন';b.setAttribute('aria-expanded','false')}
  if(!quiet){save();prog()}
}
function errors(){
  $('title').textContent='ত্রুটি ও বিশেষ নোট';
  $('sub').textContent='বইয়ের ছাপার ভুল, ভুল উত্তর, অস্পষ্ট লেখা বা অনুমান করে সমাধান করা প্রশ্নগুলোর তালিকা।';
  $('errlist').innerHTML=CH.map(c=>{const es=(c.errors||[]);if(!es.length)return'';
    return `<h2 class="errh">অধ্যায় ${esc(bn(c.no))}: ${esc(c.title)}</h2>`+es.map(e=>`<div class="err"><div class="k">${esc(e.kind)}</div><h3>${e.tagtext?esc(e.tagtext):'প্রশ্ন '+esc(bn(e.qno))+esc(e.label||'')}</h3><p>${esc(e.text)}</p>${(e.qno||e.id)?`<button class="go" data-c="${esc(c.id)}" data-q="${esc(e.qno||e.gq||'')}" data-l="${esc(e.label||'')}" data-i="${esc(e.id||'')}">প্রশ্নে যান →</button>`:''}</div>`).join('')}).join('');
}
function route(){
  const h=location.hash.slice(1);const c=CH.find(c=>c.id===h)||null;
  const v=c?'ch':(h==='errors'?'errors':'home');
  if(c!==cur||v!==view||v!=='ch'){cur=c;view=v;
    $('home').hidden=v!=='home';$('tools-home').hidden=v!=='home';$('errs').hidden=v!=='errors';$('chview').hidden=v!=='ch';$('chbar').hidden=v!=='ch';
    chapMenu();window.scrollTo(0,0);
    if(v==='ch'){$('title').textContent=c.title;load(c).then(ok=>{if(ok&&cur===c){openChapter(c);jump()}});return}
    else if(v==='errors')errors();else home();
  }
  jump();
}
function jump(){
  if(cur&&cur.problems&&pendingJump&&cur&&cur.id===pendingJump.c){const j=pendingJump;pendingJump=null;
    page=j.q;$('chips').querySelectorAll('.chip').forEach(k=>k.setAttribute('aria-pressed',k.dataset.p===j.q));filter();
    const x=j.i?cur.problems.find(x=>x.id===j.i):cur.problems.find(x=>x.qno===j.q&&(x.label||'')===j.l);const el=x&&sheets.find(s=>s.dataset.id===x.id);
    if(el){el.scrollIntoView({block:'center'});el.classList.add('flash');setTimeout(()=>el.classList.remove('flash'),2200)}}
}
$('errlist').addEventListener('click',e=>{const b=e.target.closest('.go');if(!b)return;pendingJump={c:b.dataset.c,q:b.dataset.q,l:b.dataset.l,i:b.dataset.i};if(location.hash==='#'+b.dataset.c)route();else location.hash=b.dataset.c});
$('bk').addEventListener('click',e=>{const c=e.target.closest('.chip');if(!c)return;setBook(c.dataset.k);filter()});
$('list').addEventListener('click',e=>{const m=e.target.closest('.mark');if(m){const el=m.closest('.sheet'),id=el.dataset.id,on=!mine.has(id);on?mine.add(id):mine.delete(id);m.setAttribute('aria-pressed',on);m.textContent=on?'✓ আমার তালিকায় আছে':'+ আমার তালিকায় রাখো';el.classList.toggle('mine',on);save();if(page==='mine')filter();return}
const t=e.target.closest('.tag');if(t){setBook(book===t.dataset.b?'all':t.dataset.b);filter();window.scrollTo({top:document.querySelector('header').offsetHeight,behavior:'smooth'});return}const b=e.target.closest('.lock');if(!b)return;const el=b.closest('.sheet');toggle(el,!el.classList.contains('open'))});
$('chips').addEventListener('click',e=>{const c=e.target.closest('.chip');if(!c)return;page=c.dataset.p;$('chips').querySelectorAll('.chip').forEach(k=>k.setAttribute('aria-pressed',k===c));filter();window.scrollTo({top:document.querySelector('header').offsetHeight,behavior:'smooth'})});
$('find').addEventListener('input',e=>{q=e.target.value.trim().toLowerCase();filter()});
$('all').onclick=()=>{sheets.filter(el=>!el.hidden&&!el.classList.contains('open')).forEach(el=>toggle(el,true,1));save();prog()};
$('none').onclick=()=>{sheets.filter(el=>!el.hidden&&el.classList.contains('open')).forEach(el=>toggle(el,false,1));save();prog()};
$('exp').onclick=async()=>{const code=btoa(unescape(encodeURIComponent(JSON.stringify({v:1,open:[...opened],mine:[...mine]}))));$('code').value=code;
  try{await navigator.clipboard.writeText(code);$('syncmsg').textContent='কোড কপি হয়েছে। অন্য ডিভাইসে এই পাতায় পেস্ট করুন।'}catch(e){$('code').select();$('syncmsg').textContent='কোড তৈরি হয়েছে, নিজে কপি করে নিন।'}};
$('imp').onclick=()=>{try{const d=JSON.parse(decodeURIComponent(escape(atob($('code').value.trim()))));(d.open||[]).forEach(i=>opened.add(i));(d.mine||[]).forEach(i=>mine.add(i));save();home();$('syncmsg').textContent='প্রগতি যোগ হয়েছে।'}catch(e){$('syncmsg').textContent='কোডটি ঠিক নয়, আবার চেষ্টা করুন।'}};
{const bar=$('bar'),b=$('mtog');const set=c=>{bar.classList.toggle('collapsed',c);b.setAttribute('aria-expanded',!c);b.textContent=c?'▼ মেনু দেখাও':'▲ মেনু লুকাও';try{localStorage.setItem('khata-menu',c?'1':'0')}catch(e){}};
let c0=false;try{c0=localStorage.getItem('khata-menu')==='1'}catch(e){}set(c0);b.onclick=()=>set(!bar.classList.contains('collapsed'))}
addEventListener('hashchange',route);
route();
}
