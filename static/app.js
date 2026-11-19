document.querySelectorAll('[data-print]').forEach(button=>button.addEventListener('click',()=>window.print()));
document.querySelectorAll('[data-editor-dialog]').forEach(dialog=>{
  if(typeof dialog.showModal==='function'){
    dialog.removeAttribute('open');
    dialog.showModal();
    dialog.addEventListener('cancel',event=>{
      event.preventDefault();
      dialog.querySelector('.dialog-heading a').click();
    });
  }
});
document.querySelectorAll('[data-dirty-form]').forEach(form=>{
  let dirty=false;
  form.addEventListener('input',event=>{dirty=true;event.target.classList.add('changed');});
  form.addEventListener('submit',()=>{dirty=false;});
  window.addEventListener('beforeunload',event=>{if(dirty){event.preventDefault();event.returnValue='';}});
});
document.querySelectorAll('[data-assignment-site]').forEach(group=>{
  const site=group.querySelector('[data-site-checkbox]');
  const linacs=[...group.querySelectorAll('[data-linac-checkbox]')];
  site.addEventListener('change',()=>{if(!site.checked)linacs.forEach(input=>{input.checked=false;});});
  linacs.forEach(input=>input.addEventListener('change',()=>{if(input.checked)site.checked=true;}));
});
document.querySelectorAll('[data-instrument-editor]').forEach(form=>{
  const kind=form.querySelector('[name=kind]');
  const update=()=>form.querySelectorAll('[data-instrument-kind]').forEach(group=>{
    const active=group.dataset.instrumentKind===kind.value;
    group.hidden=!active;
    group.querySelectorAll('input,select,textarea').forEach(field=>{field.disabled=!active;});
  });
  kind.addEventListener('change',update);update();
});
{
  const source=document.getElementById('instrument-selection-data');
  if(source){
    const metadata=JSON.parse(source.textContent);
    const chamber=document.querySelector('[data-instrument-choice=chamber]');
    const electrometer=document.querySelector('[data-instrument-choice=electrometer]');
    const range=document.querySelector('[data-electrometer-range]');
    const date=document.querySelector('[data-qa-date]');
    const warnings=document.querySelector('[data-calibration-warnings]');
    const status=(due,on)=>{
      if(!due)return ['unknown','Due date not recorded'];
      const [year,month,day]=due.split('-').map(Number);
      const prevMonth=month===1?12:month-1,prevYear=month===1?year-1:year;
      const monthDays=new Date(Date.UTC(prevYear,prevMonth,0)).getUTCDate();
      const start=prevYear+'-'+String(prevMonth).padStart(2,'0')+'-'+String(Math.min(day,monthDays)).padStart(2,'0');
      return on>due?['red','Past due']:on>=start?['yellow','Due within one month']:['normal','In date'];
    };
    const update=()=>{
      for(const option of range.options){
        const valid=!option.value||option.value.startsWith(electrometer.value+':');
        option.hidden=!valid;option.disabled=!valid;
      }
      if(range.selectedOptions[0]?.disabled)range.value='';
      warnings.replaceChildren();
      const on=date?.value?.slice(0,10);
      if(!on)return;
      for(const select of [chamber,electrometer]){
        const item=metadata[select.value];if(!item)continue;
        const [level,label]=status(item.due_date,on);
        const row=document.createElement('div');const badge=document.createElement('span');
        row.append(document.createTextNode(item.name+' — '));badge.className='calibration-status '+level;
        badge.textContent=label;row.append(badge,document.createTextNode(' · Due '+(item.due_date||'not recorded')));warnings.append(row);
      }
    };
    [chamber,electrometer,range,date].filter(Boolean).forEach(input=>input.addEventListener('change',update));update();
  }
}

{
  const controls=[...document.querySelectorAll('[data-review-cells]')];
  const cells=[...document.querySelectorAll('[data-source-cell]')];
  controls.forEach(button=>button.addEventListener('click',()=>{
    const addresses=new Set(button.dataset.reviewCells.split(' '));
    controls.forEach(control=>control.setAttribute('aria-pressed',String(control===button)));
    cells.forEach(cell=>cell.classList.toggle('mapping-highlight',addresses.has(cell.dataset.sourceCell)));
    const selected=document.getElementById('mapping-selected');
    selected.textContent=button.dataset.reviewLabel+' — '+button.dataset.reviewCells;
    const first=cells.find(cell=>addresses.has(cell.dataset.sourceCell));
    if(first)first.scrollIntoView({block:'nearest',inline:'nearest',behavior:'instant'});
  }));
}
