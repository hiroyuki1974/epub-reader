from pathlib import Path
import sys
p=Path(sys.argv[1]); h=p/'index.html'; s=h.read_text(); w=(p/'sw.js').read_text()
def sub(old,new):
 global s
 assert s.count(old)==1,(old[:100],s.count(old));s=s.replace(old,new)
s=s.replace('4.4-PWA.1','4.4-PWA.2')
sub('</style>\n</head>', '''/* PWA.2: keep iOS system-bar fade away from reading text. */
html.ios-pwa #app.immersive{padding-top:max(calc(env(safe-area-inset-top) + 12px),calc(var(--readerSafeTop,env(safe-area-inset-top)) + var(--outerVerticalPull)));padding-bottom:max(env(safe-area-inset-bottom),calc(var(--readerSafeBottom,env(safe-area-inset-bottom)) + var(--outerVerticalPull)))}
#libraryHead h1 small{max-width:100%;overflow:hidden;text-overflow:ellipsis}
body[data-device="iphone"] #libraryHead h1 small{font-size:11px;white-space:normal}
body[data-device="iphone"] #libraryHead .libraryClock{font-size:13px}
body[data-device="iphone"] #libraryHead .libraryHeadControls{gap:5px}
body[data-device="iphone"] #libraryInfoMenu .libraryInfoPanel{position:fixed;top:calc(env(safe-area-inset-top) + 76px);right:10px;max-height:calc(100dvh - env(safe-area-inset-top) - env(safe-area-inset-bottom) - 90px)}
#readerMenu #quickLayoutDiagnosis{flex:0 0 auto;min-width:0;font-size:10px;min-height:32px;padding:5px 7px}
#readerMenu #quickTheme{flex:1 1 auto;min-width:0}
#pwa-status,#pwa-settings-status{font-size:12px;line-height:1.5;margin:5px 0;overflow-wrap:anywhere}
</style>
</head>''')
sub('<div id="pwa-status" role="status" style="font-size:11px;opacity:.75"></div>','')
sub('電子書籍リーダー v4.4-PWA.2</small></h1>','v4.4-PWA.2</small></h1>')
sub('<strong>本棚について</strong>','<strong>本棚について</strong><p id="pwa-status" role="status">オフライン状態を確認中</p><button id="libraryUpdateApp" class="subtle" type="button">アプリ更新</button>')
sub('iPhoneはSitecase、BOOXはChromeなどで、この同じHTMLを端末内から開けます。ChromeがローカルHTMLを開けない環境では他のHTMLビューアが必要です。端末間で本棚は同期しません。','ホーム画面から起動できる独立PWAです。書籍・読書位置はこの端末に保存し、端末間では同期しません。')
sub('>組版診断</button>','>組版診断</button>\n    <button type="button" id="quickTheme" aria-label="背景色を切り替える">背景：ベージュ</button>')
sub('<select id="pageDirection"><option value="left">','<select id="pageDirection"><option value="auto">組版に合わせる（推奨）</option><option value="left">')
sub('pageDirection:"left",pageAnimation:', 'pageDirection:"auto",pageAnimation:')
sub('settings={...settings,...saved};','settings={...settings,...saved};\n   if(!saved.pwaDirectionV2)settings.pageDirection="auto";')
sub('let activeLayout="vertical";', 'settings.pwaDirectionV2=true;\nlet activeLayout="vertical";\nfunction effectivePageDirection(){return settings.pageDirection==="auto"?(activeLayout==="horizontal"?"left":"right"):settings.pageDirection;}')
s=s.replace('settings.pageDirection==="right"','effectivePageDirection()==="right"')
sub('document.body.dataset.layout=activeLayout;', 'document.body.dataset.layout=activeLayout;\n updatePageDirectionUI();')
sub('document.body.dataset.theme=settings.theme;','document.body.dataset.theme=settings.theme;$("quickTheme").textContent="背景："+({beige:"ベージュ",white:"白",dark:"黒"}[settings.theme]||"ベージュ");document.querySelector(\'meta[name="theme-color"]\').content=getComputedStyle(document.body).getPropertyValue("--bg").trim();')
sub('$("quickLayoutDiagnosis").onclick=showLayoutDiagnosis;', '$("quickLayoutDiagnosis").onclick=showLayoutDiagnosis;\n$("quickTheme").onclick=()=>{const themes=["beige","white","dark"];settings.theme=themes[(themes.indexOf(settings.theme)+1)%themes.length];applySettings();};')
sub('<button class="subtle" id="closeSettings">完了</button>','<button class="subtle" id="closeSettings">完了</button>')
sub('<div id="settingsDeviceStatus"', '<div class="settingRow"><button class="subtle" id="updateApp" type="button">アプリ更新</button><span id="pwa-settings-status" role="status"></span></div>\n      <div id="settingsDeviceStatus"')
start=s.index('<script id="pwa-bootstrap">');end=s.index('</script>',start)+len('</script>')
s=s[:start]+'''<script id="pwa-bootstrap">
(() => {
  if ((navigator.standalone || matchMedia('(display-mode: standalone)').matches) && (/iPhone|iPad|iPod/i.test(navigator.userAgent) || (navigator.platform==='MacIntel' && navigator.maxTouchPoints>1))) document.documentElement.classList.add('ios-pwa');
  const buttons=[document.getElementById('updateApp'),document.getElementById('libraryUpdateApp')];
  const show=(msg)=>{for(const id of ['pwa-status','pwa-settings-status'])document.getElementById(id).textContent=msg;};
  if (!('serviceWorker' in navigator) || !window.isSecureContext){show('更新機能を利用できません');buttons.forEach(b=>b.disabled=true);return;}
  let reg,applying=false;
  const inspect=()=>{if(reg.waiting&&navigator.serviceWorker.controller)show('新版あり：アプリ更新を押してください');};
  navigator.serviceWorker.addEventListener('controllerchange',()=>{if(applying)location.reload();});
  const watch=worker=>{if(!worker)return;worker.addEventListener('statechange',()=>{if(worker.state==='installed')inspect();if(worker.state==='redundant')show('更新取得失敗：現在の版を維持');});};
  const registered=navigator.serviceWorker.register('./sw.js',{updateViaCache:'none'}).then(r=>{reg=r;inspect();watch(r.installing);r.addEventListener('updatefound',()=>watch(r.installing));return r;});
  registered.catch(()=>show('オフライン準備失敗：オンラインで再起動'));
  navigator.serviceWorker.ready.then(()=>{if(reg&&!reg.waiting)show('オフライン起動準備済み');});
  async function update(){
    if(applying)return;
    buttons.forEach(b=>b.disabled=true);show('更新を確認中…');
    try{
      if(!navigator.onLine)throw Error('オンラインで更新してください');
      const r=await registered;await r.update();
      if(r.installing){const worker=r.installing;await new Promise((resolve,reject)=>{const check=()=>{if(worker.state==='installed'||worker.state==='activated')resolve();else if(worker.state==='redundant')reject(Error('更新取得失敗'));};worker.addEventListener('statechange',check);check();});}
      if(!r.waiting){show('最新版です');return;}
      if(typeof busy!=='undefined'&&(busy||turnBusy||libraryImporting)){show('読書・取り込み処理の終了後に再試行してください');return;}
      if(typeof savePos==='function')savePos();
      applying=true;show('更新を適用中…');r.waiting.postMessage({type:'APPLY_UPDATE'});
    }catch(e){show(e.message+'（現在の版を維持）');}
    finally{if(!applying)buttons.forEach(b=>b.disabled=false);}
  }
  buttons.forEach(b=>b.addEventListener('click',update));
  registered.then(r=>{r.update().catch(()=>{});window.addEventListener('online',()=>r.update().catch(()=>{}));}).catch(()=>{});
  if(navigator.storage&&navigator.storage.persist)navigator.storage.persist().catch(()=>{});
})();
</script>'''+s[end:]
h.write_text(s);(p/'sw.js').write_text(w.replace('4.4-PWA.1','4.4-PWA.2')+"\nself.addEventListener('message',event=>{if(event.data?.type==='APPLY_UPDATE')event.waitUntil(self.skipWaiting());});\n")
