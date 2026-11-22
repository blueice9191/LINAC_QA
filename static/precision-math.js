(()=>{'use strict';
 const background=document.querySelector('.precision-background');if(!background)return;
 const layer=document.createElement('div');layer.className='precision-math';background.append(layer);
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');let timer=null;
 const formulas=[
  '<mi>π</mi><mo>=</mo><mn>3.14159265</mn>',
  '<mi>e</mi><mo>=</mo><mn>2.71828</mn>',
  '<mi>E</mi><mo>=</mo><mi>m</mi><msup><mi>c</mi><mn>2</mn></msup>',
  '<msup><mi>e</mi><mrow><mi>i</mi><mi>π</mi></mrow></msup><mo>+</mo><mn>1</mn><mo>=</mo><mn>0</mn>',
  '<mi>i</mi><mi>ℏ</mi><mfrac><mrow><mo>∂</mo><mi>ψ</mi></mrow><mrow><mo>∂</mo><mi>t</mi></mrow></mfrac><mo>=</mo><mover><mi>H</mi><mo>^</mo></mover><mi>ψ</mi>',
  '<mi>F</mi><mo>=</mo><mi>m</mi><mi>a</mi>',
  '<mfrac><mi>d</mi><mrow><mi>d</mi><mi>t</mi></mrow></mfrac><mo>(</mo><mfrac><mrow><mo>∂</mo><mi>L</mi></mrow><mrow><mo>∂</mo><mover><mi>q</mi><mo>˙</mo></mover></mrow></mfrac><mo>)</mo><mo>−</mo><mfrac><mrow><mo>∂</mo><mi>L</mi></mrow><mrow><mo>∂</mo><mi>q</mi></mrow></mfrac><mo>=</mo><mn>0</mn>',
  '<mfrac><mrow><msup><mo>∂</mo><mn>2</mn></msup><mi>u</mi></mrow><mrow><mo>∂</mo><msup><mi>t</mi><mn>2</mn></msup></mrow></mfrac><mo>=</mo><msup><mi>c</mi><mn>2</mn></msup><msup><mo>∇</mo><mn>2</mn></msup><mi>u</mi>',
  '<mi>F</mi><mo>=</mo><mi>G</mi><mfrac><mrow><msub><mi>m</mi><mn>1</mn></msub><msub><mi>m</mi><mn>2</mn></msub></mrow><msup><mi>r</mi><mn>2</mn></msup></mfrac>'
 ];
 const random=(a,b)=>a+Math.random()*(b-a);
 function spawn(initial=false,index=-1){
  const limit=innerWidth<620?8:14;if(layer.children.length>=limit)return;
  const node=document.createElement('span');node.className='math-particle';
  const math=document.createElementNS('http://www.w3.org/1998/Math/MathML','math');
  const choice=index>=0?index:Math.floor(Math.random()*(formulas.length+3));
  if(choice<formulas.length)math.innerHTML=formulas[choice];
  else{const number=document.createElementNS(math.namespaceURI,'mn');number.textContent=(Math.floor(Math.random()*10001)/100).toFixed(2);math.append(number);}
  node.append(math);node.style.left=random(4,83)+'%';node.style.fontSize=random(18,26)+'px';
  node.style.setProperty('--math-drift',random(-90,90)+'px');node.style.setProperty('--math-end',random(-120,120)+'px');
  const duration=random(55,90);node.style.animationDuration=duration+'s';
  if(initial)node.style.animationDelay=-random(8,duration*.85)+'s';
  node.addEventListener('animationend',()=>node.remove(),{once:true});layer.append(node);
 }
 function schedule(){clearTimeout(timer);timer=null;if(reduced.matches||document.hidden)return;timer=setTimeout(()=>{spawn();schedule();},random(4500,7500));}
 function reset(){clearTimeout(timer);layer.replaceChildren();if(reduced.matches){for(let i=0;i<4;i++)spawn(true,i);}else{const pool=Array.from({length:formulas.length+3},(_,i)=>i);for(let i=pool.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[pool[i],pool[j]]=[pool[j],pool[i]];}for(const index of pool.slice(0,7))spawn(true,index);schedule();}}
 document.addEventListener('visibilitychange',()=>{layer.classList.toggle('math-paused',document.hidden);schedule();});
 reduced.addEventListener('change',reset);window.addEventListener('pagehide',()=>clearTimeout(timer));window.addEventListener('pageshow',schedule);
 reset();
})();
