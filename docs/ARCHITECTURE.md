# Architecture and visual contract

Read [MAINTAINER.md](MAINTAINER.md) for operating procedures and [ASAR-INSPECTION.md](ASAR-INSPECTION.md) for inspection tools. The native symbol map below describes **Claude 6.28899.6**, not stable public APIs.

## 1. Purpose and ownership

This integration makes application backgrounds translucent before Electron flattens the scene. Text, icons, images, video, and filled controls retain their own opacity. Whole-window compositor opacity cannot provide that distinction because it acts on the final texture.

| Layer | Responsibility |
| --- | --- |
| Electron native main window | Alpha-capable surface and clear native background, including theme changes |
| Local main-window renderer | Transparent shell beneath the embedded Claude web view |
| Claude web view | One 50% theme-aware base, extra 20% sidebar tint, clear structural/composer wrappers |
| Hyprland / [Hyprglass Liquid](https://github.com/adenanteng/hyprglass-liquid) | Backdrop blur/refraction and external glass rim |

The application patch does not install the compositor or change GTK/Noctalia configuration. It does not implement glass optics itself or change account/provider behavior.

## 2. Source map

| File | Responsibility |
| --- | --- |
| [prepare.py](../prepare.py) | Inspect supported archive, patch native hooks, embed both styles, copy/rebuild/verify runtime |
| [shell.css](../shell.css) | Clear the local native window's page and boot placeholder |
| [glass.css](../glass.css) | Theme-aware web-view material, structural fills, sidebar, composer regressions |
| [launch.sh](../launch.sh) | Fingerprint fallback, user flags, Wayland backend selection, exec |
| [install.py](../install.py) | Install recorded launcher and desktop overrides, preserve three desktop actions/entries |
| [rollback.py](../rollback.py), [rollback.sh](../rollback.sh) | Guard restoration of earlier launcher state |
| [check-window.py](../check-window.py) | Execute extracted native code under Node/Electron stubs |
| [check-theme.py](../check-theme.py) | Theme/foreground/wrapper/old-chat CSS regression fixture |
| [check-install.py](../check-install.py) | Disposable-home launcher/action/rollback regression fixture |

The scripts use Python's standard library and installed Node. The theme fixture uses local Chrome. There is no npm dependency tree or vendored application code in this integration.

## 3. Two renderer documents require two styles

```mermaid
flowchart BT
    A[Hyprglass processed desktop backdrop] --> B[Transparent BrowserWindow]
    B --> C[Local shell: shell.css, no base fill]
    C --> D[Claude WebContentsView: glass.css]
    D --> E[One 50 percent body base]
    E --> F[Sidebar adds one 20 percent tint]
    E --> G[Application content and solid rounded composer]
```

Claude's native window hosts a local shell and an embedded `WebContentsView`. Styling only the shell leaves the web page opaque. Painting a 50% base in both documents produces `1 - (1 - 0.5)^2 = 0.75` combined opacity before other fills, making the result look dirty and too dark.

`shell.css` therefore clears `html`, `body`, `#root`, and `#boot-placeholder-sidebar`. It never adds a second base. The embedded view's `glass.css` owns the one base. The sidebar overlay is RGB `(245,245,245)` in light mode or `(30,30,30)` in dark mode at 20% alpha; over the 50% base its combined alpha is about 60%.

This deliberate split must survive future frame/web-view changes. Do not merge the styles into one universal base applied to both renderers.

## 4. Native patch map for 6.28899.6

System archive: `/usr/lib/claude-desktop/resources/app.asar`.

The main entry is `.vite/build/index.pre.js`, which loads the app's index/chunk chain. The inspected patched chunk is:

```text
.vite/build/index.chunk-DqepnCaA.js
```

| Current anchor | Existing behavior | Integration change |
| --- | --- | --- |
| `(e=>oDe(new u.BrowserWindow(e)))` | Create the main native window from the assembled options and register it | Spread original options; Linux overrides only `transparent` and clear `backgroundColor` |
| `ao?.setBackgroundColor(t),t1i({signedIn:e})` | Refresh native background during theme/account state update | Use `#00000000` on Linux; retain original `t` elsewhere and the following state update |
| `function oDe(e){return ao=e,Er(ao.webContents,Tr.MAIN_WINDOW),BEe(ao),ao}` | Store/register the main window and continue original setup | Define `claudeLiquidSurface(w,kind)` before it and register the shell CSS listener between registration and `BEe` |
| `Er(r,Tr.CLAUDE_AI_WEB,{persistWhile:e.persistWhile,keepRotatingWhile:e.keepRotatingWhile}),e.watch(r)` | Register embedded web contents and lifetime watcher | Register view CSS listener between registration and watcher |

`claudeLiquidSurface` returns immediately outside Linux. On each `did-finish-load` it calls `insertCSS` with user-origin CSS, selecting `shell.css` for `kind === "shell"` and `glass.css` for the view. Rejected injection is logged. It contains no DOM probe, debugger, or network request.

Current symbols: `u` is the Electron alias, `ao` the main BrowserWindow, `B` the WebContentsView, `r` its web contents, `Er` the original registration function, `Tr` registration identities, and `BEe` original follow-up window setup. These names change across builds.

The embedded view constructor currently has signature `sDe(e,{ownFocusRule:t,webPreferences:n})`. The existing app spreads preferences and then enforces:

- `sandbox: true`;
- `contextIsolation: true`;
- `nodeIntegration: false`;
- `focusOnNavigation: false` when the original own-focus rule requires it.

The registration's `persistWhile` and `keepRotatingWhile`, plus `e.watch(r)`, preserve lifetime behavior. **Do not replace the constructor with an older version or remove these options to make a hook fit.** The patch adds a listener to existing contents; it leaves these mechanisms intact. The app already clears the main view's own background in the inspected build.

The native smoke test deliberately supplies unsafe input preferences, then checks the original constructor still forces the safer values. It also checks focus/lifetime handling and two CSS injections. This tests the extracted patched functions, not the complete application or every security boundary.

## 5. Renderer CSS map

| Target | Required result |
| --- | --- |
| `html` | Transparent and supports light/dark color schemes |
| `html[data-mode]`, `html.dark/light`, `body.darkTheme/lightTheme` | Explicit application theme selects the proper material color |
| `body` | One white/dark-gray 50% base |
| `#root`, root-child wrappers, login/full-page wrappers | Clear structural background fills |
| `.root > .grid.bg-surface-1`, `.dframe-content`, `.tiles-shell` | Clear desktop frame/tile canvas fills introduced by the current layout |
| `.tiles-shell [data-cds="Panel"]` | Clear actual Files/panel surfaces through intervening layout wrappers; preserve nested control/content fills |
| `.tiles-shell .cds-pane-ground` | Clear the independently painted right-hand session rail surface |
| `#claude-sidebar`, sidebar test IDs | Extra 20% tint in applicable layouts |
| `.dframe-sidebar` | Current desktop sidebar owns that tint |
| `.dframe-sidebar [data-testid="sidebar"]` | Clear inner sidebar to avoid stacking the same tint twice |
| `.dframe-sidebar .dframe-nav-scroll` | Clear the independently painted navigation scrolling region; retain the outer sidebar tint and row fills |
| `.tiles-shell .epitaxy-own-scroll-layer` and its `> .min-h-full::before` | 6.x scrollers repaint the tile ground (`background: var(--tile-shell-ground) local`) and add a 2rem ground strip beside the transcript | Clear both fills; leave cards and bubbles |
| `[data-session-rail-flat].cds-pane-ground`, and its `[data-rail-card]` / `[data-rail-section]` | The docked "Environment" rail is an absolutely positioned `.cds-pane-ground.bg-surface-2` outside `.tiles-shell` | Clear the rail, card and section fills; keep their rows and controls |
| `.epitaxy-prompt [data-cds-dock-group]` | Clear outer masked/docked composer backplate |
| Old-chat sticky transcript and approval wrappers | Clear fills outside the rounded input |
| `.dframe-content-inner::before` | Clear pseudo-element backplate |

Do not override text colors globally or clear every element whose class contains `bg-`. Cards, menus, rounded input fields, and media need their original fills. CSS targets encode known structural surfaces, not a general ban on backgrounds.

Claude's web interface can change independently of the desktop package. A matching source ASAR fingerprint does not detect server-delivered DOM/CSS changes. A new visual issue can therefore require a narrow CSS fix without a new native port.

## 6. Composer investigation history

Two related issues needed separate fixes:

1. **Masked/docked composer:** the outer `[data-cds-dock-group]` gains an opaque page-colored fill around the input. Clearing that wrapper retains the original rounded input surface.
2. **Existing conversation:** new chats looked correct, but old chats painted an additional sticky transcript backplate, an approval-dock wrapper, and a `::before` layer. An ancestor-only probe missed a layer with `pointer-events: none`.

The retained selectors are:

```css
.epitaxy-chat-panel .sticky.bottom-0[class*="--epitaxy-transcript-surface"],
.epitaxy-chat-panel [class~="group/approval-dock"],
.dframe-content-inner::before {
  background: transparent !important;
}
```

On November 4 the user opened an affected old chat, a metadata-only diagnostic found those layers, and a temporary live CSS change removed the rectangle. The permanent CSS was rebuilt without the diagnostic probe; the user confirmed the result. The theme fixture includes both outer backgrounds and the opaque rounded input to prevent clearing too much.

That confirmation was on `4.16336.0`. The fix is retained/tested in the `5.11492.5` fixture; the latter is not a new visual sign-off of every old-chat layout.

### Sidebar scrolling-region regression (2026-11-15)

The Code view exposed an additional opaque `.dframe-nav-scroll` inside the already translucent `.dframe-sidebar`. A metadata-only probe on the actual 5.11492.5 web view showed the scroll region at `rgb(31,31,31)` in dark mode, while the outer sidebar was already 20% and the body 50%. Clearing only `.dframe-sidebar .dframe-nav-scroll` removed the extra fill in the temporary live preview. This does not change the native hooks or the configured material alpha.

The theme fixture now gives that inner region an explicit opaque fill, asserts it becomes transparent through light → dark → light, and checks that a selected row and foreground retain their own paint/opacity. Before the CSS fix, this regression fixture failed. Do not replace it with a fixture whose inner region is transparent by default.

The first right-panel attempt used `.tiles-shell > *` and a fixture with a direct child panel. It passed that fixture but did not fix the real app. Follow-up inspection retained explicit parent references and structural attributes: the opaque `[data-cds="Panel"]` sat beneath two neutral layout wrappers. A separate right-hand session rail painted another opaque surface on `.cds-pane-ground`. Both were descendants of `.tiles-shell`, not its immediate painted children.

The final selectors target those two actual surface owners and remove the ineffective direct-child rule. The revised fixture nests the panel behind wrappers, covers the separate rail, and verifies solid text/buttons plus an unaffected panel outside the tile shell. It failed against the previous CSS and passed after the correction in light → dark → light. Metadata showed the actual rail background become transparent, and the user confirmed the live preview, including the requested right-panel check. Do not infer parent/child relationships from adjacent entries in a deduplicated hit-test list.

## 7. Build and launcher lifecycle

```mermaid
flowchart TD
    A[Stock archive] --> B[Exact SHA, version, one-match native anchors]
    B --> C[Embed shell and view CSS; syntax-check bundle]
    C --> D[Copy full runtime; rebuild ASAR and integrity]
    D --> E[Verify payload; write build-info.json]
    E --> F[Native, theme, and installer fixtures]
    F --> G[Recorded user-local launcher installation]
    G --> H{Source hash matches and runtime exists?}
    H -->|Yes| I[Patched runtime with preserved user flags]
    H -->|No| J[Stock system launcher]
    G --> K[Checksum-guarded rollback to earlier launchers]
```

The ASAR rebuild changes one bundle, updates size/hash/block hashes and every packed offset, preserves unmodified payload bytes and unpacked resources, then verifies the rebuilt payload and file size. See the inspection guide for format details and limits.

`launch.sh` preserves the distro launcher's flags file at `~/.config/claude-desktop-flags.conf`. It adds a Wayland Ozone choice only when appropriate and no explicit user choice already overrides it. Arguments/deep links are passed through.

The desktop file has three Exec entries: main app, New Chat, New Code. The installer rewrites only their executable prefix, quotes the local launcher path, and keeps the original action URLs and application identity. Existing destination symlinks are refused. The disposable-home test checks actions, backup/restore, duplicate install refusal, and refusal to overwrite later edits.

The installed recovery script is independent of the checkout. Runtime copies still use the normal application profile. Installation and rollback are guarded per-file operations, not guaranteed atomic multi-file transactions. The operational guide documents interrupted-install recovery.

## 8. Security and observability boundaries

- Keep original sandboxing, context isolation, Node integration policy, permission/account checks, registration, focus, and lifetime logic.
- Do not add production remote-debugging flags, an inspection socket, screenshots, DOM logging, or `executeJavaScript` probes.
- Use local fixtures first. For a real-view bug that cannot be reproduced there, use an explicitly temporary diagnostic runtime and collect only necessary style/geometry metadata.
- Do not assume `--user-data-dir` or `CLAUDE_USER_DATA_DIR` isolates the actual profile; earlier trials did not establish that. Verify the application's actual user-data path and single-instance behavior before any profile experiment.
- The source hash guard prevents silent reuse after package changes. It does not validate copied archive bytes on every launch or detect remote UI changes.
- A complete copied runtime is required. Reusing an interrupted or same-version-but-different-source directory can leave stale non-ASAR resources.

Temporary probe methods and their removal criteria are documented in [ASAR-INSPECTION.md](ASAR-INSPECTION.md). Diagnostic artifacts stay private and outside the production ASAR and public repository.

## 9. Evidence and continuation priorities

Historical supported versions: `4.29.0`, `4.16336.0`, `5.11492.5`, then `6.28899.6`. Their minified symbols and archive fingerprints differ. The November 15 update retained the new constructor's security/focus/lifetime semantics, passed archive/native/theme/installer checks, and launched the patched runtime as a mapped Wayland window. Complete live theme/view coverage and reboot validation remained unverified.

The next maintainer should preserve this split of native shell and view, inspect each newly painted structural layer, adapt exact anchors for every changed package, and report the actual evidence tier. A successful Node stub or CSS fixture does not prove that a logged-in existing conversation was visually inspected.

### 6.28899.6 opaque rail and transcript strip (2026-11-26)

After the 6.x port the user reported an opaque right-hand panel and a dark vertical strip beside the chat. A first fix derived from the bundled frontend (`resources/ion-dist.asar`) matched the wrong elements and changed nothing visible, even though the rebuilt runtime was the one running. A temporary diagnostic runtime (the recipe in [ASAR-INSPECTION.md](ASAR-INSPECTION.md); removed afterwards) then recorded structural metadata only, from a real 6.28899.6 view with the production CSS already injected, so it lists what stayed opaque:

| Live element | Why it stayed opaque |
| --- | --- |
| `[data-epitaxy-rail-column][data-session-rail-flat]` | The docked rail does **not** carry `.cds-pane-ground`; it is an absolute sibling inside the pane overlay, so the earlier `.cds-pane-ground` selectors never matched |
| `[data-own-layer-gutter]` | A 32px, near-full-height ground strip beside the transcript scroller: the dark vertical strip |
| `[data-engine-backdrop-unseen]::after` | A 44px engine-backdrop ground under the top chrome |

The permanent selectors target those, and the fixture reproduces all three; it failed on the previous CSS. The earlier scroller and `.cds-pane-ground` rules were retained: they are harmless and cover non-overlay layouts, but the diagnostic cannot say whether they were ever needed. The lesson is to probe the real view instead of inferring structure from bundled CSS and component strings.
