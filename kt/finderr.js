const katex=require('katex'),d=require('./raw.json');
const re=/\$\$([\s\S]+?)\$\$|\$([^$]+?)\$/g;
for(const p of d){for(const s of [p.question,p.final_answer,p.book_answer,p.note,...p.steps]){let m;re.lastIndex=0;while((m=re.exec(s||''))){try{katex.renderToString(m[1]??m[2],{throwOnError:true,strict:false})}catch(e){console.log(p.id,p.qno,p.label,JSON.stringify(m[0]).slice(0,200),e.message.slice(0,120))}}}}
