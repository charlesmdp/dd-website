(()=>{'use strict';
const root=document.querySelector('[data-framer-root]');
const sizes=['framer-1mmbk9o','framer-1g5988e','framer-1m3kwrs','framer-2otryb','framer-olvzre'];
function size(){if(!root)return;root.classList.remove(...sizes);root.classList.add(sizes[innerWidth>=1440?0:innerWidth>=1080?1:innerWidth>=810?2:innerWidth>=580?3:4]);}
size();addEventListener('resize',size,{passive:true});
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
if(!reduced){const observer=new IntersectionObserver(entries=>{for(const entry of entries)if(entry.isIntersecting){entry.target.classList.add('home-entered');observer.unobserve(entry.target);}},{threshold:.05});document.querySelectorAll('[data-framer-root]>[id]:not(#hero)').forEach(e=>observer.observe(e));}
document.querySelectorAll('a[href]').forEach(a=>{const raw=a.getAttribute('href');if(raw?.startsWith('https://www.bigdigitaldownload.com'))a.setAttribute('href',raw.replace('https://www.bigdigitaldownload.com','')||'/');});
})();
(()=>{if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;const label=document.querySelector('#hero .framer-2vgzwx p');if(!label)return;const icons=[...document.querySelectorAll('#hero .hero-icon')];const words=label.dataset.words?JSON.parse(label.dataset.words):['Digital Products','Ebooks','Templates','License Keys','Music & Videos'];let current=0;setInterval(()=>{if(document.hidden)return;label.animate([{opacity:1,transform:'translateY(0)'},{opacity:0,transform:'translateY(-7px)'}],{duration:200,fill:'forwards'}).finished.then(()=>{label.textContent=words[++current%words.length];icons.forEach((icon,i)=>icon.classList.toggle('is-active',i===current%words.length));label.animate([{opacity:0,transform:'translateY(7px)'},{opacity:1,transform:'translateY(0)'}],{duration:240,fill:'forwards'})});},3200);})();

/* Restore the real controls behind the homepage demonstrations. */
(()=>{'use strict';
const custom=document.querySelector('#use-cases');
// Native keyboard activation for the retained original visual controls.
custom?.querySelectorAll('[role=button]').forEach(control=>control.addEventListener('keydown',event=>{if(event.key==='Enter'||event.key===' '){event.preventDefault();control.click();}}));
const brand=document.querySelector('[data-brand-demo]');
brand?.querySelectorAll('[data-brand-color]').forEach(button=>button.addEventListener('click',()=>{brand.style.setProperty('--demo-brand',button.dataset.brandColor);brand.querySelectorAll('[data-brand-color]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));}));
custom?.querySelectorAll('[data-demo-logo]').forEach(button=>button.addEventListener('click',()=>{const target=custom.querySelector('[data-logo-preview]');const mark=document.createElement('span');mark.className='demo-logo-mark';const artwork=button.querySelector('svg').cloneNode(true);artwork.setAttribute('aria-hidden','true');mark.append(artwork);target.replaceChildren(mark);custom.querySelectorAll('[data-demo-logo]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));}));
let alternateCopy=false;custom?.querySelector('[data-demo-copy]')?.addEventListener('click',event=>{const t=event.currentTarget.dataset;alternateCopy=!alternateCopy;custom.querySelector('.framer-mt4494 p').textContent=alternateCopy?(t.onTitle||'A little something, just for you.'):(t.offTitle||'Hey John 👋🏻');custom.querySelector('.framer-lskbd1 p').textContent=alternateCopy?(t.onBody||'Your next adventure starts here. Enjoy your new digital collection!'):(t.offBody||'Thank you for purchasing from our store! Download your purchased files below.');event.currentTarget.setAttribute('aria-pressed',String(alternateCopy));});
const translations={en:['Download your Purchased Files','Dear { name }','🎉 Thank you for purchasing from our store!'],fr:['Téléchargez vos fichiers','Bonjour { name }','🎉 Merci pour votre achat dans notre boutique !'],zh:['下载您购买的文件','亲爱的 { name }','🎉 感谢您在我们的商店购买！']};
function language(lang){custom.querySelectorAll('[data-demo-language]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.demoLanguage===lang)));['.framer-j486z8 p','.framer-w6x8lp p','.framer-nhz5h4 p'].forEach((selector,i)=>{const p=custom.querySelector(selector);p.textContent=translations[lang][i];p.lang=lang;});}
custom?.querySelectorAll('[data-demo-language]').forEach(button=>button.addEventListener('click',()=>language(button.dataset.demoLanguage)));
custom?.querySelector('[data-cycle-language]')?.addEventListener('click',()=>{const keys=['en','zh','fr'];const active=custom.querySelector('[data-demo-language][aria-pressed=true]').dataset.demoLanguage;language(keys[(keys.indexOf(active)+1)%keys.length]);});
custom?.querySelector('[data-demo-sender]')?.addEventListener('click',event=>{const button=event.currentTarget,active=button.getAttribute('aria-pressed')!=='true';button.setAttribute('aria-pressed',String(active));custom.querySelector('[data-sender-demo]').dataset.active=String(active);custom.querySelector('.framer-12pxh1y p').textContent=active?'hello@yourdomain.com':'john@example.com';custom.querySelector('.framer-16t42je p').textContent=active?'team@yourdomain.com':'john@example.com';button.querySelector('.framer-bmpz29 p').textContent=active?(button.dataset.onLabel||'Your brand. Your sender.'):(button.dataset.offLabel||'Get your Domain Email');});
})();

/* Hero proof line: each figure blows away like dust, then the next one appears. Works on any language's text. */
(()=>{'use strict';
const el=document.querySelector('#hero [data-lines]');if(!el)return;
let lines;try{lines=JSON.parse(el.dataset.lines)}catch(e){return}
if(lines.length<2)return;
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;let index=0,busy=false;
const show=text=>{el.textContent=text;el.style.transition='none';el.style.opacity='0';el.style.filter='blur(6px)';el.style.transform='translateY(5px)';
 requestAnimationFrame(()=>requestAnimationFrame(()=>{el.style.transition='opacity .6s ease,filter .6s ease,transform .6s ease';el.style.opacity='1';el.style.filter='none';el.style.transform='none'}))};
function dust(done){
 const node=el.firstChild;if(!node||node.nodeType!==3){done();return}
 const box=el.getBoundingClientRect(),cs=getComputedStyle(el),pad=150,dpr=Math.min(2,devicePixelRatio||1);
 const W=Math.ceil(box.width+pad*2),H=Math.ceil(box.height+pad*2),cv=document.createElement('canvas');
 cv.width=W*dpr;cv.height=H*dpr;cv.setAttribute('aria-hidden','true');
 Object.assign(cv.style,{position:'absolute',left:(box.left+scrollX-pad)+'px',top:(box.top+scrollY-pad)+'px',width:W+'px',height:H+'px',pointerEvents:'none',zIndex:20});
 const ctx=cv.getContext('2d');ctx.scale(dpr,dpr);ctx.font=`${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;ctx.fillStyle=cs.color;ctx.textBaseline='middle';
 const text=node.textContent,range=document.createRange();
 for(let i=0;i<text.length;i++){if(!text[i].trim())continue;range.setStart(node,i);range.setEnd(node,i+1);const r=range.getBoundingClientRect();ctx.fillText(text[i],r.left-box.left+pad,r.top-box.top+pad+r.height/2)}
 const data=ctx.getImageData(0,0,cv.width,cv.height).data,step=Math.max(1,Math.round(1.25*dpr)),cell=step/dpr,parts=[];
 const x0=pad,x1=pad+box.width;
 for(let y=0;y<cv.height;y+=step)for(let x=0;x<cv.width;x+=step){const k=(y*cv.width+x)*4;if(data[k+3]>40){const px=x/dpr;
  parts.push({x:px,y:y/dpr,o:data[k+3]/255,c:`rgba(${data[k]},${data[k+1]},${data[k+2]},`,d:Math.max(0,(px-x0)/(x1-x0))*520+Math.random()*180,vx:.6+Math.random()*2.2,vy:-(.15+Math.random()*1.25),w:Math.random()*6.3,s:.7+Math.random()*1.3})}}
 document.body.appendChild(cv);el.style.transition='none';el.style.opacity='0';
 const t0=performance.now();
 (function frame(t){const e=t-t0;ctx.clearRect(0,0,W,H);let alive=0;
  for(const p of parts){const local=e-p.d;let a=1,x=p.x,y=p.y,size=cell+.35;
   if(local>0){const k=local/16;x+=p.vx*k+Math.sin(p.w+k*.09)*1.4*Math.min(1,k/18);y+=p.vy*k-k*k*.004;a=Math.max(0,1-local/820);size=p.s*(.55+.45*a)}
   if(a>0){alive++;ctx.fillStyle=p.c+(a*p.o).toFixed(3)+')';ctx.fillRect(x,y,size,size)}}
  if(alive&&e<2400)requestAnimationFrame(frame);else{cv.remove();done()}})(t0);
}
setInterval(()=>{if(document.hidden||busy)return;busy=true;const next=lines[++index%lines.length];
 if(reduced){show(next);busy=false;return}
 dust(()=>{show(next);busy=false})},5200);
})();
