'use strict';
(() => {
const $=(q,r=document)=>r.querySelector(q);
const $$=(q,r=document)=>[...r.querySelectorAll(q)];
const make=(tag,text,cls)=>{let n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;};
const progressKey='lwc-dsa-v2-progress';
const readProgress=()=>{try{return JSON.parse(localStorage.getItem(progressKey)||'{}')||{}}catch{return {}}};
const saveProgress=p=>{try{localStorage.setItem(progressKey,JSON.stringify(p))}catch{}};
const page=document.body.dataset.lesson;
if(page){
 const checks=$$('[data-check]'),p=readProgress();
 function update(){
   const cur={}; checks.forEach(c=>cur[c.dataset.check]=c.checked);
   const n=checks.filter(c=>c.checked).length;const bar=$('[data-progress-bar]');const label=$('[data-progress-text]');
   if(bar)bar.style.width=(checks.length?100*n/checks.length:0)+'%';
   if(label)label.textContent=n+' of '+checks.length+' complete';
   const all=readProgress();all[page]=cur;saveProgress(all);
   const report=$('[data-report]');if(report){const msg='Learn With Champak — '+document.title.split('|')[0].trim()+'\nProgress: '+n+' / '+checks.length+' tasks complete (self-reported)\nLesson: '+location.href+'\nName:\nDoubts:';report.href='https://wa.me/919335874326?text='+encodeURIComponent(msg)}
 }
 checks.forEach(c=>{c.checked=!!p[page]?.[c.dataset.check];c.addEventListener('change',update)});update();
}
const tabs=$$('[data-video-id]'),panel=$('[data-video-panel]'),play=$('[data-play]'),yt=$('[data-watch]');
function setVideo(id){if(!/^[\w-]{11}$/.test(id))return; if(panel){let old=panel.querySelector('iframe');if(old)old.remove();panel.dataset.current=id;let cover=panel.querySelector('.video-cover');if(cover)cover.style.backgroundImage='url(https://i.ytimg.com/vi/'+id+'/hqdefault.jpg)';if(play)play.hidden=false;}if(yt)yt.href='https://www.youtube.com/watch?v='+id;tabs.forEach(t=>t.setAttribute('aria-pressed',String(t.dataset.videoId===id)));}
if(tabs.length&&panel){setVideo(tabs[0].dataset.videoId);tabs.forEach(t=>t.addEventListener('click',()=>setVideo(t.dataset.videoId)));if(play)play.addEventListener('click',()=>{const id=panel.dataset.current;if(!/^[\w-]{11}$/.test(id))return;let f=make('iframe');f.src='https://www.youtube-nocookie.com/embed/'+id+'?autoplay=1';f.title='YouTube lesson video';f.allow='accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';f.allowFullscreen=true;f.referrerPolicy='strict-origin-when-cross-origin';panel.append(f);play.hidden=true;});}
const search=$('#lesson-search'),results=$('#search-results');
if(search&&results){const entries=$$('[data-search-entry]',results);const count=$('#search-count');function filter(){let q=search.value.toLowerCase().trim();let n=0;entries.forEach(el=>{let ok=el.textContent.toLowerCase().includes(q);el.hidden=!ok;if(ok)n++});if(count)count.textContent=n+' matching '+(n===1?'item':'items');}search.addEventListener('input',filter);filter();}
$$('img[data-video-thumbnail]').forEach(img=>img.addEventListener('error',()=>{img.removeAttribute('src');img.alt='Video lesson thumbnail unavailable';img.dataset.fallback='1';}));
if('serviceWorker' in navigator&&location.protocol==='https:')navigator.serviceWorker.register('/sw.js').catch(()=>{});
})();
