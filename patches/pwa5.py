from pathlib import Path
import sys
p=Path(sys.argv[1]); h=p/'index.html'; sw=p/'sw.js'
s=h.read_text(encoding='utf-8'); w=sw.read_text(encoding='utf-8')
def sub(old,new):
 global s
 assert s.count(old)==1,(old[:100],s.count(old))
 s=s.replace(old,new)
assert 'name="epub-reader-pwa-version" content="4.4-PWA.4"' in s
sub('書籍・読書位置はこの端末に保存し、端末間では同期しません。','本棚・読書位置はこの端末に保存し、端末間では同期しません。BOOXでは外部ファイルを直接参照します。')
sub('    <p id="libraryFolderHint"','    <p id="externalShelfStatus" role="status" hidden style="font-size:12px;margin:6px 2px;line-height:1.5"></p>\n    <p id="libraryFolderHint"')
sub('function dbWritePair(blobRecord,meta){return new Promise((resolve,reject)=>{\n const tx=libraryDb.transaction(["books","catalog"],"readwrite");\n tx.objectStore("books").put(blobRecord);tx.objectStore("catalog").put(meta);', '''function dbWritePair(blobRecord,meta){return new Promise((resolve,reject)=>{
 const tx=libraryDb.transaction(["books","catalog"],"readwrite");
 try{tx.objectStore("books").put(blobRecord);tx.objectStore("catalog").put(meta)}
 catch(e){try{tx.abort()}catch{};reject(e);return}''')
sub('function shelfStatus(){\n $("libraryStorage").textContent=libraryDurable\n ?"保存領域：利用可能。検索用目録とEPUB本体をこのブラウザ内に保存します。再起動後にも残るかは実機で確認してください。別アプリ・別端末とは共有されません。"', '''function shelfStatus(){
 configureExternalShelf();
 const copied=libraryRows.filter(r=>!r.externalRef), linked=libraryRows.filter(r=>r.externalRef);
 $("libraryStorage").textContent=libraryDurable
 ?`保存領域：利用可能。外部参照 ${linked.length}冊／本体コピー ${copied.length}冊（EPUB容量 約${copied.length?formatBytes(copied.reduce((n,r)=>n+(r.size||0),0)):"0MB"}）。別端末とは共有されません。`''')
sub('shelfStatus();libraryRows=libraryRows.filter(r=>!deletedShelfIds.has(r.id));renderRecentShelf();renderShelf(true);','libraryRows=libraryRows.filter(r=>!deletedShelfIds.has(r.id));shelfStatus();renderRecentShelf();renderShelf(true);')
sub('function requestFolderUpdate(){\n if(libraryImporting)return;','function requestFolderUpdate(){\n if(libraryImporting)return;\n if(externalShelfMode()){void chooseExternalShelf(true);return;}')
sub('$("importFiles").onclick=()=>{if(!libraryImporting)openFilePicker()};','$("importFiles").onclick=()=>{if(!libraryImporting){if(externalShelfMode())void chooseExternalShelf(false);else openFilePicker()}};')
sub('async function importShelf(files){\n if(libraryImporting||libraryResetting)return;', '''async function importShelf(files){
 if(libraryImporting||libraryResetting)return;
 if(externalShelfMode()){$("libraryImportProgress").textContent="BOOXでは本体コピーを行いません。外部EPUBを指定してください。";return;}''')
sub(' async function openShelfBook(id){\n  if(deletedShelfIds.has(id))return;', ''' async function openShelfBook(id){
  if(libraryImporting||deletedShelfIds.has(id))return;''')
sub('  const data=libraryDurable?await dbOne("books","readonly",s=>s.get(id)):temporaryLibrary.get(id);\n  if(!data||!data.blob)throw Error("本棚の書籍データがありません");\n  if(!data.blob.size||(data.size>0&&data.blob.size!==data.size))\n   throw Error("書籍本体が空か不完全です。最新版で同じEPUBフォルダを選び直すと修復できます。元のEPUBは削除しないでください。");\n  const file={name:data.filename,size:data.size,lastModified:data.mtime,arrayBuffer:()=>data.blob.arrayBuffer()};', '''  // A persisted handle is loaded with the lightweight catalog. Ask permission
  // directly from the book tap, before any IndexedDB await (as in Mogomogo).
  let data,file;
  if(r.externalRef){
   await authorizeExternal(r.externalRef);
   file=await externalFile(r.externalRef);
   if(file.name!==r.filename||file.size!==r.size||file.lastModified!==r.externalMtime){
    if(file.name!==r.filename||file.size!==r.size||await digestEPUB(file)!==r.externalDigest)throw Error("外部EPUBが変更されました。同じフォルダまたはファイルを再指定してください。");
   }
   data=r;
  }else{
   data=libraryDurable?await dbOne("books","readonly",s=>s.get(id)):temporaryLibrary.get(id);
   if(!data||!data.blob)throw Error("本棚の書籍データがありません");
   if(!data.blob.size||(data.size>0&&data.blob.size!==data.size))
    throw Error("書籍本体が空か不完全です。同じEPUBを再指定してください。元のEPUBは削除しないでください。");
   file={name:data.filename,size:data.size,lastModified:data.mtime,arrayBuffer:()=>data.blob.arrayBuffer()};
  }''')
# Prevent stale UI actions from racing a migration.
sub('async function deleteShelfBook(r){\n if(deletedShelfIds.has(r.id))return;','async function deleteShelfBook(r){\n if(libraryImporting||deletedShelfIds.has(r.id))return;')
sub(' mark.addEventListener("click",async()=>{\n  if(r.finished)', ' mark.addEventListener("click",async()=>{\n  if(libraryImporting)return;\n  if(r.finished)')
sub('function scheduleCatalogProgressSave(){\n if(!lastFileKey||!book)return;','function scheduleCatalogProgressSave(){\n if(libraryImporting||!lastFileKey||!book)return;')
# External refs are plain structured-cloneable metadata; no DB upgrade needed.
# Use directory handles where supported; same API as Mogomogo for individual files.
code=r'''
// PWA.5: direct external EPUB access. Never persist File/Blob in this path.
function externalShelfMode(){return /Android|BOOX|ONYX/i.test(navigator.userAgent||"")||navigator.userAgentData?.platform==="Android";}
function configureExternalShelf(){
 const active=externalShelfMode();
 $("externalShelfStatus").hidden=!active;
 if(!active)return;
 $("importFolder").textContent="外部フォルダを指定";
 $("importFiles").textContent="外部EPUBを指定";
 const linked=libraryRows.filter(r=>r.externalRef).length,copied=libraryRows.length-linked;
 const unsupported=typeof window.showOpenFilePicker!=="function"&&typeof window.showDirectoryPicker!=="function";
 $("externalShelfStatus").textContent=unsupported?"このブラウザは外部ファイル参照に非対応です。本体コピーは行いません。Chromeを確認してください。":`外部参照 ${linked}冊／本体コピー ${copied}冊。${copied?"同じ原本を指定すると一致する本を直接参照へ移行します。":"EPUB本体はコピーしません。"}`;
}
async function authorizeExternal(ref){
 try{if(await ref.handle.requestPermission({mode:"read"})!=="granted")throw Error("アクセスが許可されませんでした");}
 catch(e){throw Error("外部メモリへのアクセスを許可してください。解消しない場合は外部EPUBを再指定してください。 "+e.message);}
}
async function externalFile(ref){
 try{
  let handle=ref.handle;
  if(ref.path?.length){for(const dir of ref.path.slice(0,-1))handle=await handle.getDirectoryHandle(dir);handle=await handle.getFileHandle(ref.path.at(-1));}
  return await handle.getFile();
 }catch(e){throw Error("外部メモリ上のEPUBを開けません。SDカードの接続を確認するか、原本を再指定してください。 "+e.message);}
}
async function digestEPUB(file){return Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",await file.arrayBuffer())),b=>b.toString(16).padStart(2,"0")).join("");}
async function* walkExternal(root,dir=root,path=[]){
 for await(const entry of dir.values()){
  if(libraryCancelRequested)return;
  if(entry.kind==="directory")yield* walkExternal(root,entry,[...path,entry.name]);
  else if(entry.kind==="file"&&/\.epub$/i.test(entry.name))yield {ref:{handle:root,path:[...path,entry.name]},folder:[root.name,...path].join("/"),filename:entry.name};
 }
}
async function chooseExternalShelf(folderWanted){
 if(libraryImporting||libraryResetting)return;
 if(!libraryDurable){$("libraryImportProgress").textContent="本棚の永続保存領域を利用できません。コピーや移行は行いません。";return;}
 let entries;
 try{
  if(folderWanted&&typeof window.showDirectoryPicker==="function"){
   const root=await window.showDirectoryPicker({mode:"read"});
   entries=walkExternal(root);
  }else if(typeof window.showOpenFilePicker==="function"){
   const handles=await window.showOpenFilePicker({multiple:true});
   const epubs=handles.filter(h=>/\.epub$/i.test(h.name));
   // Existing books retain their original folder. New entries can be grouped
   // under a user-selected label when the browser exposes only file handles.
   let folder="読み込んだ本";
   if(epubs.some(h=>!libraryRows.some(r=>r.filename===h.name))){
    const label=prompt("新しい本の本棚フォルダ名（既存の本は分類を維持）",lastSelectedFolder||folder);
    if(label===null)return;folder=label.trim()||folder;
   }
   entries=epubs.map(h=>({ref:{handle:h,path:[]},folder,filename:h.name}));
  }else if(typeof window.showDirectoryPicker==="function"){
   const root=await window.showDirectoryPicker({mode:"read"});entries=walkExternal(root);
  }else throw Error("外部参照に非対応です。本体コピーは行いません。");
 }catch(e){if(e.name!=="AbortError")$("libraryImportProgress").textContent="外部メモリを指定できませんでした："+e.message;return;}
 await registerExternalShelf(entries);
}
async function registerExternalShelf(entries){
 if(libraryImporting||libraryResetting||!libraryDurable)return;
 libraryImporting=true;libraryCancelRequested=false;
 clearTimeout(catalogSaveTimer);clearTimeout(importInfoTimer);clearTimeout(folderHintTimer);
 $("importFolder").disabled=true;$("importFiles").disabled=true;$("libraryClose").disabled=true;
 $("libraryList").inert=true;$("libraryRecent").inert=true;
 $("libraryCancel").hidden=false;$("libraryCancel").disabled=false;
 $("libraryImportBar").hidden=false;
 let count=0,added=0,migrated=0,relinked=0,failed=0,ambiguous=0;
 try{
  for await(const entry of entries){
   if(libraryCancelRequested)break;
   count++;$("libraryImportProgress").textContent=`外部EPUBを確認中 ${count}冊（移行${migrated}冊・追加${added}冊）`;
   try{
    const file=await externalFile(entry.ref);
    if(!/\.epub$/i.test(file.name)||file.name!==entry.filename||!file.size||file.size>110*1024*1024)throw Error("対象外またはサイズ不正");
    const sha=await digestEPUB(file);
    const candidates=libraryRows.filter(r=>r.filename===file.name&&r.size===file.size);
    let matches=[];
    for(const row of candidates){
     if(row.externalRef){if(row.externalDigest===sha)matches.push(row);continue;}
     const saved=await dbOne("books","readonly",store=>store.get(row.id));
     if(saved?.blob?.size===file.size&&await digestEPUB(saved.blob)===sha)matches.push(row);
    }
    // Prefer the matching directory if duplicate filenames/content exist.
    if(matches.length>1){const sameFolder=matches.filter(r=>r.folder===entry.folder);if(sameFolder.length===1)matches=sameFolder;}
    if(matches.length>1){ambiguous++;continue;}
    const prior=matches[0]||null;
    const id=prior?.id||shelfKey(file.name,file.size,file.lastModified,entry.folder);
    // An ID collision with different bytes must never replace an existing book.
    if(!prior&&libraryRows.some(r=>r.id===id)){ambiguous++;continue;}
    const metadata=prior||await scanEPUBMetadata(file);
    const meta={...metadata,id,filename:file.name,folder:prior?.folder||entry.folder,size:file.size,mtime:prior?.mtime??file.lastModified,
     importedAt:prior?.importedAt||Date.now(),lastReadAt:prior?.lastReadAt||0,progress:prior?.progress||0,finished:!!prior?.finished,metadataScanned:true,
     externalRef:entry.ref,externalDigest:sha,externalMtime:file.lastModified};
    // The replacement and catalog are committed atomically; no EPUB blob in
    // either record. Failed writes leave existing copied books unchanged.
    await dbWritePair({...meta},meta);
    if(prior){if(prior.externalRef)relinked++;else migrated++;Object.assign(prior,meta);}
    else{added++;libraryRows.push(meta);}
    deletedShelfIds.delete(id);
   }catch(e){console.warn("外部EPUB登録失敗",entry.filename,e);failed++;}
   if(count%5===0)await new Promise(resolve=>setTimeout(resolve,0));
  }
 }catch(e){console.warn("外部フォルダ取得失敗",e);failed++;}
 finally{
  libraryImporting=false;$("importFolder").disabled=false;$("importFiles").disabled=false;$("libraryClose").disabled=!book;
  $("libraryList").inert=false;$("libraryRecent").inert=false;$("libraryCancel").hidden=true;$("libraryCancel").disabled=false;
 }
 await refreshShelf();
 $("libraryImportProgress").textContent=`${libraryCancelRequested?"中断":"外部参照登録完了"}：新規${added}冊・本体コピー解除${migrated}冊・再接続${relinked}冊・照合保留${ambiguous}冊・失敗${failed}冊。未照合の本は変更していません。`;
}
'''
sub('function requestFolderUpdate(){',code+'\nfunction requestFolderUpdate(){')
s=s.replace('4.4-PWA.4','4.4-PWA.5')
assert w.count("'4.4-PWA.4'")==1;w=w.replace("'4.4-PWA.4'","'4.4-PWA.5'")
h.write_text(s,encoding='utf-8');sw.write_text(w,encoding='utf-8')
