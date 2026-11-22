(()=>{'use strict';
 const draft=document.querySelector('[data-book-draft]'),label=document.querySelector('#id_label');if(draft&&label)label.addEventListener('input',()=>{draft.textContent=label.value||'New book';});
 const library=document.querySelector('[data-qa-library]');if(!library)return;
 const Spring=window.QAInterface?.Spring,reduced=matchMedia('(prefers-reduced-motion: reduce)');
 const slots=[...library.querySelectorAll('[data-book-slot]')],springs=new Map();let pending=null;
 for(const slot of slots){
  const state={x:0,open:slot.classList.contains('is-open')?1:0};
  if(Spring){state.position=new Spring(0,value=>{state.x=value;slot.style.transform=Math.abs(value)<.05?'':`translate3d(${value}px,0,0)`;},.42,.05);state.cover=new Spring(state.open,value=>slot.style.setProperty('--book-open',value),.46,.001);}
  springs.set(slot,state);
 }
 function centerBook(slot,instant=false){if(!slot)return;const shelf=library.querySelector('.qa-bookshelf'),saved=slot.style.transform;slot.style.transform='';const box=slot.getBoundingClientRect(),frame=shelf.getBoundingClientRect();slot.style.transform=saved;shelf.scrollTo({left:Math.max(0,shelf.scrollLeft+box.left-frame.left-(frame.width-box.width)/2),behavior:instant||reduced.matches?'instant':'smooth'});}
 requestAnimationFrame(()=>centerBook(library.querySelector('.qa-book-slot.is-open'),true));
 let resizeFrame=0;window.addEventListener('resize',()=>{cancelAnimationFrame(resizeFrame);resizeFrame=requestAnimationFrame(()=>centerBook(library.querySelector('.qa-book-slot.is-open'),true));});
 function select(year){
  const previous=new Map(slots.map(slot=>[slot,slot.getBoundingClientRect().left]));
  for(const slot of slots){slot.style.transform='';slot.classList.toggle('is-open',slot.dataset.bookSlot===year);const link=slot.querySelector('[data-book]');link.setAttribute('aria-expanded',String(slot.dataset.bookSlot===year));const url=new URL(location.href);url.searchParams.delete('take');url.searchParams.set('linac',library.dataset.linac);url.searchParams.delete('year');url.searchParams.delete('book');url.searchParams.set('book',slot.dataset.bookSlot);link.href=url.pathname+url.search;}
  for(const slot of slots){const state=springs.get(slot);if(!Spring)continue;state.position.value=previous.get(slot)-slot.getBoundingClientRect().left;state.position.draw();state.position.to(0);state.cover.draw();state.cover.to(slot.dataset.bookSlot===year?1:0);}
  centerBook(library.querySelector('.qa-book-slot.is-open'));
 }
 async function navigate(url,year,push=true){
  pending?.abort();const controller=new AbortController();pending=controller;
  select(year);library.setAttribute('aria-busy','true');const pages=library.querySelector('[data-book-pages]');pages.hidden=true;
  try{
   const response=await fetch(url,{signal:controller.signal,headers:{'X-Requested-With':'QA-Shelf'}});if(!response.ok)throw Error('Unable to load year');
   const doc=new DOMParser().parseFromString(await response.text(),'text/html'),next=doc.querySelector('[data-book-pages]');if(!next)throw Error('Session or access changed');
   if(controller.signal.aborted)return;
   const actual=doc.querySelector('.qa-book-slot.is-open')?.dataset.bookSlot||null;if(actual!==year)select(actual);
   pages.replaceWith(next);if(push)history.pushState({qaShelf:true},'',url);
   library.querySelector('[data-shelf-status]').textContent=actual?`${doc.querySelector('.qa-year-heading h3')?.textContent||'Book'} opened`:'Book closed';
   if(!reduced.matches&&next.animate)next.animate([{opacity:0,transform:'translateY(10px)'},{opacity:1,transform:'translateY(0)'}],{duration:180,easing:'ease-out'});
  }catch(error){if(error.name!=='AbortError')location.assign(url);}finally{if(pending===controller){library.removeAttribute('aria-busy');pending=null;}}
 }
 library.addEventListener('click',event=>{
  const book=event.target.closest('[data-book]'),more=event.target.closest('[data-shelf-more]'),close=event.target.closest('[data-book-close]');
  if((book||more||close)&&event.button===0&&!event.metaKey&&!event.ctrlKey&&!event.shiftKey&&!event.altKey){event.preventDefault();if(book&&book.getAttribute('aria-expanded')==='true')return;const url=new URL((book||more||close).href);navigate(url.pathname+url.search,url.searchParams.get('book'));return;}
  const leftTrigger=event.target.closest('.qa-book-left-trigger');if(leftTrigger){const left=leftTrigger.closest('.qa-book-left');left.classList.toggle('menu-open');leftTrigger.setAttribute('aria-expanded','true');return;}
  const bookMenu=event.target.closest('.qa-book-menu-trigger');if(bookMenu){const page=bookMenu.closest('.qa-book-right');page.classList.toggle('menu-open');bookMenu.setAttribute('aria-expanded',String(page.classList.contains('menu-open')));return;}
  const reveal=event.target.closest('[data-card-reveal]');if(reveal){const card=reveal.closest('[data-qa-card]');card.classList.remove('is-dismissed');card.classList.toggle('is-revealed');reveal.setAttribute('aria-expanded',String(card.classList.contains('is-revealed')));}
 });
 library.addEventListener('keydown',event=>{if(event.key==='Escape'){const card=event.target.closest('[data-qa-card]');if(card){card.classList.remove('is-revealed');card.querySelector('[data-card-reveal]').setAttribute('aria-expanded','false');card.querySelector('[data-card-reveal]').focus({preventScroll:true});card.classList.add('is-dismissed');card.querySelector('[data-card-reveal]').setAttribute('aria-expanded','false');}}});
 library.addEventListener('focusin',event=>{const left=event.target.closest('.qa-book-left');if(left)left.querySelector('.qa-book-left-trigger').setAttribute('aria-expanded','true');const right=event.target.closest('.qa-book-right');if(right)right.querySelector('.qa-book-menu-trigger').setAttribute('aria-expanded','true');const card=event.target.closest('[data-qa-card]');if(card)card.querySelector('[data-card-reveal]').setAttribute('aria-expanded','true');});
 library.addEventListener('focusout',event=>{const left=event.target.closest('.qa-book-left');if(left&&!left.contains(event.relatedTarget))left.querySelector('.qa-book-left-trigger').setAttribute('aria-expanded',String(left.matches(':hover')||left.classList.contains('menu-open')));const right=event.target.closest('.qa-book-right');if(right&&!right.contains(event.relatedTarget))right.querySelector('.qa-book-menu-trigger').setAttribute('aria-expanded',String(right.matches(':hover')||right.classList.contains('menu-open')));const card=event.target.closest('[data-qa-card]');if(card&&!card.contains(event.relatedTarget)){card.classList.remove('is-dismissed');card.querySelector('[data-card-reveal]').setAttribute('aria-expanded',String(card.matches(':hover')||card.classList.contains('is-revealed')));}});
 library.addEventListener('pointerenter',event=>{if(event.target.matches('[data-qa-card]')){event.target.classList.remove('is-dismissed');event.target.querySelector('[data-card-reveal]').setAttribute('aria-expanded','true');}},true);
 library.addEventListener('pointerleave',event=>{if(event.target.matches('[data-qa-card]'))event.target.querySelector('[data-card-reveal]').setAttribute('aria-expanded',String(event.target.contains(document.activeElement)||event.target.classList.contains('is-revealed')));},true);
 window.addEventListener('popstate',()=>{const url=new URL(location.href);if(url.searchParams.get('linac')!==library.dataset.linac){location.reload();return;}navigate(url.pathname+url.search,url.searchParams.get('book'),false);});
})();
