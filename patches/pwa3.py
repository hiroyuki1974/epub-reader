from pathlib import Path
import sys

p=Path(sys.argv[1]); h=p/'index.html'; sw=p/'sw.js'
s=h.read_text(encoding='utf-8'); w=sw.read_text(encoding='utf-8')
assert 'name="epub-reader-pwa-version" content="4.4-PWA.2"' in s
old='/* PWA.2: keep iOS system-bar fade away from reading text. */\nhtml.ios-pwa #app.immersive{padding-top:max(calc(env(safe-area-inset-top) + 12px),calc(var(--readerSafeTop,env(safe-area-inset-top)) + var(--outerVerticalPull)));padding-bottom:max(env(safe-area-inset-bottom),calc(var(--readerSafeBottom,env(safe-area-inset-bottom)) + var(--outerVerticalPull)))}'
new='''/* PWA.3: provide a solid sampled top-edge color without painting over text. */
#iosTopEdgeColor{display:none}
@supports (-webkit-touch-callout:none){
 html.ios-pwa #iosTopEdgeColor{display:block;position:fixed;top:0;left:0;right:0;height:11px;z-index:2147483647;pointer-events:none;background-color:var(--bg);-webkit-background-clip:text;background-clip:text}
}
/* Remove PWA.2 extra top clearance; retain existing bottom protection. */
html.ios-pwa #app.immersive{padding-bottom:max(env(safe-area-inset-bottom),calc(var(--readerSafeBottom,env(safe-area-inset-bottom)) + var(--outerVerticalPull)))}'''
assert s.count(old)==1;s=s.replace(old,new)
old='<body data-theme="beige" data-eink="no" data-device="iphone">\n<div id="app" class="immersive">'
new='<body data-theme="beige" data-eink="no" data-device="iphone">\n<div id="iosTopEdgeColor" aria-hidden="true"></div>\n<div id="app" class="immersive">'
assert s.count(old)==1;s=s.replace(old,new)
s=s.replace('4.4-PWA.2','4.4-PWA.3')
assert w.count("'4.4-PWA.2'")==1;w=w.replace("'4.4-PWA.2'","'4.4-PWA.3'")
h.write_text(s,encoding='utf-8');sw.write_text(w,encoding='utf-8')
