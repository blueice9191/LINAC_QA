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

document.querySelectorAll('[data-template-selection]').forEach(form=>{
  form.querySelectorAll('input[type=radio]').forEach(input=>input.addEventListener('change',()=>form.requestSubmit()));
});
document.querySelectorAll('[data-print-report]').forEach(button=>button.addEventListener('click',()=>window.print()));
