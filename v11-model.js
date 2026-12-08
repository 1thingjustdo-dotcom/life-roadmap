
function installModel(M){
  M.editExecution=(d,eid,text)=>{
    const e=d.executions.find(x=>x.id===eid);
    text=text.trim();
    if(!e||!text)throw Error('할 일 내용을 입력하세요.');
    const t=M.task(d,e.taskId);
    if(t.title===text)return;
    if(d.executions.some(x=>x.taskId===t.id&&x.id!==eid)){
      const next=M.addTask(d,t.category,text);next.archivedAt=t.archivedAt;e.taskId=next.id;
    }else t.title=text;
  };
  const encode=s=>{const v=s.replace(/\\/g,'\\\\').replace(/\n/g,'\\n').replace(/\r/g,'\\r');return v.startsWith('#')?'\\'+v:v};
  const decode=s=>s.replace(/^\\#/,'#').replace(/\\([\\nr])/g,(_,c)=>c==='n'?'\n':c==='r'?'\r':'\\');
  M.cellText=(d,date,c)=>[
    ...M.list(d,date).filter(e=>M.task(d,e.taskId)?.category===c).map(e=>encode(M.task(d,e.taskId).title)),
    ...(d.notes[date]?.[c]?d.notes[date][c].split(/\r?\n/).map(x=>'# '+x):[])
  ].join('\n');
  M.planCell=(d,date,c,text)=>{
    const old=M.list(d,date).filter(e=>M.task(d,e.taskId)?.category===c),titles=[],notes=[];
    for(const line of text.split(/\r?\n/)){
      if(line==='#'||line.startsWith('# ')){notes.push(line==='#'?'':line.slice(2));continue}
      if(line.trim())titles.push(decode(line.trim()));
    }
    const used=new Set();
    const matches=titles.map(t=>{const e=old.find(x=>!used.has(x.id)&&M.task(d,x.taskId).title===t);if(e)used.add(e.id);return {title:t,e}});
    for(const m of matches){if(m.e)continue;const e=old.find(x=>!used.has(x.id));if(e){m.e=e;used.add(e.id)}}
    return {matches,removed:old.filter(e=>!used.has(e.id)),notes:notes.join('\n')};
  };
  M.applyCell=(d,date,c,p)=>{
    for(const m of p.matches){if(m.e)M.editExecution(d,m.e.id,m.title);else M.assign(d,M.addTask(d,c,m.title).id,date)}
    d.executions=d.executions.filter(e=>!p.removed.some(x=>x.id===e.id));
    M.note(d,date,c,p.notes);
  };
  M.removeBank=(d,tid)=>{
    const t=M.task(d,tid);if(!t)throw Error('이미 삭제된 할 일입니다.');
    const previous=t.archivedAt,index=d.tasks.indexOf(t);
    if(d.executions.some(e=>e.taskId===tid))t.archivedAt=new Date().toISOString();else d.tasks.splice(index,1);
    return ()=>{const current=M.task(d,tid);if(current)current.archivedAt=previous;else d.tasks.splice(Math.min(index,d.tasks.length),0,t)};
  };
  M.ensureRange=d=>{for(const k of ['recordPast','recordFuture'])if(![0,1,3,7,14,30,90].includes(d.settings[k]))d.settings[k]=3;if(d.settings.bankStatus==='archived')d.settings.bankStatus='waiting';return d};
}
