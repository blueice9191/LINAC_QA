(()=>{'use strict';
 document.querySelectorAll('[data-folder-pick]').forEach(button=>button.addEventListener('click',async()=>{
  const form=button.closest('form');const status=form.querySelector('[data-folder-status]');button.disabled=true;status.textContent='Choose a folder in the Windows dialog on this computer.';
  try{
   const body=new FormData();body.append('csrfmiddlewaretoken',form.querySelector('[name=csrfmiddlewaretoken]').value);
   for(const key of ['run','machine','site'])if(button.dataset[key])body.append(key,button.dataset[key]);
   const response=await fetch('/dicom/folders/pick/',{method:'POST',body});
   if(!response.ok){let result;try{result=await response.json();}catch{}throw Error(result?.error||'Folder access is not available for this selection.');}
   const result=await response.json();if(!result.path){status.textContent='Folder selection cancelled.';return;}
   const input=form.querySelector('[data-dicom-location]');
   if(input){input.value=result.path;input.dispatchEvent(new Event('input',{bubbles:true}));status.textContent='Folder selected. Save to update this linac.';}
   else{const list=form.querySelector('[data-dicom-folders]');if([...list.children].some(li=>li.dataset.path.toLowerCase()===result.path.toLowerCase())){status.textContent='This folder is already selected. No analysis has run.';return;}
    const li=document.createElement('li');li.dataset.path=result.path;const text=document.createElement('span');text.textContent=result.path;li.append(text);const remove=document.createElement('button');remove.type='button';remove.textContent='Remove';remove.addEventListener('click',()=>li.remove());li.append(' ',remove);list.append(li);status.textContent='Folder added to preview. No files read or results generated.';}
  }catch(error){status.textContent=error.message;}finally{button.disabled=false;}
 }));
})();
