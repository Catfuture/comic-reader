(() => {
'use strict';
const el = id => document.getElementById(id);
const comicId = new URLSearchParams(location.search).get('comic');
const dialog = el('chapter-dialog');
let root = null, busy = false;
const local = ['localhost','127.0.0.1','[::1]'].includes(location.hostname);
const supported = local && typeof window.showDirectoryPicker === 'function';
function validate(files) {
  if (!files.length || files.length > 10000) throw Error('Chọn từ 1 đến 10000 ảnh.');
  const rows = files.map(file => {
    const m = /^(?:page_)?([0-9]+)\.jpg$/.exec(file.name);
    if (!m) throw Error('Tên ảnh không hợp lệ: '+file.name);
    const n = Number(m[1]);
    if (!Number.isSafeInteger(n)) throw Error('Số trang không hợp lệ: '+file.name);
    return {file, n, name:'page_'+m[1]+'.jpg'};
  }).sort((a,b)=>a.n-b.n);
  if (![0,1].includes(rows[0].n) || rows.some((r,i)=>r.n!==rows[0].n+i)) throw Error('Ảnh phải liên tục từ 0 hoặc 1, không thiếu hoặc trùng số.');
  return rows;
}
async function read(dir,name){const handle=await dir.getFileHandle(name);return JSON.parse(await (await handle.getFile()).text());}
async function write(dir,name,value){const h=await dir.getFileHandle(name,{create:true});const w=await h.createWritable();try{await w.write(value);await w.close();}catch(e){await w.abort().catch(()=>{});throw e;}}
function status(t){el('add-status').textContent=t;}
el('add-chapter').onclick=()=>{dialog.showModal();if(!supported){status('Chức năng ghi dữ liệu cần Chrome/Edge trên localhost. GitHub Pages chỉ đọc; hãy chạy website local rồi push lên GitHub.');el('save-chapter').disabled=true;el('choose-data').disabled=true;}};
el('cancel-add').onclick=()=>{if(!busy)dialog.close();};
dialog.addEventListener('cancel',e=>{if(busy)e.preventDefault();});
el('new-images').onchange=()=>{try{const r=validate([...el('new-images').files]);el('image-preview').textContent=`${r.length} ảnh: ${r[0].name} → ${r.at(-1).name}`;}catch(e){el('image-preview').textContent=e.message;}};
el('choose-data').onclick=async()=>{try{const candidate=await showDirectoryPicker({mode:'readwrite'});if(candidate.name!=='data')throw Error('Hãy chọn đúng thư mục data của dự án.');const catalog=await read(candidate,'comics.json');if(!Array.isArray(catalog)||!catalog.some(c=>c.id===comicId))throw Error('Không tìm thấy truyện trong thư mục đã chọn.');await read(await candidate.getDirectoryHandle(comicId),'info.json');root=candidate;el('folder-status').textContent='Đã chọn thư mục data.';status('');}catch(e){root=null;el('folder-status').textContent='Chưa chọn thư mục.';status(e.message);}};
el('chapter-form').onsubmit=async e=>{
 e.preventDefault();if(busy||!supported)return;
 let comic, chapterId, created=false, infoWritten=false, catalogWritten=false, oldInfo, oldCatalog;
 try{
  if(!root)throw Error('Chọn thư mục data trước khi lưu.');
  chapterId=el('new-chapter').value.trim();if(!/^[a-zA-Z0-9_-]+(?:\.[0-9]+)?$/.test(chapterId))throw Error('Mã chương không hợp lệ.');
  const rows=validate([...el('new-images').files]);
  busy=true;for(const x of el('chapter-form').querySelectorAll('button,input'))x.disabled=true;
  comic=await root.getDirectoryHandle(comicId);oldInfo=await read(comic,'info.json');oldCatalog=await read(root,'comics.json');
  if(!Array.isArray(oldInfo.chapters)||!Array.isArray(oldCatalog)||!oldCatalog.some(c=>c.id===comicId))throw Error('Metadata không hợp lệ.');
  if(oldInfo.chapters.some(c=>String(c.id)===chapterId))throw Error('Chương đã tồn tại trong metadata.');
  for await(const [name] of comic.entries())if(name.toLowerCase()===chapterId.toLowerCase())throw Error('Thư mục chương đã tồn tại. Không ghi đè.');
  // Decode before creating a chapter; do not resize or recompress original bytes.
  for(const row of rows){const header=new Uint8Array(await row.file.slice(0,3).arrayBuffer());if(header[0]!==255||header[1]!==216||header[2]!==255)throw Error('Không phải JPEG: '+row.file.name);const bitmap=await createImageBitmap(row.file);bitmap.close();}
  const dir=await comic.getDirectoryHandle(chapterId,{create:true});created=true;
  for(let i=0;i<rows.length;i++){status(`Đang lưu ${i+1}/${rows.length} ảnh...`);await write(dir,rows[i].name,rows[i].file);}
  const info={...oldInfo,chapters:[...oldInfo.chapters,{id:chapterId,title:el('new-title').value.trim(),pageCount:rows.length,pages:rows.map(r=>r.name)}]};
  info.chapters.sort((a,b)=>String(a.id).localeCompare(String(b.id),undefined,{numeric:true}));
  const catalog=oldCatalog.map(c=>c.id===comicId?{...c,chapterCount:info.chapters.length,updatedAt:new Date().toLocaleDateString('sv-SE')}:c);
  await write(comic,'info.json',JSON.stringify(info,null,2)+'\n');infoWritten=true;
  await write(root,'comics.json',JSON.stringify(catalog,null,2)+'\n');catalogWritten=true;
  status('Đã lưu chương. Đang tải lại danh sách...');location.reload();
 }catch(err){let rollback=true;if(created){try{if(catalogWritten)await write(root,'comics.json',JSON.stringify(oldCatalog,null,2)+'\n');if(infoWritten)await write(comic,'info.json',JSON.stringify(oldInfo,null,2)+'\n');await comic.removeEntry(chapterId,{recursive:true});}catch{rollback=false;}}status(err.message+(rollback?'':'\nKhông thể hoàn tác hoàn toàn; kiểm tra thư mục và JSON trước khi thử lại.'));}
 finally{busy=false;for(const x of el('chapter-form').querySelectorAll('button,input'))x.disabled=false;}
};
})();
