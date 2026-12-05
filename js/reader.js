'use strict';
const $=id=>document.getElementById(id);
const params=new URLSearchParams(location.search), id=params.get('comic'), chapter=params.get('chapter');
const validComic=/^[a-z0-9_-]+$/i, validChapter=/^[a-z0-9_-]+(?:\.[0-9]+)?$/i;
let pages=[], current=1, ready=false, restoring=false, observer, scheduled=false;
function get(k){try{return localStorage.getItem(k)}catch{return null}}
function save(k,v){try{localStorage.setItem(k,v)}catch{}}
function theme(t){document.documentElement.dataset.theme=t;$('theme').textContent=t==='dark'?'☀':'☾';save('theme',t)}
theme(get('theme')==='light'?'light':'dark');$('theme').onclick=()=>theme(document.documentElement.dataset.theme==='dark'?'light':'dark');
function width(v){v=Math.min(1200,Math.max(320,Number(v)||800));$('width').value=v;$('widthValue').textContent=v+' px';$('pages').style.setProperty('--reader-width',v+'px');save('readerWidth',String(v))}
width(get('readerWidth'));$('width').oninput=e=>width(e.target.value);
$('fullscreen').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else if(document.documentElement.requestFullscreen)await document.documentElement.requestFullscreen();else throw Error()}catch{notice('Trình duyệt không hỗ trợ toàn màn hình.')}};
$('top').onclick=()=>{stop();window.scrollTo({top:0,behavior:'smooth'})};
const settings={mode:get('readerScrollMode')==='screen'?'screen':'continuous',ratio:get('readerRatio')||'viewport',speed:Number(get('readerSpeed'))||60,interval:Number(get('readerInterval'))||5};
if(!['viewport','16:9','9:16','4:3','1:1'].includes(settings.ratio))settings.ratio='viewport';
settings.speed=Math.max(20,Math.min(240,settings.speed));settings.interval=Math.max(2,Math.min(30,settings.interval));
let playing=false, frame=0,last=0,elapsed=0,carry=0;
function notice(msg){$('tool-notice').textContent=msg;}
function showTools(show){$('reader-tools').hidden=!show;$('show-tools').hidden=show;}
$('show-tools').onclick=()=>showTools(true);$('hide-tools').onclick=()=>showTools(false);
$('settings-toggle').onclick=()=>{const panel=$('settings-panel');panel.hidden=!panel.hidden;$('settings-toggle').setAttribute('aria-expanded',String(!panel.hidden));};
function refreshSettings(){ $('scroll-mode').value=settings.mode;$('ratio').value=settings.ratio;$('speed').value=settings.speed;$('interval').value=settings.interval;$('speed-value').textContent=settings.speed+' px/s';$('interval-value').textContent=settings.interval+' giây';$('speed-label').hidden=settings.mode!=='continuous';$('interval-label').hidden=settings.mode!=='screen';$('ratio').disabled=settings.mode!=='screen';$('mode-status').textContent=settings.mode==='screen'?'Theo khung '+(settings.ratio==='viewport'?'màn hình':settings.ratio):'Cuộn liên tục';}
for(const [element,key,storage] of [['scroll-mode','mode','readerScrollMode'],['ratio','ratio','readerRatio'],['speed','speed','readerSpeed'],['interval','interval','readerInterval']]){$(element).oninput=e=>{settings[key]=['speed','interval'].includes(key)?Number(e.target.value):e.target.value;save(storage,String(settings[key]));elapsed=0;refreshSettings()};}refreshSettings();
function stepSize(){const w=$('pages').clientWidth; if(settings.ratio==='viewport')return innerHeight;const [x,y]=settings.ratio.split(':').map(Number);return Math.max(1,Math.min(innerHeight,w*y/x));}
function step(dir){window.scrollBy({top:dir*stepSize(),behavior:'instant'});}
$('screen-prev').onclick=()=>{stop();step(-1)};$('screen-next').onclick=()=>{stop();step(1)};
function stop(){playing=false;cancelAnimationFrame(frame);$('play').textContent='▷';$('play').setAttribute('aria-pressed','false');$('play').setAttribute('aria-label','Bắt đầu tự cuộn');}
function tick(t){if(!playing)return;const dt=last?Math.min(t-last,100):0;last=t;const end=document.scrollingElement.scrollHeight-innerHeight;if(scrollY>=end-2){stop();notice('Đã đến cuối chương.');showTools(true);return;}if(settings.mode==='continuous'){carry+=settings.speed*dt/1000;const delta=Math.floor(carry);if(delta){window.scrollBy({top:delta,behavior:'instant'});carry-=delta;}}else{elapsed+=dt;if(elapsed>=settings.interval*1000){elapsed=0;step(1);}}frame=requestAnimationFrame(tick);}
$('play').onclick=()=>{if(playing){stop();return;}if(!ready)return;notice('');playing=true;last=0;elapsed=0;carry=0;$('play').textContent='Ⅱ';$('play').setAttribute('aria-pressed','true');$('play').setAttribute('aria-label','Tạm dừng tự cuộn');showTools(false);frame=requestAnimationFrame(tick);};
let tap=null,start=null;
$('pages').addEventListener('pointerdown',e=>{if(e.pointerType==='mouse'||e.isPrimary)start={x:e.clientX,y:e.clientY,t:performance.now()};});
$('pages').addEventListener('pointercancel',()=>{start=null;tap=null});
$('pages').addEventListener('pointerup',e=>{if(!start||e.target.closest('button')){start=null;return;}const t=performance.now();if(Math.hypot(e.clientX-start.x,e.clientY-start.y)>18||t-start.t>350){start=null;tap=null;return;}start=null;if(tap&&t-tap.t<350&&Math.hypot(e.clientX-tap.x,e.clientY-tap.y)<45){tap=null;showTools($('reader-tools').hidden);}else tap={t,x:e.clientX,y:e.clientY};});
addEventListener('wheel',()=>{if(playing)stop()},{passive:true});addEventListener('touchmove',()=>{if(playing)stop()},{passive:true});document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
addEventListener('keydown',e=>{if(e.target.closest('input,select,button,textarea')||!ready)return;if(e.code==='Space'){e.preventDefault();if(settings.mode==='screen'){stop();step(e.shiftKey?-1:1)}else $('play').click();}else if(e.key==='Escape'){stop();showTools(true)}else if(settings.mode==='screen'&&['PageDown','PageUp','ArrowDown','ArrowUp'].includes(e.key)){e.preventDefault();stop();step(['PageDown','ArrowDown'].includes(e.key)?1:-1);}});
async function json(url){const r=await fetch(url);if(!r.ok)throw Error('HTTP '+r.status+' – '+url);return r.json()}
function go(ch){location.href='reader.html?comic='+encodeURIComponent(id)+'&chapter='+encodeURIComponent(ch)}
function loadPage(el){if(el.dataset.state==='loading'||el.dataset.state==='loaded')return;el.dataset.state='loading';const img=new Image();img.alt='Trang '+el.dataset.page;img.decoding='async';img.onload=()=>{el.dataset.state='loaded';el.replaceChildren(img);schedule()};img.onerror=()=>{el.dataset.state='error';const p=document.createElement('div');p.className='placeholder';p.textContent='Không tải được trang '+el.dataset.page;const b=document.createElement('button');b.textContent='Thử lại';b.onclick=()=>loadPage(el);p.append(b);el.replaceChildren(p)};img.src=el.dataset.src}
function persist(){if(ready&&!restoring)save('progress:'+id,JSON.stringify({chapter,page:current,updatedAt:new Date().toISOString()}))}
function update(){scheduled=false;if(!ready||restoring)return;const line=innerHeight*.35;let best=0;for(let i=0;i<pages.length;i++){if(pages[i].getBoundingClientRect().top<=line)best=i;else break}current=best+1;$('position').textContent='Trang '+current+' / '+pages.length;$('progress').value=current/pages.length*100;persist()}
function schedule(){if(!scheduled){scheduled=true;requestAnimationFrame(update)}}
addEventListener('scroll',schedule,{passive:true});addEventListener('resize',schedule);addEventListener('pagehide',persist);
async function init(){try{if(!id||!validComic.test(id)||!chapter||!validChapter.test(chapter))throw Error('Mã truyện hoặc chương không hợp lệ');$('back').href='detail.html?comic='+encodeURIComponent(id);const catalog=await json('data/comics.json');const comic=catalog.find(c=>c.id===id);if(!comic)throw Error('Không tìm thấy truyện');const info=await json('data/'+encodeURIComponent(id)+'/info.json');if(!Array.isArray(info.chapters))throw Error('Danh sách chương không hợp lệ');const chapters=info.chapters.filter(c=>c&&validChapter.test(String(c.id))).sort((a,b)=>String(a.id).localeCompare(String(b.id),undefined,{numeric:true}));const index=chapters.findIndex(c=>String(c.id)===chapter);if(index<0)throw Error('Chương không tồn tại');const count=chapters[index].pageCount;if(!Number.isInteger(count)||count<1||count>10000)throw Error('pageCount không hợp lệ');$('title').textContent=comic.title+' – Chương '+chapter;document.title=$('title').textContent;for(const c of chapters)$('chapter').add(new Option('Chương '+c.id,String(c.id)));$('chapter').value=chapter;$('chapter').onchange=()=>go($('chapter').value);for(const [name,offset] of [['prev',-1],['prevBottom',-1],['next',1],['nextBottom',1]]){const target=chapters[index+offset];$(name).disabled=!target;$(name).onclick=()=>{if(target)go(target.id)}}
let p;try{p=JSON.parse(get('progress:'+id)||'null')}catch{}const resume=p&&String(p.chapter)===chapter?Math.min(count,Math.max(1,Number(p.page)||1)):1;
const filenames=chapters[index].pages;
if (filenames !== undefined) {
    if (!Array.isArray(filenames) || filenames.length !== count ||
        !filenames.every(name => typeof name === 'string' && /^page_[0-9]+\.jpg$/.test(name))) {
        throw Error('Danh sách tên ảnh không hợp lệ');
    }
    const numbers = filenames.map(name => Number(name.slice(5, -4)));
    const startPage = numbers[0];
    if (![0, 1].includes(startPage) ||
        !numbers.every((number, i) => number === startPage + i)) {
        throw Error('Số thứ tự ảnh phải liên tục và bắt đầu từ 0 hoặc 1');
    }
}
const base='data/'+encodeURIComponent(id)+'/'+encodeURIComponent(chapter)+'/';
for(let n=1;n<=count;n++){const el=document.createElement('figure');el.className='page';el.dataset.page=n;el.dataset.src=base+encodeURIComponent(filenames?filenames[n-1]:'page_'+n+'.jpg');const placeholder=document.createElement('div');placeholder.className='placeholder';placeholder.textContent='Trang '+n;el.append(placeholder);$('pages').append(el);pages.push(el)}
$('message').hidden=true;$('reader').hidden=false;ready=true;showTools(false);restoring=true;current=Math.floor(resume);$('position').textContent='Trang '+current+' / '+count;$('progress').value=current/count*100;
if('IntersectionObserver' in window){observer=new IntersectionObserver(entries=>{for(const e of entries)if(e.isIntersecting){observer.unobserve(e.target);loadPage(e.target)}},{rootMargin:'800px 0px'});if(current>1)pages[current-1].scrollIntoView();for(const el of pages)observer.observe(el)}else{const check=()=>{for(const el of pages){const r=el.getBoundingClientRect();if(r.bottom>=-800&&r.top<=innerHeight+800)loadPage(el)}};if(current>1)pages[current-1].scrollIntoView();addEventListener('scroll',check,{passive:true});addEventListener('resize',check);check()}
requestAnimationFrame(()=>{restoring=false;schedule()});
}catch(e){$('message').hidden=false;$('message').textContent='Không thể đọc chương: '+e.message}}
init();
