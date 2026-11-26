/* Scene2 trial: presentation only. Never changes authentication or background state. */
(() => {
  'use strict';
  const root=document.documentElement,boot=window.QALoginIntro;
  if(!boot || !root.classList.contains('login-intro-pending'))return;
  const stage=document.querySelector('[data-login-intro]'),panel=document.querySelector('[data-login-panel]'),video=document.querySelector('[data-intro-video]');
  if(!stage || !panel || !video){boot.failOpen();return;}
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  let finished=false,loadTimer,revealTimer;
  const remember=()=>{try{sessionStorage.setItem('qa-login-intro-scene2','1');}catch{}};
  const focusLogin=()=>{if(!panel.contains(document.activeElement))panel.querySelector('input:not([type=hidden]),[data-intro-return]')?.focus({preventScroll:true});};
  function finish(immediate=false){
    if(finished)return;finished=true;remember();clearTimeout(loadTimer);video.pause();
    if(immediate){clearTimeout(boot.watchdog);boot.failOpen();focusLogin();return;}
    root.classList.add('login-intro-revealing');root.dataset.loginIntroState='revealing';
    // Outgoing image fades first; sign-in becomes interactive as its own reveal starts.
    setTimeout(()=>{panel.inert=false;focusLogin();},520);
    revealTimer=setTimeout(()=>{clearTimeout(boot.watchdog);boot.failOpen();},1150);
  }
  stage.hidden=false;panel.inert=true;
  stage.querySelector('[data-intro-skip]').addEventListener('click',()=>finish(true));
  const escape=event=>{if(event.key==='Escape')finish(true);};document.addEventListener('keydown',escape);
  reduced.addEventListener('change',()=>{if(reduced.matches){clearTimeout(revealTimer);finished=false;finish(true);}});
  video.addEventListener('ended',()=>finish());
  video.addEventListener('error',()=>finish(true));
  video.addEventListener('playing',()=>{clearTimeout(loadTimer);root.classList.add('login-intro-playing');root.dataset.loginIntroState='playing';remember();},{once:true});
  video.addEventListener('loadeddata',async()=>{
    if(finished)return;
    try {
      // Some decoders can play VP9 but discard alpha. Probe a known transparent corner.
      const canvas=document.createElement('canvas');canvas.width=canvas.height=1;
      const ctx=canvas.getContext('2d');ctx.drawImage(video,0,0,1,1,0,0,1,1);
      if(ctx.getImageData(0,0,1,1).data[3]!==0){finish(true);return;}
      video.muted=true;await video.play();
    }catch{finish(true);}
  },{once:true});
  loadTimer=setTimeout(()=>finish(true),3200);
  const theme=root.dataset.theme;
  video.src=video.dataset[({charcoal:'srcCharcoal',silver:'srcSilver',creme:'srcCreme'})[theme]||'srcSilver'];video.load();
})();
