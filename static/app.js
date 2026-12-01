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
  form.addEventListener('input',event=>{dirty=true;form.dataset.dirty='true';event.target.classList.add('changed');});
  form.addEventListener('submit',()=>{dirty=false;form.dataset.dirty='false';});
  window.addEventListener('beforeunload',event=>{if(dirty){event.preventDefault();event.returnValue='';}});
});
document.querySelectorAll('[data-assignment-site]').forEach(group=>{
  const site=group.querySelector('[data-site-checkbox]');
  const linacs=[...group.querySelectorAll('[data-linac-checkbox]')];
  site.addEventListener('change',()=>{if(!site.checked)linacs.forEach(input=>{input.checked=false;});});
  linacs.forEach(input=>input.addEventListener('change',()=>{if(input.checked)site.checked=true;}));
});

document.querySelectorAll('[data-template-selection]').forEach(form=>{
  form.querySelectorAll('input[type=radio]').forEach(input=>input.addEventListener('change',()=>form.requestSubmit()));
});
document.querySelectorAll('[data-trend-report]').forEach(report=>{
 const dialog=report.querySelector('[data-print-options]'),choices=[...dialog.querySelectorAll('input[type=checkbox]')],print=dialog.querySelector('[data-confirm-print]');
 const update=()=>{const diagrams=choices.find(c=>c.name==='diagrams').checked,results=choices.find(c=>c.name==='results').checked;
 const missing=[...report.querySelectorAll('.trend-section')].filter(s=>!s.querySelector('.trend-chart')).length;
 dialog.querySelector('[data-print-warning]').textContent=diagrams&&!results?'Detailed tables are excluded. Pass/Fail-only sections have no diagram and will be omitted'+(missing?' ('+missing+' section(s)).':'.'):'';
 print.disabled=!choices.some(c=>c.checked);};
 report.querySelector('[data-print-report]').addEventListener('click',()=>{update();dialog.showModal();});choices.forEach(c=>c.addEventListener('change',update));
 print.addEventListener('click',()=>{choices.forEach(c=>report.dataset['print'+c.name[0].toUpperCase()+c.name.slice(1)]=String(c.checked));
 report.querySelectorAll('.trend-section').forEach(section=>{section.dataset.printEmpty=String(![...section.querySelectorAll('[data-print-part]')].some(part=>choices.some(c=>c.name===part.dataset.printPart&&c.checked)));});dialog.close();window.print();});
});

document.querySelectorAll('[data-refresh-runs]').forEach(button=>button.addEventListener('click',()=>{const form=button.closest('form');if(!form.reportValidity())return;const url=new URL(location.href);url.search='';for(const key of ['from_month','to_month'])url.searchParams.set(key,form.elements[key].value);if(form.elements.use_current_tracking){url.searchParams.set('tracking_mode',form.elements.use_current_tracking.checked?'current':'historical');if(form.elements.tracking_template.value)url.searchParams.set('tracking_template',form.elements.tracking_template.value);}location.assign(url.href);}));

document.querySelectorAll('[data-tracking-energy]').forEach(button=>button.addEventListener('click',()=>{const form=button.closest('form'),energy=button.dataset.trackingEnergy||form.querySelector('[data-tracking-energy-picker]').value;form.querySelectorAll('input[name="selected"]').forEach(input=>{if(!input.disabled&&input.dataset.energy===energy)input.checked=button.dataset.keep==='yes';});}));
