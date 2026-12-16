{
const C=JSON.parse(document.getElementById('cur').textContent);
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
const safeUrl=u=>/^https:\/\//.test(u||'')?u:'';
const ls={get(k,d){try{const v=localStorage.getItem(k);return v==null?d:JSON.parse(v)}catch(e){return d}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
const pd=s=>{const[a,b,c]=s.split('-').map(Number);return new Date(a,b-1,c)};
const iso=d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
const DL=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'],DN=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'],MN=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],ML=['January','February','March','April','May','June','July','August','September','October','November','December'];
const START=pd(C.start),NDAYS=C.W.length*7;
const dateOf=i=>{const d=new Date(START);d.setDate(d.getDate()+i);return d};
const idxOf=s=>Math.round((pd(s)-START)/864e5);
const todayIdx=()=>Math.min(Math.max(idxOf(iso(new Date())),0),NDAYS-1);
const ago=t=>{const m=Math.round((Date.now()-t)/6e4);return m<1?'just now':m<60?m+' min ago':m<1440?Math.round(m/60)+' h ago':Math.round(m/1440)+' d ago'};
const when=t=>new Date(t).toLocaleString([], {weekday:'short',hour:'2-digit',minute:'2-digit'});
let idx=todayIdx(),T={},E={},SC={},MEM=[],ME=null,INV='',REPO='',selW=null,editing=null,token=ls.get('gcr-token','');
const NOTES={'2026-12-16':'Visa: Graduate visa applications from 1 Jan 2027 get 18 months, so apply before 31 Dec to keep 2 years.','2026-12-29':'Visa check: has the Graduate visa application gone in?','2026-12-24':'Christmas Eve: do what you can.','2026-12-25':'Christmas Day: optional.','2026-12-26':'Boxing Day: optional.','2027-03-13':'Hack-A-Bot 2027 in Manchester this weekend (13-14 Mar): go instead of the Saturday build.'};

/* ---- api ---- */
async function api(path,body){
  const r=await fetch('/api/'+path,{method:body?'POST':'GET',headers:{'content-type':'application/json','x-token':token},body:body?JSON.stringify(body):undefined});
  const d=await r.json().catch(()=>({}));if(!r.ok)throw Object.assign(new Error(d.error||'Request failed'),{status:r.status});return d;
}
async function pull(){
  try{const s=await api('state');ME=s.me;MEM=s.members;INV=s.invite||'';REPO=s.repo||'';if(document.activeElement?.id!=='repo-url')$('repo-url').value=REPO;
    T={};s.ticks.forEach(x=>T[x.member+'|'+x.day+'|'+x.item]=x);
    E={};s.edits.forEach(x=>E[x.id]={...x.data,_by:x.by,_at:x.at});
    SC={};s.scores.forEach(x=>SC[x.member+'|'+x.week]={...x.data,_at:x.at});
    if(document.activeElement?.id!=='name')$('name').value=ME.name;
    $('sync').textContent='Synced';$('sync').className='pill ok';render();
  }catch(e){if(e.status===401){token='';ls.set('gcr-token','');showJoin()}else{$('sync').textContent='Offline';$('sync').className='pill'}}
}
function showJoin(){$('join').hidden=false;const m=location.hash.match(/invite=([a-f0-9]+)/);if(m)$('j-code').value=m[1];$('j-name').focus()}

/* ---- the day ---- */
function base(i){
  const w=C.W[Math.floor(i/7)],p=i%7,d=dateOf(i),wk=w.n;let t;
  if(p<4)t={kind:'day',title:w.days[p][0],learn:w.days[p][1],do:w.days[p][2],hrs:3};
  else if(p===4)t={kind:'sat',title:w.sat[0],learn:'Re-read your notes from this week; keep the core resource open',do:w.sat[1],hrs:5};
  else if(p===5)t={kind:'sun',title:'Weekly review and scorecard',learn:'Read everyone\u2019s scorecards below',do:'Fill in your scorecard below, plan next week, and draft Tuesday\u2019s LinkedIn post.',hrs:1};
  else t={kind:'day',title:w.mon[0],learn:w.mon[1],do:w.mon[2],hrs:3};
  const dow=d.getDay(),plus=[];
  if(dow===2)plus.push(wk===1?'LinkedIn kick-off post: we are starting a 20-week robotics plan':'LinkedIn post: what we built last week (demo GIF + one lesson)');
  if(dow===5)plus.push('LinkedIn post: one thing we learned this week, in plain words');
  if(dow===4&&wk>=5)plus.push('Send 2 job applications (check the sponsor register first)');
  if((dow===1||dow===3)&&wk>=3)plus.push('NeetCode: 2 problems');
  if(t.kind==='day'&&!plus.length)plus.push('Write a 3-line note in notes/ and push your code');
  t.plus=plus.join(' \u00b7 ');return {...t,w,wk,p,d};
}
function day(i){const b=base(i),e=E['d-'+iso(b.d)]||{};return {...b,title:e.title||b.title,learn:e.learn||b.learn,do:e.do||b.do,extras:e.extras||[],edited:!!(e.title||e.learn||e.do),editBy:e._by}}
function weekData(n){
  const w=C.W[n-1],e=E['w-'+n]||{},hide=new Set(e.hide||[]),res=[];
  [['core',w.core],['reference',w.ref],['optional',w.opt]].forEach(([kind,ks])=>ks.forEach(k=>!hide.has(k)&&res.push({k,kind,n:C.R[k][0],u:C.R[k][1]})));
  (e.add||[]).forEach((r,j)=>res.push({k:'add'+j,kind:r.kind||'optional',n:r.n,u:r.u,by:r.by}));
  return {...w,res,project:e.project||w.sat[1],done:e.done||w.done};
}
const slug=(x,n=48)=>x.toLowerCase().replace(/\+\+/g,'pp').replace(/[^a-z0-9]+/g,'-').replace(/^-+|-+$/g,'').slice(0,n).replace(/-+$/,'');
const DOWS=['sun','mon','tue','wed','thu','fri','sat'];
function folderOf(i){const b=base(i),w=b.w;const t=b.kind==='sun'?'Weekly review and scorecard':b.title;return `weeks/w${String(w.n).padStart(2,'0')}-${slug(w.t)}/d${b.p+1}-${DOWS[b.d.getDay()]}-${slug(t,40)}`}
const items=t=>{const a=[['learn','Learn',t.learn],['do','Do',t.do]];if(t.plus)a.push(['plus','Plus',t.plus]);t.extras.forEach(x=>a.push(['x-'+x.id,'Added by '+(x.by||'someone'),x.text]));return a};
const tk=(m,i,k)=>T[m+'|'+iso(dateOf(i))+'|'+k];
const dayDone=(m,i)=>items(day(i)).every(([k])=>tk(m,i,k));
const streakOf=m=>{let s=0,j=todayIdx();if(!dayDone(m,j))j--;for(;j>=0&&dayDone(m,j);j--)s++;return s};
const weekPct=(m,wk)=>{let n=0,c=0;for(let j=(wk-1)*7;j<wk*7;j++)items(day(j)).forEach(([k])=>{n++;if(tk(m,j,k))c++});return n?Math.round(c/n*100):0};

/* ---- render ---- */
function opt(label,a,b,mins){const names=[['l','Learn'],['d','Do'],['p','Plus']];return `<div class="opt"><h3>${label}</h3><div class="t">${a}${b?'\u2013'+b:''}</div><div class="bar">${mins.map((m,j)=>m?`<div class="${names[j][0]}" style="flex:${m}">${names[j][1]} ${m>=60?(m/60)+'h':m+'m'}</div>`:'').join('')}</div></div>`}
function render(){
  if(!ME)return;
  const t=day(idx),d=t.d,isT=iso(d)===iso(new Date()),dk=iso(d);
  $('kick').innerHTML=`<b>${isT?'Today':esc(DL[d.getDay()])}</b> \u00b7 ${DL[d.getDay()]} ${d.getDate()} ${ML[d.getMonth()]} \u00b7 Week ${t.wk} of ${C.W.length} \u00b7 Day ${idx+1} of ${NDAYS} \u00b7 ${esc(t.w.phase)}<span class="streak">\u00b7 your streak <b>${streakOf(ME.id)}</b> days</span>`;
  $('title').textContent=t.title;
  $('sub').innerHTML=`Week ${t.wk}: ${esc(t.w.t)} \u00b7 <i>${esc(t.w.fun)}</i>${t.edited?` \u00b7 edited by ${esc(t.editBy||'someone')}`:''}`;
  const n=NOTES[dk];$('note').hidden=!n;$('note').textContent=n||'';
  $('hrs').innerHTML=`Clock <span>${t.hrs} ${t.hrs===1?'hour':'hours'}</span> today, morning or night`;
  $('clock').innerHTML=t.kind==='sat'?opt('Day option','10:00','15:00',[60,210,30])+opt('Night option','20:00','01:00',[60,210,30]):t.kind==='sun'?opt('Any time','1 hour','',[20,40,0]):opt('Morning option','09:30','12:30',[60,90,30])+opt('Night option','22:00','01:00',[60,90,30]);
  const wd=weekData(t.wk),core=wd.res.filter(r=>r.kind==='core'&&safeUrl(r.u));
  $('items').innerHTML=items(t).map(([k,l,x])=>{const mine=tk(ME.id,idx,k);
    const chips=k==='learn'?`<div class="chips">${core.map(r=>`<a class="chip core" href="${esc(r.u)}" target="_blank" rel="noopener">\u2605 ${esc(r.n)}</a>`).join('')}${wd.paper&&t.p===1?`<a class="chip" ${safeUrl(wd.paper[1])?`href="${esc(wd.paper[1])}" target="_blank" rel="noopener"`:''}>Paper: ${esc(wd.paper[0])}</a>`:''}</div>`:'';
    const who=MEM.map(m=>{const v=tk(m.id,idx,k);return v?`<span class="av">${esc(m.name)} \u00b7 ${esc(when(v.at))}${safeUrl(v.proof)?` \u00b7 <a href="${esc(v.proof)}" target="_blank" rel="noopener">proof</a>`:''}</span>`:''}).join('');
    const proof=mine&&k==='do'&&!mine.proof?`<div class="proof"><input id="pf" placeholder="Paste proof: commit, repo or video link"><button data-proof="${esc(k)}">Save</button></div>`:'';
    return `<div class="item${mine?' done':''}"><input type="checkbox" data-k="${esc(k)}" ${mine?'checked':''} aria-label="${esc(l)} done"><div><div class="k">${esc(l)}</div><div class="x">${esc(x)}</div>${chips}${who?`<div class="who-done">${who}</div>`:''}${proof}</div></div>`}).join('')
   +(t.kind==='sun'?scoreForm(t.wk):'');
  const rl=$('repo-link');if(/^https:\/\/github\.com\//.test(REPO)){rl.hidden=false;rl.href=REPO.replace(/\/$/,'')+'/tree/main/'+folderOf(idx);rl.textContent='Open this day\u2019s folder in the repo \u2192'}else rl.hidden=true;
  renderEditor();
  const ws=(t.wk-1)*7;
  $('strip').innerHTML=Array.from({length:7},(_,j)=>{const x=dateOf(ws+j);return `<button data-i="${ws+j}" ${ws+j===idx?'aria-current="date"':''}>${DN[x.getDay()]}<b>${x.getDate()}</b><i class="${dayDone(ME.id,ws+j)?'f':''}"></i></button>`}).join('');
  $('wkinfo').innerHTML=`<div class="mute" style="font-size:14px">Week ${wd.n} \u00b7 ${esc(wd.phase)}</div><h2 style="margin-top:4px">${esc(wd.t)}</h2><div class="sub" style="margin-top:6px"><i>${esc(wd.fun)}</i></div>
   <p style="margin:12px 0 0">${esc(wd.why)}</p>
   <h3>Week project (Saturday)</h3><div>${esc(wd.project)}</div>
   <h3>Done when</h3><div style="font-weight:500">${esc(wd.done)}</div>
   <h3>You'll be able to</h3><div>${esc(wd.out)}</div>
   <h3>Spend, skim, skip</h3><div class="ss"><div class="s1"><b>Spend</b><span>${esc(wd.spend)}</span></div><div><b>Skim</b><span>${esc(wd.skim)}</span></div><div><b>Skip</b><span>${esc(wd.skip)}</span></div></div>
   <div class="tools"><button id="edit-week">Edit week project</button></div>`;
  $('wkres').innerHTML=`<h2>Resources</h2><p class="mute" style="margin:6px 0 0;font-size:14px">\u2605 Core: do these. Reference: read the named chapter when a task points to it. Optional: only if you're ahead.</p>
   <div class="res" style="margin-top:12px">${wd.res.map(r=>`<div class="r ${r.kind==='core'?'core':''}">${safeUrl(r.u)?`<a href="${esc(r.u)}" target="_blank" rel="noopener">${r.kind==='core'?'\u2605 ':''}${esc(r.n)}</a>`:`<span>${esc(r.n)}</span>`}<span class="tag">${esc(r.kind)}${r.by?' \u00b7 '+esc(r.by):''} <button data-hide="${esc(r.k)}" aria-label="Remove ${esc(r.n)}">\u00d7</button></span></div>`).join('')}</div>
   ${wd.paper?`<h3>Paper of the week (Wednesday)</h3><div>${safeUrl(wd.paper[1])?`<a href="${esc(wd.paper[1])}" target="_blank" rel="noopener">${esc(wd.paper[0])}</a>`:esc(wd.paper[0])+' <span class="mute">(search Google Scholar)</span>'}</div>`:'<h3>Paper of the week</h3><div class="mute">Papers start in Week 6, once you can read code and maths fluently.</div>'}
   <div class="tools"><button id="add-res">Add a resource</button>${(E['w-'+wd.n]||{}).hide?.length?'<button id="reset-res">Restore removed</button>':''}</div>`;
  renderPeople();
  const nm=Object.fromEntries(MEM.map(m=>[m.id,m.name]));
  const feed=Object.values(T).sort((a,b)=>b.at-a.at).slice(0,12);
  $('feed').innerHTML=feed.length?feed.map(f=>{const i=idxOf(f.day),it=i>=0&&i<NDAYS?items(day(i)).find(x=>x[0]===f.item):null;return `<div><b>${esc(nm[f.member]||'Someone')}</b> ticked ${esc(it?it[1]:f.item)}: ${esc(i>=0&&i<NDAYS?day(i).title:f.day)} <span>${esc(ago(f.at))}</span></div>`}).join(''):'<div class="mute">No ticks yet. First one sets the pace.</div>';
  $('scores').innerHTML=`<div class="mute" style="font-size:14px">Week ${t.wk}</div>`+(MEM.map(m=>{const s=SC[m.id+'|'+t.wk];return s?`<div style="margin-top:8px"><b>${esc(m.name)}</b>: shipped ${esc(s.shipped)} \u00b7 paper note ${esc(s.paper)} \u00b7 ${esc(s.posts)} posts \u00b7 ${esc(s.apps)} applications \u00b7 ${esc(s.hours)} h${s.blocker?` \u00b7 blocker: ${esc(s.blocker)}`:''}</div>`:`<div style="margin-top:8px" class="mute">${esc(m.name)}: not filled in yet</div>`}).join(''));
  renderTimeline(t.wk);
}
const lvl=(m,i)=>{const it=items(day(i));const c=it.filter(([k])=>tk(m,i,k)).length;return c===0?0:c===it.length?4:Math.max(1,Math.min(3,Math.round(c/it.length*4)))};
function longest(m){let best=0,cur=0;for(let j=0;j<=todayIdx();j++){if(dayDone(m,j)){cur++;best=Math.max(best,cur)}else cur=0}return best}
function renderPeople(){
  const ti=todayIdx(),rows=['Tue','Wed','Thu','Fri','Sat','Sun','Mon'];
  $('people').innerHTML=MEM.slice().sort((a,b)=>(b.id===ME.id)-(a.id===ME.id)).map(m=>{
    let done=0,hrs=0,items_=0,ticked=0;
    for(let j=0;j<NDAYS;j++){const d=day(j),it=items(d),c=it.filter(([k])=>tk(m.id,j,k)).length;items_+=it.length;ticked+=c;if(c===it.length)done++;hrs+=d.hrs*c/it.length}
    let g='<span></span>'+Array.from({length:20},(_,w)=>`<span class="cl">${(w+1)%5===0||w===0?w+1:''}</span>`).join('');
    for(let r=0;r<7;r++){g+=`<span class="rl">${r%2===0?rows[r]:''}</span>`;for(let w=0;w<20;w++){const j=w*7+r,l=lvl(m.id,j),dd=dateOf(j);g+=`<i class="l${l}${j>ti?' fu':''}${j===ti?' td':''}" title="${esc(dd.getDate()+' '+MN[dd.getMonth()]+': '+day(j).title)}"></i>`}}
    return `<div class="pc"><h3>${esc(m.name)}${m.id===ME.id?' (you)':''}</h3><div class="stats"><div><b class="a">${streakOf(m.id)}</b><span>day streak</span></div><div><b>${longest(m.id)}</b><span>longest streak</span></div><div><b>${done}</b><span>days complete</span></div><div><b>${Math.round(hrs)}</b><span>hours clocked</span></div><div><b>${items_?Math.round(ticked/items_*100):0}%</b><span>of the plan</span></div></div><div class="hm" role="img" aria-label="${esc(m.name)}'s daily progress heatmap">${g}</div><div class="hml">Less <i class="l0" style="background:var(--bg);border:1px solid var(--line)"></i><i style="background:var(--soft)"></i><i style="background:var(--mid)"></i><i style="background:#ff7a3d"></i><i style="background:var(--acc)"></i> More</div></div>`}).join('');
}
function renderTimeline(curWk){
  const w0=selW||curWk,ti=todayIdx(),tw=Math.floor(ti/7)+1;
  const ph=[];C.W.forEach(w=>{const l=ph[ph.length-1];if(l&&l.p===w.phase)l.n++;else ph.push({p:w.phase,n:1})});
  $('phs').innerHTML=ph.map(x=>`<div style="grid-column:span ${x.n}" title="${esc(x.p)}">${esc(x.p)}</div>`).join('');
  $('wks').innerHTML=C.W.map(w=>`<button data-tw="${w.n}" class="${w.n===w0?'sel':''} ${w.n===tw?'now':''}" title="${esc(w.t)}" aria-label="Week ${w.n}: ${esc(w.t)}"><span>W${w.n}</span><b>${esc(w.short||w.t)}</b><span class="f"><i style="width:${weekPct(ME.id,w.n)}%"></i></span></button>`).join('');
  const W=C.W[w0-1];
  $('wdays').innerHTML=`<div class="mute" style="font-size:14px">Week ${w0} · ${esc(W.t)} · <i>${esc(W.fun)}</i></div>`+Array.from({length:7},(_,p)=>{const j=(w0-1)*7+p,d=day(j);return `<button data-i="${j}" class="${j===idx?'cur':''}"><span class="dt">${DN[d.d.getDay()]} ${d.d.getDate()} ${MN[d.d.getMonth()]}${j===ti?' · today':''}</span><span>${esc(d.title)}</span><span class="dots">${MEM.map(m=>{const l=lvl(m.id,j);return `<i class="${l===4?'y':l?'h':''}" title="${esc(m.name)}: ${l===4?'done':l?'started':'not yet'}"></i>`}).join('')}</span></button>`}).join('');
}
function scoreForm(wk){const s=SC[ME.id+'|'+wk]||{};const yn=(id,v)=>`<select id="${id}"><option ${v==='yes'?'selected':''}>yes</option><option ${v==='no'?'selected':''}>no</option></select>`;
  return `<form class="ed" id="f-score"><b>Your week ${wk} scorecard</b><div class="score"><label>Shipped the week's Done?${yn('s-ship',s.shipped)}</label><label>Paper or reading note?${yn('s-paper',s.paper)}</label><label>LinkedIn posts<input id="s-posts" type="number" min="0" max="9" value="${esc(s.posts??'')}"></label><label>Applications sent<input id="s-apps" type="number" min="0" value="${esc(s.apps??'')}"></label><label>Hours clocked<input id="s-hours" type="number" min="0" value="${esc(s.hours??'')}"></label></div><label for="s-block">One thing that went wrong or slowed you down</label><input id="s-block" value="${esc(s.blocker||'')}"><div class="tools"><button class="primary" type="submit">Save scorecard</button></div></form>`}
function skills(){
  const N=C.W.length,x=w=>((w-1)/N*100);
  $('skills').innerHTML=C.S.map(([n,a,b,c])=>`<div class="lab">${esc(n)}</div><div class="track"><span class="s-l" style="left:${x(a)}%;width:${x(b)-x(a)+100/N}%"></span><span class="s-w" style="left:${x(b)+100/N}%;width:${Math.max(x(c)-x(b)-100/N,0)}%"></span><span class="s-j" style="left:${x(c)}%;width:${100-x(c)}%"></span>${C.M.map(m=>`<span class="mk" style="left:${x(m[0]+1)}%"></span>`).join('')}</div>`).join('')+`<div></div><div class="axis">${[1,5,10,15,20].map(w=>`<span style="left:${x(w)+50/N}%">W${w}</span>`).join('')}</div>`;
  $('ms').innerHTML=C.M.map(m=>`<div><b>W${m[0]}</b><span>${esc(m[1])}</span></div>`).join('');
}
function renderEditor(){
  const el=$('editor');if(!editing){el.innerHTML='';return}
  const t=day(idx);
  if(editing==='day')el.innerHTML=`<form class="ed" id="f-day"><label for="e-title">Task title</label><input id="e-title" value="${esc(t.title)}"><label for="e-learn">Learn (resource and section)</label><textarea id="e-learn">${esc(t.learn)}</textarea><label for="e-do">Do</label><textarea id="e-do">${esc(t.do)}</textarea><div class="tools"><button class="primary" type="submit">Save for everyone</button><button type="button" id="e-reset">Reset to original</button><button type="button" id="e-cancel">Cancel</button></div></form>`;
  if(editing==='task')el.innerHTML=`<form class="ed" id="f-task"><label for="e-task">New task for ${esc(DL[t.d.getDay()])} ${t.d.getDate()} ${MN[t.d.getMonth()]}</label><input id="e-task" placeholder="e.g. Robot Academy lesson on quaternions"><div class="tools"><button class="primary" type="submit">Add</button><button type="button" id="e-cancel">Close</button></div>${t.extras.map(x=>`<div style="display:flex;gap:8px;align-items:center"><span style="flex:1">${esc(x.text)}</span><button type="button" data-rmx="${esc(x.id)}">Remove</button></div>`).join('')}</form>`;
  if(editing==='res')el.innerHTML=`<form class="ed" id="f-res"><label for="r-n">Resource name</label><input id="r-n" placeholder="e.g. The Construct: ROS 2 basics"><label for="r-u">Link (https://)</label><input id="r-u" type="url" placeholder="https://"><label for="r-k">Type</label><select id="r-k"><option value="core">Core</option><option value="reference">Reference</option><option value="optional" selected>Optional</option></select><div class="tools"><button class="primary" type="submit">Add to week ${t.wk}</button><button type="button" id="e-cancel">Cancel</button></div></form>`;
  if(editing==='week'){const wd=weekData(t.wk);el.innerHTML=`<form class="ed" id="f-week"><label for="w-p">Week ${t.wk} project</label><textarea id="w-p">${esc(wd.project)}</textarea><label for="w-d">Done when</label><input id="w-d" value="${esc(wd.done)}"><div class="tools"><button class="primary" type="submit">Save</button><button type="button" id="w-reset">Reset to original</button><button type="button" id="e-cancel">Cancel</button></div></form>`}
  el.scrollIntoView({block:'nearest'});
}
async function put(kind,body,local){try{local&&local();render();await api(kind,body)}catch(e){$('sync').textContent='Not saved';$('sync').className='pill'}pull()}
const putEdit=(id,data)=>put('edit',{id,data},()=>{if(data==null)delete E[id];else E[id]={...data,_by:ME.name}});

/* ---- calendar + backup ---- */
function ics(){
  const e=s=>String(s).replace(/\\/g,'\\\\').replace(/;/g,'\\;').replace(/,/g,'\\,').replace(/\n/g,'\\n');
  const f=l=>{let o=[],s=l;while(s.length>70){o.push(s.slice(0,70));s=s.slice(70)}o.push(s);return o.join('\r\n ')};
  const L=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Get Cracked Robotics//EN','X-WR-CALNAME:Get Cracked Robotics','BEGIN:VTIMEZONE','TZID:Europe/London','BEGIN:DAYLIGHT','TZOFFSETFROM:+0000','TZOFFSETTO:+0100','DTSTART:19700329T010000','RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU','END:DAYLIGHT','BEGIN:STANDARD','TZOFFSETFROM:+0100','TZOFFSETTO:+0000','DTSTART:19701025T020000','RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU','END:STANDARD','END:VTIMEZONE'];
  for(let i=0;i<NDAYS;i++){const t=day(i),y=iso(t.d).replace(/-/g,'');
    const w=t.kind==='sat'?'Day 10:00-15:00 or night 20:00-01:00':t.kind==='sun'?'Any time, 1 hour':'Morning 09:30-12:30 or night 22:00-01:00';
    const desc=`Clock ${t.hrs} h. ${w}\n\nLearn: ${t.learn}\nDo: ${t.do}${t.plus?'\nPlus: '+t.plus:''}\n\nWeek ${t.wk}: ${t.w.t}\n${location.origin}`;
    [['0915','0930','am'],['2145','2200','pm']].forEach(([a,b,s])=>L.push('BEGIN:VEVENT',`UID:${y}-${s}@getcrackedrobotics`,'DTSTAMP:20261215T120000Z',`DTSTART;TZID=Europe/London:${y}T${a}00`,`DTEND;TZID=Europe/London:${y}T${b}00`,f('SUMMARY:'+e(`GCR W${t.wk}: ${t.title} (${t.hrs}h)`)),f('DESCRIPTION:'+e(desc)),'BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:Get Cracked Robotics','TRIGGER:PT0M','END:VALARM','END:VEVENT'))}
  L.push('END:VCALENDAR');return L.join('\r\n')+'\r\n';
}
function save(name,data,type){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([data],{type}));a.download=name;document.body.appendChild(a);a.click();a.remove()}

/* ---- events ---- */
document.addEventListener('click',ev=>{
  const b=ev.target.closest('button');if(!b)return;const t=day(idx),dk='d-'+iso(t.d),wk='w-'+t.wk;
  if(b.id==='prev'&&idx>0){idx--;editing=null;render()}
  else if(b.id==='next'&&idx<NDAYS-1){idx++;editing=null;render()}
  else if(b.id==='today'){idx=todayIdx();editing=null;render()}
  else if(b.dataset.tw){selW=+b.dataset.tw;renderTimeline(day(idx).wk)}
  else if(b.dataset.i){idx=+b.dataset.i;selW=null;editing=null;render();if(b.closest('#wdays'))scrollTo({top:0})}
  else if(b.id==='save-repo'){const v=$('repo-url').value.trim();if(v&&!/^https:\/\/github\.com\//.test(v)){$('repo-url').value='';$('repo-url').placeholder='Must start with https://github.com/';return}put('meta',{repo:v},()=>{REPO=v})}
  else if(b.id==='leave'){if(b.dataset.c){ls.set('gcr-token','');location.reload()}else{b.dataset.c=1;b.textContent='Tap again to sign out'}}
  else if(b.id==='edit-day'){editing='day';renderEditor()}
  else if(b.id==='add-task'){editing='task';renderEditor()}
  else if(b.id==='add-res'){editing='res';renderEditor()}
  else if(b.id==='edit-week'){editing='week';renderEditor()}
  else if(b.id==='e-cancel'){editing=null;renderEditor()}
  else if(b.id==='e-reset'){const o={...(E[dk]||{})};delete o.title;delete o.learn;delete o.do;delete o._by;delete o._at;putEdit(dk,o.extras?.length?o:null);editing=null}
  else if(b.id==='w-reset'){const o={...(E[wk]||{})};delete o.project;delete o.done;delete o._by;delete o._at;putEdit(wk,Object.keys(o).length?o:null);editing=null}
  else if(b.dataset.rmx){const o={...(E[dk]||{})};o.extras=(o.extras||[]).filter(x=>x.id!==b.dataset.rmx);putEdit(dk,o)}
  else if(b.dataset.hide){const o={...(E[wk]||{})},k=b.dataset.hide;if(k.startsWith('add')){const j=+k.slice(3);o.add=(o.add||[]).filter((_,q)=>q!==j)}else o.hide=[...new Set([...(o.hide||[]),k])];putEdit(wk,o)}
  else if(b.id==='reset-res'){const o={...(E[wk]||{})};delete o.hide;putEdit(wk,o)}
  else if(b.dataset.proof){const v=$('pf').value.trim();if(!safeUrl(v)){$('pf').value='';$('pf').placeholder='Needs a link starting https://';return}put('tick',{day:iso(t.d),item:b.dataset.proof,done:true,proof:v},()=>{const r=T[ME.id+'|'+iso(t.d)+'|'+b.dataset.proof];if(r)r.proof=v})}
  else if(b.id==='invite'){const link=location.origin+'/#invite='+INV;navigator.clipboard?.writeText(link).then(()=>{b.textContent='Link copied'},()=>{b.textContent=link});setTimeout(()=>b.textContent='Invite',4000)}
  else if(b.id==='cp'){navigator.clipboard?.writeText(ics()).then(()=>$('msg').textContent='Copied: paste into a file ending .ics',()=>$('msg').textContent='Copy blocked by the browser')}
  else if(b.id==='dl'){save('Get Cracked Robotics.ics',ics(),'text/calendar');$('msg').textContent='Downloading…'}
  else if(b.id==='backup'){save('get-cracked-robotics-backup.json',JSON.stringify({members:MEM,ticks:Object.values(T),edits:E,scores:SC},null,1),'application/json')}
});
document.addEventListener('submit',async ev=>{ev.preventDefault();const f=ev.target,t=day(idx),dk='d-'+iso(t.d),wk='w-'+t.wk,by=ME?.name;
  if(f.id==='f-join'){const name=$('j-name').value.trim(),code=$('j-code').value.trim();try{const r=await api('join',{name,code});token=r.token;ls.set('gcr-token',token);$('join').hidden=true;history.replaceState(null,'',location.pathname);pull()}catch(e){$('j-msg').textContent=e.message}return}
  if(f.id==='f-day'){const o={...(E[dk]||{}),title:$('e-title').value.trim(),learn:$('e-learn').value.trim(),do:$('e-do').value.trim()};delete o._by;delete o._at;editing=null;putEdit(dk,o)}
  if(f.id==='f-task'){const v=$('e-task').value.trim();if(!v)return;const o={...(E[dk]||{})};delete o._by;delete o._at;o.extras=[...(o.extras||[]),{id:Date.now().toString(36),text:v,by}];putEdit(dk,o)}
  if(f.id==='f-res'){const n=$('r-n').value.trim(),u=$('r-u').value.trim();if(!n)return;const o={...(E[wk]||{})};delete o._by;delete o._at;o.add=[...(o.add||[]),{n,u:safeUrl(u),kind:$('r-k').value,by}];editing=null;putEdit(wk,o)}
  if(f.id==='f-week'){const o={...(E[wk]||{}),project:$('w-p').value.trim(),done:$('w-d').value.trim()};delete o._by;delete o._at;editing=null;putEdit(wk,o)}
  if(f.id==='f-score'){const data={shipped:$('s-ship').value,paper:$('s-paper').value,posts:$('s-posts').value,apps:$('s-apps').value,hours:$('s-hours').value,blocker:$('s-block').value.trim()};put('score',{week:t.wk,data},()=>{SC[ME.id+'|'+t.wk]=data})}
});
document.addEventListener('change',ev=>{const c=ev.target;
  if(c.id==='name'&&ME){const v=c.value.trim();if(v)put('rename',{name:v},()=>{ME.name=v;const m=MEM.find(x=>x.id===ME.id);if(m)m.name=v})}
  if(c.dataset.k){const d=iso(dateOf(idx)),k=c.dataset.k;put('tick',{day:d,item:k,done:c.checked},()=>{const key=ME.id+'|'+d+'|'+k;if(c.checked)T[key]={member:ME.id,day:d,item:k,at:Date.now()};else delete T[key]})}
});
document.addEventListener('keydown',ev=>{if(ev.target.closest('input,textarea,select'))return;if(ev.key==='ArrowLeft'&&idx>0){idx--;render()}if(ev.key==='ArrowRight'&&idx<NDAYS-1){idx++;render()}});
$('syncinfo').textContent='Everything you tick, edit or score is saved in the shared database. Everyone sees everyone\u2019s progress. Use Invite to add people; add the GitHub repo link so each day links to its folder.';
skills();
if(token){pull()}else showJoin();
addEventListener('hashchange',()=>{const m=location.hash.match(/invite=([a-f0-9]+)/);if(m&&$('j-code'))$('j-code').value=m[1]});
setInterval(()=>{if(token&&!document.hidden&&!editing)pull()},15000);
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&token)pull()});
}
