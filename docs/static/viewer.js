
const D=[{"id":"E12_005","lo":916.979,"hi":931.994,"events":[["Doug","TRIGGER",918.25,null],["Chandler","HESITATION",920.74,921.68],["Doug","TRIGGER",924.24,null],["Chandler","GAZE_AVERSION",926.55,927.86],["Chandler","DISPLAY",926.572,927.907],["Chandler","HEAD_DOWN",926.572,927.907],["Chandler","HESITATION",926.86,927.3],["Monica","SUPPORT",927.114,null],["Monica","SUPPORT",927.44,null],["Monica","SUPPORT",928.99,null]],"kind":"overlap","on":926.572,"end":927.907,"react":927.114},{"id":"E11_007","lo":1005.985,"hi":1069.966,"events":[["Phoebe","TRIGGER",1007.55,null],["Joey","DISPLAY",1015.3,1026.56],["Joey","HESITATION",1015.6,1017.1],["Joey","APOLOGY",1017.1,null],["Joey","HESITATION",1018.85,1020.05],["Joey","HESITATION",1023.0,1023.6],["Joey","HEAD_DOWN",1025.15,1026.35],["Joey","HESITATION",1027.02,1027.61],["Phoebe","SUPPORT",1033.5,null],["Phoebe","SHARED",1039.56,null],["Joey","RETURN",1039.87,null],["Phoebe","UPTAKE",1041.2,null],["Joey","SHARED",1042.5,null],["Joey","SMILE",1042.5,1045.2],["Joey","HEAD_DOWN",1044.35,1045.55],["Joey","TRIGGER",1050.85,null],["Joey","HEAD_DOWN",1061.25,1064.2],["Joey","RETURN",1065.35,null],["Joey","SMILE",1066.35,1067.43],["Phoebe","UPTAKE",1067.22,null],["Joey","HEAD_DOWN",1067.58,1069.25]],"kind":"after","on":1015.3,"end":1026.56,"react":1033.5},{"id":"E11_001","lo":569.007,"hi":586.024,"events":[["Ross","TRIGGER",570.7,null],["Ross","DISPLAY",579.62,582.45],["Elizabeth","UNCLEAR",581.6,null],["Elizabeth","SMILE",581.6,583.5],["Ross","SMILE",581.7,582.5],["Ross","RETURN",584.15,null],["Ross","HESITATION",584.38,584.66],["Ross","HESITATION",585.5,586.16],["Ross","FACE_TOUCH",585.55,586.05]],"kind":"uncertain","on":579.62,"end":582.45,"react":581.6},{"id":"E12_004","lo":749.02,"hi":768.039,"events":[["Monica","DISPLAY",752.023,758.696],["Monica","SMILE",755.86,757.42],["Monica","LAUGHTER",756.09,756.39],["Monica","HESITATION",761.98,762.55],["Rachel","UNCLEAR",764.52,null],["Rachel","HESITATION",764.52,765.04]],"kind":"after","on":752.023,"end":758.696,"react":764.52}], $=id=>document.getElementById(id);
const copy=[
['The interruption','Who responds first?','Chandler hesitates during an exchange with Doug. Monica reaches at 927.114 s, then speaks at 927.440 s. The display ends at 927.907 s.','The reach precedes the end by 0.793 s. Monica is a third party, so this cannot establish a return with Doug.',22235],
['The guitar lesson','When does the lesson resume?','Phoebe retrieves the guitar after Joey apologises. The handover belongs to the offer. Joey later asks about a chord at 1065.350 s and Phoebe replies at 1067.220 s.','The guitar falls before the chord exchange. If the fall ended the original lesson, the later turns cannot establish that Phoebe’s offer helped the pair resume it.',24934],
['The smile','Did a new smile begin?','Elizabeth is already smiling before Ross explains himself. The possible change at 581.600 s falls inside his display, but it may continue the earlier expression.','We retain the time and classify the onset as uncertain.',13943],
['The bag','Why does Monica look down?','Monica handles a bag while explaining herself. A downward head position makes sense for this task. Rachel challenges the explanation at 764.520 s.','The first reaction follows the display. Head posture alone cannot identify embarrassment.',18136]]
let idx=0,c,t,playing=false,then,timer,video
const f=n=>n.toFixed(3),clock=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+(t%60).toFixed(3).padStart(6,'0'),code=x=>x.toLowerCase().replaceAll('_',' ')
function stop(){playing=false;cancelAnimationFrame(timer);$('toggle').textContent='Play clip';if(video)video.pause()}
function move(v,seek=true){
 t=Math.min(c.hi,Math.max(c.lo,v));$('seek').value=t;$('plot').style.setProperty('--x',pct(t));$('clock').textContent=f(t)+' s'
 let active=c.events.filter(x=>x[3]&&x[2]<=t&&t<x[3]),last=c.events.filter(x=>!x[3]&&x[2]<=t+.00001).at(-1)
 $('eventText').textContent=(active.length?active.map(x=>x[0]+' ('+code(x[1])+')').join(', '):'No active state')+'. '+(last?'Last point at '+f(last[2])+' s, '+last[0]+' ('+code(last[1])+').':'')
 if(video&&seek){const frame=Math.round((t-c.lo)*24000/1001);video.currentTime=t===c.lo?0:Math.min(c.hi-c.lo,frame*1001/24000+.004)}
}
function pct(n){return (n-c.lo)*100/(c.hi-c.lo)+'%'}
function jump(n){stop();move(n)}
function pick(i){stop();idx=i;c=D[i];let [label,head,body,result]=copy[i]
 Array.from($('choices').children).forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)))
 $('caseid').textContent=c.id+'   /   '+clock(c.lo)+' – '+clock(c.hi);$('question').textContent=head;$('casebody').textContent=body;$('judgement').textContent=result
 let plot=$('plot');plot.replaceChildren();$('rows').replaceChildren()
 let map=new Map()
 for(const [person,k,a,b] of c.events){
 let key=person+' · '+code(k)
 if(!map.has(key)){let row=document.createElement('div');row.className='lane';row.innerHTML='<span></span><div class="track"></div>';row.firstChild.textContent=key;plot.append(row);map.set(key,row.lastChild)}
 let mark=document.createElement('button');mark.style.left=pct(a);mark.title=key+'  '+f(a)+(b?'–'+f(b):'')+' s';mark.setAttribute('aria-label',mark.title)
 if(b)mark.style.width=(Math.min(c.hi,b)-a)*100/(c.hi-c.lo)+'%';else mark.className='pt'
 mark.onclick=()=>jump(a);map.get(key).append(mark)
 let tr=$('rows').insertRow();for(let x of [person,k,f(a),b?f(b):'—'])tr.insertCell().textContent=x
 }
 plot.insertAdjacentHTML('beforeend','<div class="axis">'+[0,.25,.5,.75,1].map(x=>'<span>'+(c.lo+(c.hi-c.lo)*x).toFixed(1)+'</span>').join('')+'</div><input type="range" min="'+c.lo+'" max="'+c.hi+'" step="0.001" aria-label="Episode time in seconds" id="seek">')
 $('seek').oninput=e=>jump(+e.target.value);$('focusTime').textContent=i===2?'Possible onset':'First reaction';mount();move(c.lo);gallery()
}
const frames={"E11_001": [13881, 13943], "E11_007": [24598, 24934, 24982, 24999, 25541, 25586, 25593], "E12_004": [17959, 18044, 18121, 18136, 18214, 18309], "E12_005": [22214, 22227, 22235, 22246, 22250]}
$('reset').onclick=()=>jump(c.lo);$('focusTime').onclick=()=>jump(c.react)
$('toggle').onclick=()=>{if(video.paused){if(video.ended)move(c.lo);video.play().catch(()=>{$('error').hidden=false})}else video.pause()}
function mount(track=false){
 const m=$('media'),id=c.id,file='excerpts/'+id+(track?'-tracking':'')+'.mp4'
 const old=video;video=null;if(old){old.pause();old.removeAttribute('src');old.load()}
 m.innerHTML='<div class="row"><h3>'+(track?'Posture tracking':'Behavioural annotation')+'</h3><button class="files" id="switch"></button></div><video controls playsinline preload="metadata"></video><p hidden id="error">Playback unavailable. <a target="_blank" rel="noopener">Open the MP4 directly</a></p><p class="caption">The clip includes the original audio. The last point stays on screen for reference.</p>'
 const player=video=m.querySelector('video')
 player.setAttribute('aria-label',copy[idx][0]+(track?' pose tracking':' behavioural annotations'))
 player.poster='excerpts/'+id+'-'+(track?22227:copy[idx][4])+'-'+(track?'pose':'events')+'.jpg'
 $('error').querySelector('a').href=file
 player.onerror=()=>{if(player===video)$('error').hidden=false}
 const sync=()=>{if(player===video)move(c.lo+player.currentTime,false)}
 function follow(){if(player!==video||player.paused)return;sync();timer=requestAnimationFrame(follow)}
 player.onplay=()=>{if(player===video){playing=true;$('toggle').textContent='Pause';follow()}}
 player.onseeked=()=>{if(player===video&&Math.abs(c.lo+player.currentTime-t)>.026)sync()}
 player.onpause=()=>{if(player===video&&playing){cancelAnimationFrame(timer);playing=false;$('toggle').textContent='Play clip';sync()}}
 player.src=file
 $('switch').hidden=idx!==0;$('switch').textContent=track?'Show BORIS annotations':'Show pose tracking'
 $('switch').onclick=()=>{const pos=t;stop();mount(!track);move(pos)}
}
function gallery(){
 const select=$('frame');select.replaceChildren()
 for(const n of frames[c.id])select.add(new Option('Frame '+n.toLocaleString('en-US'),n))
 select.value=idx===0?22227:copy[idx][4];$('interfaces').hidden=idx!==0
 select.onchange=()=>{
 let n=+select.value,box=$('stills');box.replaceChildren()
 for(const [tag,desc] of [['source','Source image'],['events','BORIS annotations'],['pose','MediaPipe and model scores']]){
  const a=document.createElement('a');a.href='excerpts/'+c.id+'-'+n+'-'+tag+'.jpg';a.target='_blank';a.rel='noopener'
  const im=new Image();im.alt=desc+' at frame '+n;im.src=a.href;im.loading='lazy';a.append(im,desc);box.append(a)
 }
 $('modelNote').textContent=({25593:'False alert. The reference is level or raised, but the score of 0.647 exceeds the 0.50 threshold. Listen to the chord exchange to judge participation.',18136:'Correct detection. The visual label is down and the model score is 0.861.',17959:'Correct rejection. The visual label is level or up and the score is 0.048.',18214:'False alert. The model scores 0.772 for a head rated level or up.',18309:'Missed pose. The model scores 0.118 for a head rated down.',18044:'Unclear reference. The score is 0.822, but this pose does not enter the accuracy calculation.',22227:'At 927.114 s, the model flags Chandler (P0, 0.676). Monica (P1, 0.036) falls below the threshold.'})[n]||'Open any image at full size. Pose numbers refer to this frame only.'
 }
 select.onchange();$('go').onclick=()=>{jump(Math.round((.105+(+select.value-1)*1001/24000)*1000)/1000);$('viewer').scrollIntoView()}
}
copy.forEach(([title],i)=>{let b=document.createElement('button');b.textContent=title;b.onclick=()=>pick(i);$('choices').append(b)})
pick(0)

document.querySelectorAll('[data-case]').forEach(link=>link.addEventListener('click',()=>pick(Number(link.dataset.case))))
