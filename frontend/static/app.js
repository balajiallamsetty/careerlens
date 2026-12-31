'use strict';
const $=s=>document.querySelector(s), main=$('main'), pages=['Import','Profile','Compare','Skill gaps','Roadmap','Report'];
let state,p,c,r,draft,evidence,page=0,filter='All',timer,busy=false,compare=[];
const esc=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const btn=(label,act,val='',cls='',disabled=false)=>`<button class="${cls}" data-act="${act}" data-v="${esc(val)}" ${disabled?'disabled':''}>${esc(label)}</button>`;
const go=(label,i,cls='primary')=>btn(label,'go',i,cls);
const tags=(xs,cls='')=>`<div class="tags">${xs.map(x=>`<span class="tag ${cls}">${esc(x)}</span>`).join('')||'<small>None</small>'}</div>`;
const pct=x=>Number(x).toFixed(1)+'%',bar=x=>`<progress max="100" value="${x}" aria-label="${pct(x)}"></progress>`;
const options=(items,v)=>items.map(x=>`<option ${x===v?'selected':''}>${esc(x)}</option>`).join('');
function notice(t){clearTimeout(timer);$('#notice').textContent=t;timer=setTimeout(()=>$('#notice').textContent='',6000)}
async function api(path,data){
 const file=data instanceof FormData;
 const res=await fetch('/api/'+path,data?{method:'POST',headers:file?{}:{'Content-Type':'application/json'},body:file?data:JSON.stringify(data)}:{});
 const out=await res.json();if(!res.ok)throw Error(out.error||'Request failed. Check your entries.');return out
}
function sync(x){state=x;p=x.profile;c=x.catalog;r=x.ranks;$('#status').textContent=x.storage}
const current=()=>r.find(x=>x.name===p.target)||r[0];
const pageHeading=(name,desc)=>`<h1>${name}</h1><p>${desc}</p>`;
function mapArt(){
return `<div class="map"><svg viewBox="0 0 570 570" role="img" aria-label="An illustrated learning path through contour lines from your skills to your career goal">
<defs><pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="5" cy="5" r="1" fill="#388e7e" opacity=".26"/></pattern></defs><rect width="570" height="570" fill="url(#dots)"/>
${[[55,100],[510,470]].map(([x,y])=>Array.from({length:18},(_,i)=>`<ellipse cx="${x}" cy="${y}" rx="${80+i*17}" ry="${47+i*10}" transform="rotate(-32 ${x} ${y})" fill="none" stroke="#89c6b9" opacity=".62"/>`).join('')).join('')}
<circle cx="425" cy="115" r="86" fill="#ffda83"/><path d="M105 432C102 302 360 425 291 293S105 195 202 152Q260 124 425 115" fill="none" stroke="#007560" stroke-width="5" stroke-dasharray="10 8"/>
${[[105,432,'Your skills'],[291,293,'Learning plan'],[425,115,'Career goal']].map(([x,y,t])=>`<g transform="translate(${x} ${y})"><circle r="19" fill="white"/><circle r="12" fill="#007560"/><rect x="-74" y="29" width="148" height="40" rx="9" fill="#112d40"/><text y="55" text-anchor="middle" fill="white" font-size="17" font-weight="600">${t}</text></g>`).join('')}
<path d="M425 100V46l50 17-50 17" stroke="#112d40" stroke-width="4" fill="#007560"/></svg></div>`}
function start(){return `<div class="intro"><section><div class="eyebrow">Career assessment</div><h1>Where could your<br>skills take you?</h1><p>Compare ten careers and build a learning plan around the skills you already have.</p>
<div class="drop"><svg width="44" height="44" viewBox="0 0 44 44" fill="none" stroke="#00745f" stroke-width="2.4"><path d="M22 29V6m-9 9 9-9 9 9M6 26v10q0 3 3 3h26q3 0 3-3V26"/></svg><b>Drop your résumé here</b><small>PDF or DOCX · Up to 5 MiB</small><input hidden type=file accept=".pdf,.docx" id=file>${btn('Choose file','file','','primary')}</div>
${go('Enter skills manually  →',1,'wide')}<footer><small>Your file stays on this computer. Review the extracted information before saving to your configured store.</small></footer></section>${mapArt()}</div>`}
function checks(key,items){return `<div class="tags">${items.map(x=>`<label><input type="checkbox" data-key="${key}" value="${esc(x)}" ${draft[key].includes(x)?'checked':''}> ${esc(x)}</label>`).join('')}</div>`}
function review(){
 draft??=structuredClone(p);
 return pageHeading('Review your profile','Select only skills you can demonstrate. Saving updates all ten career scores.')+`<div class="grid"><div class="panel">
<h2>Skills</h2><label>Describe your experience<textarea id="phrase" placeholder="Built dashboards in Python and SQL"></textarea></label>${btn('Find skills','suggest')}
${evidence?`<div class="line"><b>${esc(evidence.mode)} · Confirm suggestions below ${evidence.truncated?" · First 100 phrases reviewed":""}</b>${checks('skills',evidence.exact)}${evidence.suggestions.map(s=>`<small>${esc(s.phrase)} → ${esc(s.skill)} · similarity ${Number(s.score).toFixed(2)}</small>`).join('<br>')}${checks('skills',[...new Set(evidence.suggestions.map(s=>s.skill))])}${btn('Dismiss suggestions','dismiss')}</div>`:''}
<label><span class="searchLabel">Search the catalogue</span><input type=search id=search placeholder="Filter skills"></label><div id=skills>${['technical','soft'].map(k=>`<b>${k==='technical'?'Technical':'Soft'} skills</b>${checks('skills',Object.keys(c.skills).filter(x=>c.skills[x].kind.toLowerCase()===k))}`).join('')}</div></div>
<div><section class="panel"><h2>Career preferences</h2>Interests${checks('interests',c.interests)}Subjects studied${checks('subjects',c.subjects)}
<label>Preferred role<select id=preferred><option value="">Highest match</option>${options(c.roles,draft.target)}</select></label>
${btn('Save and compare →','save','','primary wide')}</section>
<section class="panel"><h2>Background</h2><p>Remove personal details you don’t want saved.</p>${['education','certifications','projects','experience'].map(k=>`<label>${k[0].toUpperCase()+k.slice(1)}<textarea rows="3" maxlength="500" data-field="${k}">${esc(draft[k])}</textarea></label>`).join('')}${btn('Reset profile','reset','','danger')}</section></div></div>`}
function reasons(x){return `<p>${esc(x.description)}</p><small>Readiness ${pct(x.readiness)} × 75% · Interest ${p.interests.length?pct(x.interest)+' × 15%':'omitted'} · Education ${p.subjects.length?pct(x.education)+' × 10%':'omitted'}. Available weights are normalized.</small><h3>Matched</h3>${tags(x.matched,'good')}${Object.entries(x.gaps).map(([k,a])=>`<b>${k} gaps</b>${tags(a)}`).join('')}<b>Next step · ${esc(x.plan[0]||'Practise a portfolio project')}</b>`}
function dashboard(){
 if(!compare.length)compare=r.slice(0,2).map(x=>x.name);
 const known=[...new Set([...p.skills,...p.done])];
 return pageHeading('Career matches','Compatibility combines weighted skill coverage, interests and education. It does not predict hiring.')+`<div class="grid"><div class="panel"><h2>Top five roles</h2>${r.slice(0,5).map((x,i)=>`<div class="line"><div class="row"><b><span class="rank">0${i+1}</span>${x.name}</b><b class="accent">${pct(x.compatibility)}</b></div>${bar(x.compatibility)}<div class="row"><details><summary>Why this match?</summary>${reasons(x)}</details>${btn('Explore role','target',x.name)}</div></div>`).join('')}</div><div><div class="panel"><h2>Your skills · ${known.length}</h2>${['technical','soft'].map(k=>k+tags(known.filter(x=>c.skills[x].kind.toLowerCase()===k))).join('')}${go('Edit profile',1,'')}</div><div class="panel">${targetPicker()}${go('View skill gaps',3)}</div></div></div><div class="panel"><h2>Compare two careers</h2><div class="half">${compare.map((name,i)=>`<div><select aria-label="Role ${i+1}" data-compare="${i}">${options(c.roles,name)}</select>${reasons(r.find(x=>x.name===name))}</div>`).join('')}</div></div>`}
function targetPicker(){return `<label>Target career<select id="target">${options(c.roles,current().name)}</select></label>`}

function gaps(){
 const x=current();return pageHeading('Skill gaps',x.description)+`<div class="grid"><div class="panel"><h2>${x.name}</h2><div class="actions">${['All','essential','recommended','optional'].map(k=>btn(k,'filter',k,k===filter?'primary':'')).join('')}</div>${Object.entries(x.gaps).filter(([k])=>filter==='All'||k===filter).map(([k,a])=>`<div class="line"><b>${k.toUpperCase()} · weight ${{essential:3,recommended:2,optional:1}[k]}</b>${tags(a)}</div>`).join('')}<h3>Matched skills</h3>${tags(x.matched.map(s=>s+' · '+x.weights[s]),'good')}</div><div class="panel">${targetPicker()}<div class="big">${pct(x.readiness)}</div>${bar(x.readiness)}<p>Readiness · ${x.earned} of ${x.total} weighted points</p>${go('Open roadmap →',4)}</div></div>`}
function roadmap(){
 const x=current(),known=[...p.skills,...p.done],hours=k=>x.plan.reduce((sum,s)=>sum+c.skills[s][k],0);
 return pageHeading('Learning roadmap',x.name)+`<div class="grid"><div>${['Beginner','Intermediate','Advanced'].map((stage,i)=>{
 const items=x.plan.filter(s=>c.skills[s].stage===i+1);
 return !items.length?'':`<section class="panel"><h2>${stage}</h2>${items.map(s=>{
 const v=c.skills[s],need=v.requires.filter(a=>!known.includes(a));
 return `<div class="line step"><div class="row"><b>${s}</b><small>${v.low}–${v.high} hours · ${{1:'Optional',2:'Recommended',3:'Essential'}[x.weights[s]]||'Prerequisite'}</small></div><p>${esc(v.project)}</p>${need.length?`<p>First complete ${need.join(', ')}</p>`:''}<div class="row"><a href="${esc(v.url)}" target="_blank" rel="noreferrer">Study ${s} ↗</a>${btn('Mark complete','toggle',s,'',need.length>0)}</div></div>`}).join('')}</section>`}).join('')||'<section class="panel">All requirements covered. Apply these skills in a portfolio project.</section>'}</div><div class="panel">${targetPicker()}<div class="big">${pct(x.progress)}</div>${bar(x.progress)}<p>${x.covered.length} known · ${x.waived.length} waived · ${x.plan.length} left<br>${hours('low')}–${hours('high')} estimated hours remaining</p><p>Readiness ${pct(x.readiness)}</p><h3>Completed across roles</h3>${p.done.map(s=>`<div class="row line">${s}${btn('Undo','toggle',s)}</div>`).join('')||'<p>No completed tasks yet.</p>'}${go('Preview report',5)}</div></div>`}
function report(){const x=current();return pageHeading('Career assessment',new Date().toLocaleDateString()+' · Revision '+p.revision+' · '+esc(p.mode))+`<div class="grid"><div class="panel"><h2>${x.name}</h2><div class="big">${pct(x.compatibility)} compatibility</div>${reasons(x)}<h3>Learning plan · ${pct(x.progress)} complete</h3>${tags(x.plan)}</div><div class="panel"><h2>Top five</h2>${r.slice(0,5).map(a=>`<div class="row line">${a.name}<b>${pct(a.compatibility)}</b></div>`).join('')}<p>These scores reflect your profile and the CareerLens catalogue. They are not hiring probabilities.</p>${btn('Download PDF','pdf','','primary wide')}</div></div>`}
function render(i=page){
 page=i;document.title=pages[i]+' · CareerLens';
 $('nav').innerHTML=pages.map((x,j)=>btn(x,'go',j,j===i?'active':'',j>1&&!r.length)).join('');
 main.innerHTML=[start,review,dashboard,gaps,roadmap,report][i]();
 notice("");if(!i){let zone=$('.drop');zone.ondragover=e=>{e.preventDefault();zone.classList.add('over')};zone.ondragleave=()=>zone.classList.remove('over');zone.ondrop=e=>{e.preventDefault();zone.classList.remove('over');upload(e.dataTransfer.files[0])}}
}
async function run(fn){
 if(busy)return;busy=true;document.body.classList.add('busy');let id=setTimeout(()=>notice('Working…'),250);
 try{await fn();if($('#notice').textContent==='Working…')notice('')}catch(e){notice(e.message)}finally{clearTimeout(id);busy=false;document.body.classList.remove('busy')}
}
function upload(file){if(!file)return;run(async()=>{
 if(file.size>5242880)throw Error('Choose a file up to 5 MiB.');
 const data=new FormData();data.append('file',file);const a=await api('import',data);
 draft=structuredClone(p);for(const k of ['education','certifications','projects','experience','mode'])draft[k]=a[k]||'';
 evidence=a;render(1);notice('Review all sections and confirm your skills before saving.');window.scrollTo(0,0)
})}
async function save(next,i){
 const before=current();sync(await api('save',next));draft=null;evidence=null;compare=[];render(i);
 if(i===4&&before&&before.name===current().name)notice('Readiness '+pct(before.readiness)+' → '+pct(current().readiness));else window.scrollTo(0,0)
}
document.onclick=e=>{
 const b=e.target.closest('[data-act]');if(!b||busy)return;
 const {act,v}=b.dataset;if(act==='file'){ $('#file').click();return }
 run(async()=>{switch(act){
 case 'go':
 if(page===1&&+v!==1&&JSON.stringify(draft)!==JSON.stringify(p)){if(!confirm('Discard unsaved changes?'))return;draft=null;evidence=null}
 if(+v===3)filter='All';render(+v);window.scrollTo(0,0);break;
 case 'save':await save(draft,2);break;
 case 'suggest':{const text=$('#phrase').value;evidence=await api('suggest',{text});draft.mode=evidence.mode;render();$('#phrase').value=text;break}
 case 'dismiss':evidence=null;render();break;
 case 'filter':filter=v;render();break;
 case 'target':filter='All';await save({...p,target:v},3);break;
 case 'toggle':await save({...p,done:p.done.includes(v)?p.done.filter(s=>s!==v):[...p.done,v]},4);break;
 case 'reset':if(confirm('Delete the saved profile and all learning progress?')){sync(await api('reset',{revision:p.revision}));draft=evidence=null;compare=[];render(0)}break;
 case 'pdf':{const res=await fetch('/api/report?revision='+p.revision);if(!res.ok)throw Error('Report unavailable. Reload your profile and try again.');const a=document.createElement('a');a.href=URL.createObjectURL(await res.blob());a.download='CareerLens_Assessment.pdf';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),10000);break}
 }})
};
document.oninput=({target:t})=>{
 if(t.dataset.field)draft[t.dataset.field]=t.value;
 if(t.id==='search')document.querySelectorAll('#skills label').forEach(el=>el.hidden=!el.textContent.toLowerCase().includes(t.value.toLowerCase()))
};
document.onchange=({target:t})=>{
 if(t.id==='file')upload(t.files[0]);
 if(t.id==='preferred')draft.target=t.value;
 if(t.id==='target')run(()=>save({...p,target:t.value},page));
 if(t.dataset.compare!=null){compare[t.dataset.compare]=t.value;render()}
 if(t.dataset.key){
 const key=t.dataset.key;draft[key]=draft[key].filter(s=>s!==t.value);if(t.checked)draft[key].push(t.value);
 document.querySelectorAll('input[data-key]').forEach(el=>{if(el.value===t.value&&el.dataset.key===key)el.checked=t.checked})
 }
};
run(async()=>{try{sync(await api('state'));render(r.length?2:0)}catch(e){main.textContent='Workspace unavailable. Check your Atlas settings and reload.';throw e}});

