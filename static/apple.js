/* Native, interruptible critical springs. No timers lock out user input. */
(() => {
  'use strict';
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const mobile=matchMedia('(max-width: 620px)');
  const active=new Set();
  class Spring {
    constructor(value,render,response=.32,precision=.1){this.value=value;this.target=value;this.velocity=0;this.render=render;this.response=response;this.precision=precision;this.frame=0;this.done=null;}
    draw(){this.render(this.value);}
    stop(){if(this.frame)cancelAnimationFrame(this.frame);this.frame=0;active.delete(this);}
    set(value){this.stop();this.value=this.target=value;this.velocity=0;this.done=null;this.draw();}
    to(target,done=null){
      this.target=target;this.done=done;
      if(reduced.matches){this.set(target);if(done)done();return;}
      if(!this.frame){this.time=performance.now();active.add(this);this.frame=requestAnimationFrame(t=>this.tick(t));}
    }
    tick(time){
      const dt=Math.min((time-this.time)/1000,.05);this.time=time;
      const w=2*Math.PI/this.response,offset=this.value-this.target,c=this.velocity+w*offset,e=Math.exp(-w*dt);
      this.value=this.target+(offset+c*dt)*e;this.velocity=(this.velocity-w*c*dt)*e;this.draw();
      if(Math.abs(this.value-this.target)<this.precision&&Math.abs(this.velocity)<this.precision*12){
        const done=this.done;this.done=null;this.value=this.target;this.velocity=0;this.draw();this.frame=0;active.delete(this);if(done)done();
      }else this.frame=requestAnimationFrame(t=>this.tick(t));
    }
  }
  window.QAInterface={...(window.QAInterface||{}),Spring};
  reduced.addEventListener('change',()=>{if(reduced.matches)for(const spring of [...active]){const done=spring.done;spring.set(spring.target);if(done)done();}});

  // Native navigation and forms remain in charge; only the press surface is enhanced.
  const presses=new WeakMap();
  const pressFor=element=>{
    if(!presses.has(element))presses.set(element,new Spring(1,value=>{element.style.transform=Math.abs(value-1)<.0002?'':`scale(${value})`;},.18,.00015));
    return presses.get(element);
  };
  let pressed=null;
  document.addEventListener('pointerdown',event=>{
    const element=event.target.closest('button:not(:disabled),a.button');
    if(!element||element.classList.contains('sheet-grabber')||event.button!==0)return;
    pressed=element;pressFor(element).to(.97);
  },{passive:true});
  for(const type of ['pointerup','pointercancel'])document.addEventListener(type,()=>{if(pressed){pressFor(pressed).to(1);pressed=null;}},{passive:true});
  document.addEventListener('pointerout',event=>{if(pressed&&pressed.contains(event.target)&&!pressed.contains(event.relatedTarget))pressFor(pressed).to(1);},{passive:true});
  document.addEventListener('pointerover',event=>{if(pressed&&pressed.contains(event.target))pressFor(pressed).to(.97);},{passive:true});
  document.addEventListener('keydown',event=>{if(event.key===' '||event.key==='Enter'){const element=event.target.closest('button:not(:disabled),a.button');if(element&&!element.classList.contains('sheet-grabber'))pressFor(element).to(.97);}});
  document.addEventListener('keyup',event=>{const element=event.target.closest('button,a.button');if(element&&presses.has(element))pressFor(element).to(1);});
  window.addEventListener('blur',()=>{if(pressed){pressFor(pressed).to(1);pressed=null;}});

  const nav=document.querySelector('.app-navigation');
  if(nav){
    const indicator=nav.querySelector('.nav-selection'),links=[...nav.querySelectorAll('a')],selected=nav.querySelector('[aria-current=page]');
    if(indicator&&selected){
      let x=0,width=0;
      const draw=()=>{indicator.style.transform=`translate3d(${x}px,0,0)`;indicator.style.width=`${width}px`;indicator.style.opacity='1';};
      const xs=new Spring(0,value=>{x=value;draw();},.28,.1),ws=new Spring(0,value=>{width=value;draw();},.28,.1);
      const point=(link,instant=false)=>{const box=link.getBoundingClientRect(),parent=nav.getBoundingClientRect();xs[instant?'set':'to'](box.left-parent.left);ws[instant?'set':'to'](box.width);};
      point(selected,true);nav.classList.add('nav-ready');
      links.forEach(link=>{link.addEventListener('pointerenter',()=>point(link));link.addEventListener('focus',()=>point(link));});
      nav.addEventListener('pointerleave',()=>point(nav.contains(document.activeElement)&&document.activeElement.matches('a')?document.activeElement:selected));
      nav.addEventListener('focusout',()=>requestAnimationFrame(()=>{if(!nav.contains(document.activeElement))point(selected);}));
      if('ResizeObserver' in window)new ResizeObserver(()=>point(selected,true)).observe(nav);else addEventListener('resize',()=>point(selected,true));
    }
  }
  let scrolled=false;
  const scrollState=()=>{const next=scrollY>8;if(next!==scrolled){scrolled=next;document.documentElement.classList.toggle('is-scrolled',next);}};
  addEventListener('scroll',scrollState,{passive:true});scrollState();

  // A traditional server-rendered editor returns keyboard focus to its invoking control.
  document.addEventListener('click',event=>{
    const link=event.target.closest('a[href]');
    if(link&&new URL(link.href,location.href).origin===location.origin&&new URL(link.href).searchParams.has('action')){
      try{sessionStorage.setItem('qa.editorFocus',link.href);}catch{}
    }
  });
  if(!document.querySelector('dialog[data-editor-dialog]')){
    try{const href=sessionStorage.getItem('qa.editorFocus');if(href){sessionStorage.removeItem('qa.editorFocus');const source=[...document.querySelectorAll('a[href]')].find(link=>link.href===href);if(source)source.focus({preventScroll:true});}}catch{}
  }

  document.querySelectorAll('dialog[data-editor-dialog]').forEach(dialog=>{
    const cancel=dialog.querySelector('.dialog-heading a');
    if(!cancel)return;
    const grabber=document.createElement('button');grabber.type='button';grabber.className='sheet-grabber';grabber.setAttribute('aria-label','Close dialog');dialog.prepend(grabber);
    const y=new Spring(0,value=>{dialog.style.transform=Math.abs(value)<.05?'':`translate3d(0,${value}px,0)`;},.32,.12);
    if(!reduced.matches){y.set(mobile.matches?38:12);y.to(0);if(dialog.animate)dialog.animate([{opacity:0},{opacity:1}],{duration:150,easing:'ease-out'});}
    let dragging=false,origin=0,start=0,lastSamples=[],suppressClick=false;
    const navigate=()=>{location.assign(cancel.href);requestAnimationFrame(()=>{if(dialog.isConnected)y.to(0);});};
    const dismiss=()=>{
      if(dialog.querySelector('[data-dirty-form][data-dirty="true"]')){navigate();return;}
      y.to(mobile.matches?dialog.getBoundingClientRect().height+30:18,navigate);
    };
    cancel.addEventListener('click',event=>{if(event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;event.preventDefault();dismiss();});
    grabber.addEventListener('click',event=>{if(suppressClick){event.preventDefault();return;}dismiss();});
    grabber.addEventListener('pointerdown',event=>{
      if(!mobile.matches||event.button!==0)return;
      y.stop();y.done=null;origin=event.clientY;start=y.value;lastSamples=[{p:event.clientY,t:event.timeStamp}];dragging=false;suppressClick=false;
      grabber.setPointerCapture(event.pointerId);
    });
    grabber.addEventListener('pointermove',event=>{
      if(!grabber.hasPointerCapture(event.pointerId))return;
      const distance=event.clientY-origin;dragging=dragging||Math.abs(distance)>10;
      let value=start+distance;
      if(value<0)value=value*120/(120+Math.abs(value))*.45;
      y.value=value;y.target=value;y.velocity=0;y.draw();
      lastSamples.push({p:event.clientY,t:event.timeStamp});lastSamples=lastSamples.filter(s=>event.timeStamp-s.t<100);
    });
    const release=event=>{
      if(!grabber.hasPointerCapture(event.pointerId))return;
      grabber.releasePointerCapture(event.pointerId);
      if(!dragging){y.to(0);return;}
      suppressClick=true;setTimeout(()=>{suppressClick=false;},0);
      lastSamples.push({p:event.clientY,t:event.timeStamp});lastSamples=lastSamples.filter(s=>event.timeStamp-s.t<100);
      const first=lastSamples[0],last=lastSamples.at(-1),velocity=last.t>first.t?(last.p-first.p)/(last.t-first.t)*1000:0;
      y.velocity=velocity;
      const projected=y.value+(velocity/1000)*.998/(1-.998),height=dialog.getBoundingClientRect().height;
      if(event.type!=='pointercancel'&&y.value>12&&projected>Math.min(180,height*.4))dismiss();else y.to(0);
    };
    grabber.addEventListener('pointerup',release);grabber.addEventListener('pointercancel',release);
    dialog.addEventListener('click',event=>{if(event.target!==dialog)return;const r=dialog.getBoundingClientRect();if(event.clientX<r.left||event.clientX>r.right||event.clientY<r.top||event.clientY>r.bottom)dismiss();});
    dialog.addEventListener('pointerdown',event=>{if(y.done&&!grabber.contains(event.target)&&!cancel.contains(event.target))y.to(0);},{passive:true});
    mobile.addEventListener('change',()=>y.set(0));
  });
})();
