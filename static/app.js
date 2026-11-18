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
