from pathlib import Path
import json,struct,subprocess

def read(archive,name):
 with archive.open('rb') as f:
  _,b,_,d=struct.unpack('<4I',f.read(16));n=json.loads(f.read(d))
  for part in name.split('/'):n=n['files'][part]
  f.seek(8+b+int(n['offset']));return f.read(n['size']).decode()
base=Path.home()/'.local/share'
s=read(base/'claude-liquid-glass/4.16336.0/app/resources/app.asar','.vite/build/index.chunk-TuGbd4ew.js')
a=s.index('function claudeLiquidSurface(');b=s.index('async function xo(',a)
claude=s[a:b]
js='''const {EventEmitter}=require('node:events');const assert=require('node:assert/strict');
const writes=[];function web(){const w=new EventEmitter();w.insertCSS=(css)=>{writes.push(css);return Promise.resolve('key')};return w;}
const u={BrowserWindow:class{constructor(options){this.options=options;this.webContents=web()}},WebContentsView:class{constructor(options){this.options=options;this.webContents=web()}}};
let V,H,mwe;const Li={MAIN_WINDOW:1,CLAUDE_AI_WEB:2};const registered=[];function zi(w,type){registered.push(type)}function fwe(){}
'''+claude+'''
const win=kwe({backgroundColor:'#ffffff'});const view=Awe({webPreferences:{sandbox:true}});
assert.equal(win.options.transparent,true);assert.equal(win.options.backgroundColor,'#00000000');assert.equal(view.options.webPreferences.sandbox,true);
win.webContents.emit('did-finish-load');view.webContents.emit('did-finish-load');
assert.deepEqual(registered,[1,2]);assert.equal(writes.length,2);assert(writes[0].includes('background: transparent'));assert(writes[1].includes('[data-cds-dock-group]'));
console.log('Claude native window + shell/view hook smoke check passed.');'''
subprocess.run(['node'],input=js,text=True,check=True)
