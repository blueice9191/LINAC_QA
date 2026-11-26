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
   if(input){input.value=result.path;input.dispatchEvent(new Event('input',{bubbles:true}));const token=form.querySelector('[name=folder_token]');if(token)token.value=result.token||'';status.textContent=token?'Folder selected. All subfolders will be processed.':'Folder selected. Save to update this linac.';}
   else{const list=form.querySelector('[data-dicom-folders]');if([...list.children].some(li=>li.dataset.path.toLowerCase()===result.path.toLowerCase())){status.textContent='This folder is already selected. No analysis has run.';return;}
    const li=document.createElement('li');li.dataset.path=result.path;const text=document.createElement('span');text.textContent=result.path;li.append(text);const remove=document.createElement('button');remove.type='button';remove.textContent='Remove';remove.addEventListener('click',()=>li.remove());li.append(' ',remove);list.append(li);status.textContent='Folder added to preview. No files read or results generated.';}
  }catch(error){status.textContent=error.message;}finally{button.disabled=false;}
 }));
 const analysisForm=document.querySelector('[data-dicom-analysis-form]');
 analysisForm?.addEventListener('submit',()=>{const button=analysisForm.querySelector('[data-analysis-submit]');button.disabled=true;button.textContent='Starting analysis…';});
 document.querySelectorAll('[data-pdf-open]').forEach(form=>form.addEventListener('submit',async event=>{
  event.preventDefault();try{const response=await fetch(form.action,{method:'POST',body:new FormData(form)});const result=await response.json();if(!response.ok)throw Error(result.error);form.querySelector('button').textContent='Opened PDF';}catch(error){alert(error.message);}
 }));
 const progress=document.querySelector('[data-analysis-progress]');
 if(progress){
  const message=progress.querySelector('[data-analysis-message]');
  async function poll(){
   try{const response=await fetch(progress.dataset.statusUrl);if(!response.ok)throw Error('Status unavailable. Refresh after signing in.');const data=await response.json();
    if(data.state==='running'){message.textContent=data.message;setTimeout(poll,2000);return;}
    if(data.state==='failed'){message.textContent=data.summary.error||'Analysis failed. Check the folder and try again.';return;}
    message.textContent=`${data.summary.computed} analyses computed. PDF saved beside the QA spreadsheet.`;
    const key='dicom-opened-'+progress.dataset.job;
    if(!sessionStorage.getItem(key)){sessionStorage.setItem(key,'1');const body=new FormData();body.append('csrfmiddlewaretoken',analysisForm.querySelector('[name=csrfmiddlewaretoken]').value);const opened=await fetch(data.open,{method:'POST',body});if(!opened.ok){const result=await opened.json();message.textContent+=' '+result.error;}}
    if(progress.dataset.state!=='complete'){progress.dataset.state='complete';location.reload();}
   }catch(error){message.textContent=error.message+' Use Refresh status to try again.';}
  }
  poll();
 }
})();
