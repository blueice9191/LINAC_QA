(()=>{'use strict';
 const library=document.querySelector('[data-qa-library]');if(!library)return;
 const Spring=window.QAInterface?.Spring,reduced=matchMedia('(prefers-reduced-motion: reduce)');
 const slots=[...library.querySelectorAll('[data-year-slot]')],springs=new Map();let pending=null;
 for(const slot of slots){
  const state={x:0,open:slot.classList.contains('is-open')?1:0};
  if(Spring){state.position=new Spring(0,value=>{state.x=value;slot.style.transform=Math.abs(value)<.05?'':`translate3d(${value}px,0,0)`;},.42,.05);state.cover=new Spring(state.open,value=>slot.style.setProperty('--book-open',value),.46,.001);}
  springs.set(slot,state);
 }
 function select(year){
  const previous=new Map(slots.map(slot=>[slot,slot.getBoundingClientRect().left]));
  for(const slot of slots){slot.style.transform='';slot.classList.toggle('is-open',slot.dataset.yearSlot===year);const link=slot.querySelector('[data-year]');link.setAttribute('aria-expanded',String(slot.dataset.yearSlot===year));const url=new URL(location.href);url.searchParams.delete('take');url.searchParams.set('linac',library.dataset.linac);url.searchParams.delete('year');if(slot.dataset.yearSlot!==year)url.searchParams.set('year',slot.dataset.yearSlot);link.href=url.pathname+url.search;}
  for(const slot of slots){const state=springs.get(slot);if(!Spring)continue;state.position.value=previous.get(slot)-slot.getBoundingClientRect().left;state.position.draw();state.position.to(0);state.cover.to(slot.dataset.yearSlot===year?1:0);}
 }
 async function navigate(url,year,push=true){
  pending?.abort();const controller=new AbortController();pending=controller;
  select(year);library.setAttribute('aria-busy','true');const pages=library.querySelector('[data-year-pages]');pages.hidden=true;
  try{
   const response=await fetch(url,{signal:controller.signal,headers:{'X-Requested-With':'QA-Shelf'}});if(!response.ok)throw Error('Unable to load year');
   const doc=new DOMParser().parseFromString(await response.text(),'text/html'),next=doc.querySelector('[data-year-pages]');if(!next)throw Error('Session or access changed');
   if(controller.signal.aborted)return;
   pages.replaceWith(next);if(push)history.pushState({qaShelf:true},'',url);
   library.querySelector('[data-shelf-status]').textContent=year?`${year} QA collection opened`:'QA collection closed';
   if(!reduced.matches&&next.animate)next.animate([{opacity:0,transform:'translateY(10px)'},{opacity:1,transform:'translateY(0)'}],{duration:180,easing:'ease-out'});
  }catch(error){if(error.name!=='AbortError')location.assign(url);}finally{if(pending===controller){library.removeAttribute('aria-busy');pending=null;}}
 }
 library.addEventListener('click',event=>{
  const book=event.target.closest('[data-year]'),more=event.target.closest('[data-shelf-more]');
  if((book||more)&&event.button===0&&!event.metaKey&&!event.ctrlKey&&!event.shiftKey&&!event.altKey){event.preventDefault();const url=new URL((book||more).href);navigate(url.pathname+url.search,url.searchParams.get('year'));return;}
  const reveal=event.target.closest('[data-card-reveal]');if(reveal){const card=reveal.closest('[data-qa-card]');card.classList.remove('is-dismissed');card.classList.toggle('is-revealed');reveal.setAttribute('aria-expanded',String(card.classList.contains('is-revealed')));}
 });
 library.addEventListener('keydown',event=>{if(event.key==='Escape'){const card=event.target.closest('[data-qa-card]');if(card){card.classList.remove('is-revealed');card.querySelector('[data-card-reveal]').setAttribute('aria-expanded','false');card.querySelector('[data-card-reveal]').focus({preventScroll:true});card.classList.add('is-dismissed');card.querySelector('[data-card-reveal]').setAttribute('aria-expanded','false');}}});
 library.addEventListener('focusin',event=>{const card=event.target.closest('[data-qa-card]');if(card)card.querySelector('[data-card-reveal]').setAttribute('aria-expanded','true');});
 library.addEventListener('focusout',event=>{const card=event.target.closest('[data-qa-card]');if(card&&!card.contains(event.relatedTarget)){card.classList.remove('is-dismissed');card.querySelector('[data-card-reveal]').setAttribute('aria-expanded',String(card.matches(':hover')||card.classList.contains('is-revealed')));}});
 library.addEventListener('pointerenter',event=>{if(event.target.matches('[data-qa-card]')){event.target.classList.remove('is-dismissed');event.target.querySelector('[data-card-reveal]').setAttribute('aria-expanded','true');}},true);
 library.addEventListener('pointerleave',event=>{if(event.target.matches('[data-qa-card]'))event.target.querySelector('[data-card-reveal]').setAttribute('aria-expanded',String(event.target.contains(document.activeElement)||event.target.classList.contains('is-revealed')));},true);
 window.addEventListener('popstate',()=>{const url=new URL(location.href);if(url.searchParams.get('linac')!==library.dataset.linac){location.reload();return;}navigate(url.pathname+url.search,url.searchParams.get('year'),false);});
})();
