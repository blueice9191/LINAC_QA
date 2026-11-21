(()=>{'use strict';
 const background=document.querySelector('.precision-background');if(!background)return;
 const layer=document.createElement('div');layer.className='precision-math';background.append(layer);
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');let timer=null;
 const formulas=[
  '<mi>π</mi><mo>=</mo><mn>3.14159265</mn>',
  '<mi>e</mi><mo>=</mo><mn>2.71828</mn>',
  '<mi>E</mi><mo>=</mo><mi>m</mi><msup><mi>c</mi><mn>2</mn></msup>',
  '<msup><mi>e</mi><mrow><mi>i</mi><mi>π</mi></mrow></msup><mo>+</mo><mn>1</mn><mo>=</mo><mn>0</mn>'
 ];
 const random=(a,b)=>a+Math.random()*(b-a);
 function spawn(initial=false,index=-1){
  const limit=innerWidth<620?8:14;if(layer.children.length>=limit)return;
  const node=document.createElement('span');node.className='math-particle';
  const math=document.createElementNS('http://www.w3.org/1998/Math/MathML','math');
  const choice=index>=0?index:Math.floor(Math.random()*7);
  if(choice<formulas.length)math.innerHTML=formulas[choice];
  else{const number=document.createElementNS(math.namespaceURI,'mn');number.textContent=(Math.floor(Math.random()*10001)/100).toFixed(2);math.append(number);}
  node.append(math);node.style.left=random(4,83)+'%';node.style.fontSize=random(18,26)+'px';
  node.style.setProperty('--math-drift',random(-90,90)+'px');node.style.setProperty('--math-end',random(-120,120)+'px');
  const duration=random(55,90);node.style.animationDuration=duration+'s';
  if(initial)node.style.animationDelay=-random(8,duration*.85)+'s';
  node.addEventListener('animationend',()=>node.remove(),{once:true});layer.append(node);
 }
 function schedule(){clearTimeout(timer);timer=null;if(reduced.matches||document.hidden)return;timer=setTimeout(()=>{spawn();schedule();},random(4500,7500));}
 function reset(){clearTimeout(timer);layer.replaceChildren();if(reduced.matches){for(let i=0;i<4;i++)spawn(true,i);}else{for(let i=0;i<7;i++)spawn(true,i);schedule();}}
 document.addEventListener('visibilitychange',()=>{layer.classList.toggle('math-paused',document.hidden);schedule();});
 reduced.addEventListener('change',reset);window.addEventListener('pagehide',()=>clearTimeout(timer));window.addEventListener('pageshow',schedule);
 reset();
})();
