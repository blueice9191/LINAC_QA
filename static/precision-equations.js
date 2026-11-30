(()=>{'use strict';
 const root=document.querySelector('.precision-background');if(!root)return;
 const sources=JSON.parse(root.querySelector('[data-equation-sources]')?.textContent||'{}');
 const layer=document.createElement('div');layer.className='precision-math';root.append(layer);
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');const active=new Map();let timer,suspended=false;
 function release(video){clearTimeout(video._watchdog);video.pause();video.removeAttribute('src');video.load();}
 function remove(node){const video=active.get(node);if(video)release(video);active.delete(node);node.remove();}
 function spawn(initial=false){
  if(reduced.matches||document.hidden||suspended||active.size>=(innerWidth<620?1:2))return;
  const keys=Object.keys(sources);if(!keys.length)return;
  const key=keys[Math.floor(Math.random()*keys.length)],theme=document.documentElement.dataset.theme||'charcoal';
  const asset=sources[key][theme]||sources[key].charcoal;
  const node=document.createElement('span');node.className='math-particle equation-particle';node.dataset.panel=key;
  const image=document.createElement('img');image.src=asset.poster;image.alt='';node.append(image);
  const video=document.createElement('video');video.muted=true;video.loop=true;video.playsInline=true;video.preload='auto';video.src=asset.video;node.append(video);active.set(node,video);
  const fallback=()=>{release(video);video.remove();};
  video.addEventListener('error',fallback,{once:true});video._watchdog=setTimeout(fallback,8000);
  video.addEventListener('loadeddata',async()=>{try{
   const canvas=document.createElement('canvas');canvas.width=canvas.height=1;const ctx=canvas.getContext('2d');ctx.drawImage(video,0,0,1,1,0,0,1,1);
   if(ctx.getImageData(0,0,1,1).data[3]!==0){fallback();return;}
   clearTimeout(video._watchdog);if(!document.hidden&&!suspended){await video.play();video.classList.add('ready');}
  }catch(_){fallback();}},{once:true});
  node.style.left=Math.random()<.5?'3%':(innerWidth<620?'20%':'66%');node.style.setProperty('--math-drift','-35px');node.style.setProperty('--math-end','25px');node.style.animationDuration='70s';if(initial)node.style.animationDelay='-25s';node.addEventListener('animationend',()=>remove(node),{once:true});layer.append(node);
 }
 function schedule(){clearTimeout(timer);if(reduced.matches||document.hidden||suspended)return;timer=setTimeout(()=>{spawn();schedule();},22000+Math.random()*12000);}
 function reset(){clearTimeout(timer);for(const node of [...active.keys()])remove(node);spawn(true);schedule();}
 document.addEventListener('visibilitychange',()=>{layer.classList.toggle('math-paused',document.hidden);for(const video of active.values()){if(document.hidden)video.pause();else if(video.readyState>=2&&video.isConnected)video.play().catch(()=>{});}schedule();});
 reduced.addEventListener('change',reset);new MutationObserver(reset).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
 window.addEventListener('pagehide',()=>{suspended=true;clearTimeout(timer);for(const node of [...active.keys()])remove(node);});window.addEventListener('pageshow',()=>{if(suspended){suspended=false;reset();}});reset();
})();
