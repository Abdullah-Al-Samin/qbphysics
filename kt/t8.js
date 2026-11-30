const {JSDOM}=require('jsdom');const fs=require('fs');const wc=require('crypto').webcrypto;
const root='/home/claude/hscmath/';
function mk(url){return new JSDOM(fs.readFileSync(root+'index.html','utf8'),{runScripts:'dangerously',url,pretendToBeVisual:true,
 beforeParse(w){Object.defineProperty(w,'crypto',{value:wc});w.TextEncoder=TextEncoder;w.TextDecoder=TextDecoder;w.Response=Response;
  w.fetch=async u=>new Response(fs.readFileSync(root+u.split('?')[0],'utf8'),{status:200});w.scrollTo=()=>{};}})}
const sl=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 const a=mk('https://x.test/#ch3');const d=a.window.document;await sl(100);
 d.getElementById('gate-p').value='wrong';d.getElementById('gate-f').dispatchEvent(new a.window.Event('submit',{cancelable:true}));await sl(1500);
 console.log('wrong:',d.getElementById('gate-m').textContent,!!d.getElementById('gate'));
 d.getElementById('gate-p').value='doierdaam5taka';d.getElementById('gate-f').dispatchEvent(new a.window.Event('submit',{cancelable:true}));await sl(2500);
 console.log('right: gate',!!d.getElementById('gate'),'sheets',d.querySelectorAll('.sheet').length,'title',d.getElementById('title').textContent);
 const key=a.window.localStorage.getItem('khata-key');
 const b=mk('https://x.test/#home');b.window.localStorage.setItem('khata-key',key);
})();
