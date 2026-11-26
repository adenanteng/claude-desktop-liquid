"""Check theme changes in Chromium without opening the personal app profile."""
from pathlib import Path
import subprocess
import tempfile

css = (Path(__file__).parent / 'glass.css').read_text()
with tempfile.TemporaryDirectory(prefix='claude-glass-theme-') as directory:
    page = Path(directory) / 'test.html'
    page.write_text('''<!doctype html><style>
    [data-mode=light] { color-scheme: light; }
    [data-mode=dark] { color-scheme: dark; }
    .dframe-nav-scroll { background: light-dark(rgb(250,250,250), rgb(31,31,31)); }
    .bg-surface-2 { background: light-dark(rgb(255,255,255), rgb(25,25,25)); }
    [data-cds-dock-masked] [data-cds-dock-group] { background: rgb(25,25,25); }
    .dframe-content-inner::before { content: ""; background: rgb(25,25,25); }
    .rounded-composer { background: rgb(48,48,48); }
    :root { --tile-shell-ground: rgb(25,25,25); --engine-rail-solid: rgb(30,30,30); }
    .bg-page { background: var(--tile-shell-ground); }
    [data-tiles-viewport] .tiles-shell { background: var(--tile-shell-ground); }
    html[data-own-scroll-layers] .dframe-root:not([data-engine-backdrop-on]) [data-tiles-viewport] .tiles-shell .epitaxy-own-scroll-layer { background: var(--tile-shell-ground) local; }
    html[data-own-scroll-layers] .dframe-root:not([data-engine-backdrop-on]) [data-tiles-viewport] .tiles-shell .epitaxy-own-scroll-layer[data-autoscroll-container] > .min-h-full:before { content: ""; background: var(--tile-shell-ground); position: absolute; width: 2rem; inset-block: 0; inset-inline-end: 100%; }
    .dframe-root [data-pane-overlay] [data-session-rail-flat] { background-color: var(--engine-rail-solid); }
    [data-own-layer-gutter] { position: absolute; width: 32px; height: 100px; background: color(srgb .098 .098 .098); }
    [data-engine-backdrop-unseen]::after { content: ""; position: absolute; width: 100px; height: 44px; background: color(srgb .098 .098 .098); }
    [data-session-rail-flat] [data-rail-section] { background-color: rgb(40,40,40); }
    </style><style>''' + css + '''</style>
    <div id="root"><div class="cds-root contents"><div class="root"><div class="grid w-full overflow-hidden bg-surface-1">
    <aside class="dframe-sidebar"><div class="dframe-nav-scroll"><div data-testid="sidebar"><div class="sidebar-selected-row" style="background:rgb(48,48,48)"><span>Foreground</span></div></div></div></aside>
    <main class="dframe-content"><div class="dframe-content-inner"><div class="tiles-shell"><div><div>
    <div data-cds="Panel" role="region" class="bg-surface-2"><span>File list</span><button id="file-panel-action" style="background:rgb(80,90,100)">Action</button></div>
    </div></div><div><div class="cds-pane-ground bg-surface-2"><span>Session rail</span><button id="rail-action" style="background:rgb(90,100,110)">Action</button></div></div></div>
    <div data-cds="Panel" id="outside-tile-panel" class="bg-surface-2">Standalone panel</div>
    <section class="epitaxy-chat-panel"><div class="sticky bottom-0 bg-[var(--epitaxy-transcript-surface,var(--cds-surface-1))]" style="background:rgb(25,25,25)"><div class="group/approval-dock" style="background:rgb(25,25,25)"><section class="epitaxy-prompt" data-cds-dock-masked>
    <div data-cds-dock-group><div class="rounded-composer"><div contenteditable="true">Prompt</div></div></div>
    <button style="background:rgb(100,110,120)">Control</button></section></div></div></section></div><div class="dframe-root"><div data-tiles-viewport><div class="tiles-shell" id="scroll-shell"><div class="epitaxy-own-scroll-layer" data-autoscroll-container id="own-scroll"><div class="min-h-full" id="min-full" style="position:relative"><span>Transcript</span><div id="tool-card" style="background:rgb(48,48,48)">Tool card</div></div></div></div></div>
    <div data-own-layer-gutter id="gutter"></div><div data-engine-backdrop-unseen id="unseen"></div><div data-pane-overlay><div class="epitaxy-overlay-rail-shift bg-surface-2" data-epitaxy-rail-column data-session-rail-flat id="overlay-rail"><div data-rail-card class="bg-page" id="rail-card"><div data-rail-section id="rail-section"><button id="rail-env-action" style="background:rgb(90,100,110)">Env</button></div></div></div></div></div>
    <video></video></main></div></div></div></div>
    <script>
    document.documentElement.dataset.ownScrollLayers = '';
    const sidebar = document.querySelector('.dframe-sidebar');
    for (const theme of ['light', 'dark', 'light']) {
      document.documentElement.dataset.mode = theme;
      const expectedBody = theme === 'light' ? 'rgba(255, 255, 255, 0.5)' : 'rgba(36, 36, 36, 0.5)';
      const expectedSidebar = theme === 'light' ? 'rgba(245, 245, 245, 0.2)' : 'rgba(30, 30, 30, 0.2)';
      const expectedOpaquePanel = theme === 'light' ? 'rgb(255, 255, 255)' : 'rgb(25, 25, 25)';
      if (getComputedStyle(document.body).backgroundColor !== expectedBody ||
          getComputedStyle(sidebar).backgroundColor !== expectedSidebar ||
          getComputedStyle(document.querySelector('.dframe-nav-scroll')).backgroundColor !== 'rgba(0, 0, 0, 0)' ||
          getComputedStyle(document.querySelector('.sidebar-selected-row')).backgroundColor !== 'rgb(48, 48, 48)' ||
          getComputedStyle(document.querySelector('.sidebar-selected-row span')).opacity !== '1' ||
          getComputedStyle(sidebar.firstElementChild).opacity !== '1' ||
          getComputedStyle(document.querySelector('main')).backgroundColor !== 'rgba(0, 0, 0, 0)' ||
          getComputedStyle(document.querySelector('.epitaxy-prompt button')).backgroundColor !== 'rgb(100, 110, 120)' ||
          getComputedStyle(document.querySelector('.tiles-shell [data-cds="Panel"]')).backgroundColor !== 'rgba(0, 0, 0, 0)' ||
          getComputedStyle(document.querySelector('.tiles-shell [data-cds="Panel"] span')).opacity !== '1' ||
          getComputedStyle(document.querySelector('.cds-pane-ground')).backgroundColor !== 'rgba(0, 0, 0, 0)' ||
          getComputedStyle(document.querySelector('.cds-pane-ground span')).opacity !== '1' ||
          getComputedStyle(document.querySelector('#rail-action')).backgroundColor !== 'rgb(90, 100, 110)' ||
          getComputedStyle(document.querySelector('#outside-tile-panel')).backgroundColor !== expectedOpaquePanel ||
          getComputedStyle(document.querySelector('#file-panel-action')).backgroundColor !== 'rgb(80, 90, 100)' ||
          getComputedStyle(document.querySelector('#own-scroll')).backgroundColor !== 'rgba(0, 0, 0, 0)' ||
          getComputedStyle(document.querySelector('#min-full'), '::before').backgroundColor !== 'rgba(0, 0, 0, 0)' ||
          getComputedStyle(document.querySelector('#tool-card')).backgroundColor !== 'rgb(48, 48, 48)' ||
          getComputedStyle(document.querySelector('#gutter')).backgroundColor !== 'rgba(0, 0, 0, 0)' ||
          getComputedStyle(document.querySelector('#unseen'), '::after').backgroundColor !== 'rgba(0, 0, 0, 0)' ||
          getComputedStyle(document.querySelector('#overlay-rail')).backgroundColor !== 'rgba(0, 0, 0, 0)' ||
          getComputedStyle(document.querySelector('#rail-card')).backgroundColor !== 'rgba(0, 0, 0, 0)' ||
          getComputedStyle(document.querySelector('#rail-section')).backgroundColor !== 'rgba(0, 0, 0, 0)' ||
          getComputedStyle(document.querySelector('#rail-env-action')).backgroundColor !== 'rgb(90, 100, 110)' ||
          getComputedStyle(document.querySelector('video')).opacity !== '1' ||
          getComputedStyle(document.querySelector('.tiles-shell')).backgroundColor !== 'rgba(0, 0, 0, 0)' ||
          getComputedStyle(document.querySelector('.root > .grid')).backgroundColor !== 'rgba(0, 0, 0, 0)' ||
          getComputedStyle(document.querySelector('[data-testid=sidebar]')).backgroundColor !== 'rgba(0, 0, 0, 0)' ||
          getComputedStyle(document.querySelector('[data-cds-dock-group]')).backgroundColor !== 'rgba(0, 0, 0, 0)' ||
          getComputedStyle(document.querySelector('.rounded-composer')).backgroundColor !== 'rgb(48, 48, 48)' ||
          getComputedStyle(document.querySelector('.sticky.bottom-0')).backgroundColor !== 'rgba(0, 0, 0, 0)' ||
          getComputedStyle(document.querySelector('[class~="group/approval-dock"]')).backgroundColor !== 'rgba(0, 0, 0, 0)' ||
          getComputedStyle(document.querySelector('.dframe-content-inner'),'::before').backgroundColor !== 'rgba(0, 0, 0, 0)') {
        throw new Error('Incorrect background or foreground opacity in ' + theme);
      }
    }
    document.body.textContent = 'THEME_CHECK_PASSED';
    </script>''')
    result = subprocess.run([
        '/opt/google/chrome/chrome', '--headless', '--no-sandbox', '--disable-gpu',
        '--no-first-run', '--disable-background-networking',
        '--user-data-dir=' + directory + '/profile', '--dump-dom', page.as_uri(),
    ], capture_output=True, text=True, timeout=30, check=True)
    assert '<body>THEME_CHECK_PASSED</body>' in result.stdout, result.stdout
print('Light → dark → light: 50% base, 20% sidebar, clear wrappers, and solid controls/media passed.')
