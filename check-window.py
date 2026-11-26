from pathlib import Path
import json,struct,subprocess

def read(archive,name):
 with archive.open('rb') as f:
  _,b,_,d=struct.unpack('<4I',f.read(16));n=json.loads(f.read(d))
  for part in name.split('/'):n=n['files'][part]
  f.seek(8+b+int(n['offset']));return f.read(n['size']).decode()
base=Path.home()/'.local/share'
s=read(base/'claude-liquid-glass/6.28899.6/app/resources/app.asar','.vite/build/index.chunk-DqepnCaA.js')
a=s.index('function claudeLiquidSurface(');b=s.index('var cDe=()=>!1;',a)
claude=s[a:b]
c0=s.index('(e=>oDe(new u.BrowserWindow(');c1=s.index(':{}})))',c0)+len(':{}})))')
construct=s[c0:c1]
t0=s.index('ao?.setBackgroundColor(process.platform');t1=s.index('t1i({signedIn:e})',t0)
theme=s[t0:t1].rstrip(',')
assert construct.count('BrowserWindow')==1 and 'transparent:!0' in construct
js='''const {EventEmitter}=require('node:events');const assert=require('node:assert/strict');
const writes=[];function web(){const w=new EventEmitter();w.insertCSS=(css)=>{writes.push(css);return Promise.resolve('key')};return w;}
const u={BrowserWindow:class{constructor(options){this.options=options;this.webContents=web()}},WebContentsView:class{constructor(options){this.options=options;this.webContents=web()}}};
let ao,B,HEe,go;const Tr={MAIN_WINDOW:1,CLAUDE_AI_WEB:2};const registered=[];function Er(w,type){registered.push(type)}function BEe(){}const M={info(){}};
'''+claude+'''
const win='''+construct+'''({backgroundColor:'#ffffff',titleBarStyle:'hidden',opacity:0});let watched=0;const view=sDe({persistWhile:()=>true,keepRotatingWhile:()=>true,watch:()=>watched++},{ownFocusRule:true,webPreferences:{sandbox:false,contextIsolation:false,nodeIntegration:true}});
assert.equal(ao,win);assert.equal(win.options.transparent,true);assert.equal(win.options.backgroundColor,'#00000000');assert.equal(win.options.titleBarStyle,'hidden');assert.equal(win.options.opacity,0);assert.equal(view.options.webPreferences.sandbox,true);assert.equal(view.options.webPreferences.contextIsolation,true);assert.equal(view.options.webPreferences.nodeIntegration,false);assert.equal(view.options.webPreferences.focusOnNavigation,false);assert.equal(watched,1);
let applied;ao.setBackgroundColor=(c)=>{applied=c};const t='#191919';'''+theme+''';assert.equal(applied,'#00000000');
win.webContents.emit('did-finish-load');view.webContents.emit('did-finish-load');
assert.deepEqual(registered,[1,2]);assert.equal(writes.length,2);assert(writes[0].includes('background: transparent'));assert(writes[1].includes('[data-cds-dock-group]'));
console.log('Claude native window + shell/view hook smoke check passed.');'''
subprocess.run(['node'],input=js,text=True,check=True)
