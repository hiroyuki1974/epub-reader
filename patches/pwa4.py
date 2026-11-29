from pathlib import Path
import sys
p=Path(sys.argv[1]); h=p/'index.html'; sw=p/'sw.js'
s=h.read_text(encoding='utf-8'); w=sw.read_text(encoding='utf-8')
def sub(old,new):
 global s
 assert s.count(old)==1,(old[:100],s.count(old))
 s=s.replace(old,new)
assert 'name="epub-reader-pwa-version" content="4.4-PWA.3"' in s
sub('// New folders start collapsed. A user can unfold one without loading thousands of book rows.','// Closed folders do not render book rows; opened folders render all matching books.')
sub('let expandedFolders=new Set(),folderDisplayLimits=new Map();','let expandedFolders=new Set();')
sub('// Each folder paginates independently, so expanding a late folder always works.','// Render every matching book in each opened folder; closed folders stay lightweight.')
sub('''     const limit=folderDisplayLimits.get(name)||LIB_BATCH_SIZE,displayed=Math.min(rows.length,limit);
     for(const row of rows.slice(0,displayed)){section.append(bookRow(row));shown++}
     if(displayed<rows.length){
      const more=document.createElement("button");more.type="button";more.className="libraryFolderMore";
      more.textContent=`さらに${Math.min(LIB_BATCH_SIZE,rows.length-displayed)}冊（残り${rows.length-displayed}冊）`;
      more.addEventListener("click",()=>{folderDisplayLimits.set(name,limit+LIB_BATCH_SIZE);renderShelf(false)});
      section.append(more);
     }''','''     for(const row of rows){section.append(bookRow(row));shown++}''')
sub('expandedFolders.clear();folderDisplayLimits.clear();','expandedFolders.clear();')
assert 'folderDisplayLimits' not in s
s=s.replace('4.4-PWA.3','4.4-PWA.4')
assert w.count("'4.4-PWA.3'")==1;w=w.replace("'4.4-PWA.3'","'4.4-PWA.4'")
h.write_text(s,encoding='utf-8');sw.write_text(w,encoding='utf-8')
