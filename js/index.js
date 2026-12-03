const $ = id => document.getElementById(id);
let comics = [];
function readStorage(key) { try { return localStorage.getItem(key); } catch { return null; } }
function progress(id) { try { return JSON.parse(readStorage('progress:' + id) || 'null'); } catch { return null; } }
function normalize(text) { return String(text).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d'); }
function node(tag, cls, text) { const el = document.createElement(tag); if(cls) el.className=cls; if(text!==undefined) el.textContent=text; return el; }
function card(comic) {
  const item=node('article','comic');
  const link=node('a'); link.href='detail.html?comic='+encodeURIComponent(comic.id);
  const cover=node('div','cover'); cover.append(node('span','placeholder','▤'));
  if(comic.cover){const img=node('img');img.alt='Bìa '+comic.title;img.loading='lazy';img.decoding='async';img.addEventListener('error',()=>img.remove(),{once:true});img.src=comic.cover;cover.append(img);}
  cover.append(node('span','status',comic.status));link.append(cover);
  const info=node('div','comic-info'); info.append(node('h3','',comic.title),node('div','meta',comic.chapterCount+' chương'),node('div','genres',comic.genres.join(' · ')));
  const p=progress(comic.id);if(p?.chapter!=null)info.append(node('div','progress','Đã đọc chương '+p.chapter));link.append(info);item.append(link);
  return item;
}
function render(){
  const query=normalize($('search').value.trim());
  const filtered=comics.filter(c=>normalize(c.title).includes(query)&&(!$('genre').value||c.genres.includes($('genre').value))&&(!$('status').value||c.status===$('status').value));
  filtered.sort((a,b)=>$('sort').value==='name'?a.title.localeCompare(b.title,'vi'):$('sort').value==='chapters'?b.chapterCount-a.chapterCount:String(b.updatedAt).localeCompare(String(a.updatedAt)));
  $('library').replaceChildren(...filtered.map(card));$('count').textContent=filtered.length+' truyện';$('message').textContent=filtered.length?'':'Không tìm thấy truyện phù hợp.';
}
function setTheme(theme){document.documentElement.dataset.theme=theme;$('theme').textContent=theme==='dark'?'☀':'☾';try{localStorage.setItem('theme',theme);}catch{}}
setTheme(readStorage('theme')==='light'?'light':'dark');$('theme').onclick=()=>setTheme(document.documentElement.dataset.theme==='dark'?'light':'dark');
for(const id of ['search','genre','status','sort'])$(id).addEventListener(id==='search'?'input':'change',render);
async function init(){try{const response=await fetch('data/comics.json');if(!response.ok)throw new Error('HTTP '+response.status);comics=await response.json();if(!Array.isArray(comics))throw new Error('Dữ liệu không hợp lệ');for(const g of [...new Set(comics.flatMap(c=>c.genres))].sort()){$('genre').append(new Option(g,g));}$('stats').textContent=comics.length+' bộ truyện · '+comics.reduce((n,c)=>n+c.chapterCount,0)+' chương';render();}catch(e){$('message').textContent='Không thể tải thư viện: '+e.message+'. Hãy chạy bằng Live Server và kiểm tra comics.json.';}}
init();
