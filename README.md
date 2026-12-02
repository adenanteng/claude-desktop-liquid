<div align="center">

# Claude Desktop Liquid

**Background-only transparency for Claude Desktop on Linux.**

[![Platform](https://img.shields.io/badge/platform-Linux-333333?style=flat-square)](#compatibility)
[![Claude Desktop](https://img.shields.io/badge/Claude_Desktop-6.28899.6-D97757?style=flat-square)](#compatibility)
[![License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](LICENSE)

Theme-aware surfaces · Solid foregrounds · Guarded updates · Reversible installation

[Installation](#installation) · [Customization](#customization) · [Updates](#updates) · [Rollback](#rollback) · [Testing](#testing)

</div>

Claude Desktop Liquid reveals the desktop behind Claude while keeping text, controls, images, and video at their own opacity. The main surface follows Claude's light and dark themes, with a slightly stronger sidebar tint to preserve visual separation.

The patch runs from a **user-local application copy**. It leaves the installed system package intact and provides a guarded launcher that falls back to the original application when the inspected package changes.

Blur, refraction, and glass-edge lighting come from the compositor. The intended companion is **[hyprglass-liquid](https://github.com/adenanteng/hyprglass-liquid)**; this repository supplies the transparent application surfaces, not the compositor effects.

## See it in action

<p align="center">
  <img src="assets/claude.webp" alt="Claude Desktop home screen as a translucent window with a tinted sidebar over an animated wallpaper on Hyprland" width="100%">
</p>

<p align="center">
  <img src="assets/claude-demo.webp" alt="Moving the Claude window over a live video wallpaper; the wallpaper stays visible and softly blurred behind the glass" width="100%">
</p>

<p align="center"><sub>Claude Desktop 6.28899.6, dark theme, Hyprland 0.57 with <a href="https://github.com/adenanteng/hyprglass-liquid">hyprglass-liquid</a> over a live video wallpaper. <a href="assets/claude-demo.mp4">Full-quality MP4</a>.</sub></p>

## Maintainer and agent handoff

Start with [AGENTS.md](AGENTS.md) when continuing this project without the original conversation. The complete English handoff covers:

| Guide | Contents |
| --- | --- |
| [Architecture](docs/ARCHITECTURE.md) | Native shell/web-view split, material model, exact patch map, security/lifetime invariants, composer fixes |
| [Maintainer runbook](docs/MAINTAINER.md) | Tool contracts, runtime paths, installation, package/CSS updates, tests, troubleshooting, rollback, evidence |
| [ASAR and UI investigation](docs/ASAR-INSPECTION.md) | Recreate inspection tools, trace new bundles, diagnose painted layers, use and remove temporary metadata probes |

The reference date is **2026-11-15**. Historical user confirmation, fixture results, a mapped window, and full live visual validation are separate evidence levels.

## Features

- **Background-only material:** one 50% base surface and an additional 20% sidebar overlay, with no whole-window opacity reduction.
- **Theme-aware colors:** light → dark → light transitions follow the application's theme attributes.
- **Two-layer integration:** separate styles for the native window's local shell and the embedded Claude web view avoid stacking two translucent base fills.
- **Sidebar scroll surface:** the navigation list's own solid background is cleared while its sidebar tint and selected-row fills remain intact.
- **Nested panel surfaces:** Files panels and right-hand session rails lose their structural background fills while controls and content retain their styling.
- **Composer fix:** the outer prompt wrapper remains transparent when Claude enables dock/masked mode; the rounded input field keeps its original fill.
- **Original application identity:** desktop integration retains Claude's icon, MIME associations, and New Chat / New Code actions.
- **Version guard:** a changed original ASAR fingerprint routes launches back to the installed package.
- **Rollback:** existing user launchers are backed up, and restoration refuses to overwrite subsequent launcher edits.

This is an independent visual customization. It is not an official Anthropic release, and it does not redistribute Claude binaries or application profiles.

## Compatibility

| Component | Inspected baseline |
| --- | --- |
| Distribution | Manjaro Linux |
| Claude package | `claude-desktop 6.28899.6-1` |
| Application version | `6.28899.6` |
| Bundled Electron | `45.3.3` |
| Session | Hyprland on Wayland |
| Optical renderer | Custom Hyprglass `1.1.1-optical-rim` |
| System application | `/usr/lib/claude-desktop/` |
| System launcher | `/usr/bin/claude-desktop` |
| Desktop entry | `/usr/share/applications/com.anthropic.Claude.desktop` |

The package layout and exact archive fingerprint are part of the compatibility boundary. A matching application version label alone is insufficient. Other Linux packages, Flatpak/AppImage installations, macOS, and Windows are untested.

The supported original `resources/app.asar` SHA-256 is:

```text
525099554f001cc05de38c9c7a22e57a76a4f2a20ac6f3aedef0bb6a7392d12b
```

## Installation

### 1. Prerequisites

Have a working Claude Desktop installation in the layout above, plus:

- Python 3 and Node.js; Node checks the patched JavaScript before the archive is written.
- Bash, `sha256sum`, `cut`, and `update-desktop-database` from `desktop-file-utils`.
- A compositor that supports transparent application windows.
- Approximately **600 MB** of additional storage for the inspected application copy, with extra space for temporary archives and optional recovery backups.

Configure Hyprglass separately through its [installation guide](https://github.com/adenanteng/hyprglass-liquid#installation). This patch does not install the plugin or alter Hyprland settings. Avoid applying a whole-window opacity rule to Claude if you want foreground content to remain solid.

### 2. Clone and inspect

```bash
git clone https://github.com/adenanteng/claude-desktop-liquid.git
cd claude-desktop-liquid
```

Review the scripts and CSS before running them. **Fully quit Claude**, including its tray/background process. A native window must be recreated for transparency to take effect.

### 3. Prepare the local copy

```bash
python3 prepare.py
```

Preparation checks the source fingerprint, application version, and expected patch locations. It copies the application into your home directory, patches only the main-process bundle, validates JavaScript syntax, and rebuilds the ASAR offsets and integrity hashes. It refuses to replace the local runtime while that copy is running.

The system installation is not modified. Do not run these commands with `sudo` or `python -O`; the scripts use assertions for compatibility and integrity checks.

### 4. Install the launcher

```bash
python3 install.py
```

This creates user-local launchers and a desktop-entry override. Existing destination files are backed up first; existing launcher symlinks require manual review. An existing installation record is a stop condition: do not rerun the installer over an active record.

Open **Claude** from the application menu, or run:

```bash
"$HOME/.local/bin/claude-liquid-glass"
```

Launching `/usr/bin/claude-desktop` explicitly uses the original application. The glass launcher preserves Wayland backend selection, user-supplied platform flags, and the existing `claude-desktop-flags.conf` handling.

Accounts and conversations stay in the normal application profile. Do not run both copies against the same profile simultaneously. The scripts target conventional `$HOME/.local` paths; custom data/state XDG layouts are not supported automatically.

## How it works

```text
Original package fingerprint
  ├─ matches + local runtime exists → user-local Claude copy
  └─ changed or missing runtime     → original system launcher

Local copy
  ├─ transparent main BrowserWindow
  ├─ clear native background after theme changes
  ├─ shell.css → clear local shell beneath the web view
  └─ glass.css → 50% base, sidebar tint, clear frame and composer wrappers
```

The patch targets the existing main window and Claude web view. It keeps their application permissions, sandbox settings, and debugging protections. The installed launcher adds no remote debugging endpoint, DOM probes, screenshot capture, or conversation logging.

Opaque application controls keep their normal styling. Making a parent surface transparent does not lower the opacity of text or media rendered above it.

## Installed files

| Location | Purpose |
| --- | --- |
| `~/.local/share/claude-liquid-glass/6.28899.6/app/` | Patched application copy |
| `~/.local/share/claude-liquid-glass/6.28899.6/build-info.json` | Original/patched archive fingerprints and modified bundle name |
| `~/.local/share/claude-liquid-glass/rollback.py` | Installed rollback helper |
| `~/.local/bin/claude-liquid-glass` | Guarded launcher |
| `~/.local/bin/claude-liquid-glass-rollback` | Rollback command |
| `~/.local/share/applications/com.anthropic.Claude.desktop` | User desktop-entry override |
| `~/.local/state/claude-liquid-glass/install-state.json` | Launcher checksums and backup references |
| `~/.local/state/claude-liquid-glass/backups/` | Previous launcher files |

## Customization

Edit [`glass.css`](glass.css) for the web view and [`shell.css`](shell.css) for the local shell. The base material uses:

```css
background-color: light-dark(
  rgba(255, 255, 255, 0.50),
  rgba(36, 36, 36, 0.50)
) !important;
```

The first color is used in light mode, the second in dark mode. Lower alpha reveals more of the desktop. The sidebar adds a 20% tint over that base; its effective composited opacity is therefore greater than 20%.

After a CSS change:

1. Fully quit the glass copy.
2. Run `python3 prepare.py` again.
3. Reopen the existing glass launcher.

A CSS-only change does not require reinstalling launchers. The repository is not live-linked to the runtime; `hyprctl reload` alone does not update application CSS.

## Updates

When the original package archive changes, the launcher opens the original application. The glass effect stops applying until the new build has been inspected and supported.

A maintainer must review the new window construction, theme background updates, loading hooks, package layout, and desktop actions, then adapt and test the patch. **Changing only the version string or fingerprint is not a compatibility fix.**

Claude's web interface can also change independently of the desktop package. The archive guard does not detect those server-side CSS/DOM changes, which may require selector updates.

For an installation already recorded by `install.py`, roll back before installing a new launcher. Keep recovery backups until the replacement build has been verified.

## Rollback

Fully quit Claude, then run:

```bash
"$HOME/.local/bin/claude-liquid-glass-rollback"
```

Reopen Claude through its normal application-menu entry. Previous user launchers are restored, or the overrides are removed if none existed before installation. Account profiles and conversations are not moved or deleted.

Rollback refuses to overwrite launchers edited after installation. Review those edits against the recorded backups rather than deleting the state record to bypass the check.

The copied runtime and recovery backups remain on disk. Remove them manually only after rollback and after confirming that no process is using the copied application directory.

## 2026-11-26 package update (6.28899.6)

Claude Desktop moved to 6.28899.6 (Electron 45.3.3). The main-process code was reorganized: the main window is now created inline at launch and passed to a small registration function, so all four native anchors were re-derived (main window options, theme background update, shell registration, web-view registration) and the patched chunk is now `index.chunk-DqepnCaA.js`. The web-view constructor still forces sandbox and context isolation on, Node integration off, keeps the focus rule and lifetime watcher; the patch only adds CSS injection. The shell page (`#root`, `#boot-placeholder-sidebar`) still matches `shell.css`; a new boot ground pseudo-element inherits the cleared body background. `prepare.py`, `check-window.py` (which now also executes the extracted window constructor and theme-update expressions), launcher, installer, and installer fixture passed. The patched runtime was prepared and the launcher re-recorded, but it has not been started yet, so a live view of the 6.x web UI is unverified. The 6.x web DOM may differ from 5.x; check sidebar, panels, and composer visually and add narrow CSS fixes if needed.

## 2026-11-15 package update (5.11492.5, historical)

The native patch locations and exact archive fingerprint were reviewed for Claude 5.11492.5. The new web-view constructor keeps its navigation-focus rule, lifetime watcher, and enforced sandbox/context-isolation settings; the patch only adds the CSS loading hook. JavaScript syntax, rebuilt ASAR integrity, theme fixtures, and a Node-based smoke check of the patched window/CSS hooks passed. The smoke check executes the extracted patched functions with stub window objects; it does not start the application or access account data. The 50% base and 20% sidebar balance is preserved. The existing-conversation composer backdrop fixes from 4.16336.0 are retained and covered in both themes by the fixture. The patched Claude 5 runtime was started successfully on Wayland. Live visual validation of every view remains separate.

After preparation, run `python3 check-window.py` to repeat the window/hook check. A live visual check of every logged-in view and a fresh login/reboot remain unverified for this package update.

## Testing

```bash
python3 check-theme.py
python3 check-window.py
python3 check-install.py
bash -n launch.sh
bash -n rollback.sh
```

- **Theme check:** uses `/opt/google/chrome/chrome` with a temporary profile. Tests both themes, base/sidebar alpha, the sidebar's independently painted scroll surface and solid selected row, deeply wrapped Files panels and session rails, retained fills outside tile panels, solid controls/media, masked composer wrappers, and existing-conversation sticky/approval backdrops with the rounded input fill retained.
- **Window check:** executes the extracted patched constructor/loading functions with stub Electron objects and verifies native transparency plus shell/view CSS registration.
- **Installer check:** requires the supported installed package and runs against a disposable home. Tests backup/restore, desktop actions, duplicate-install protection, and refusal to overwrite modified launchers.
- **Preparation checks:** validate exact patch matches, JavaScript syntax, rebuilt ASAR size/offsets, modified bundle contents, and its integrity hash.

On the previous 4.29.0 baseline, the application frame was inspected through runtime computed styles: the body used 50% alpha, the sidebar used one 20% overlay, and frame wrappers were clear. Light → dark → light transitions passed on the actual web view. The composer wrapper was reproduced in its masked state and verified transparent after the fix.

Fresh login/reboot behavior and every secondary window have not been tested. A style check does not establish that every conversation layout renders correctly.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| App stays opaque | Fully quit all Claude instances and open the glass launcher. Check whether the package fingerprint changed. |
| Glass launcher falls back | Read its terminal message. Inspect and support the new package rather than bypassing the fingerprint guard. |
| Transparent surface has no refraction | Check the compositor/Hyprglass setup; this project supplies no blur or refraction renderer. |
| Text/video also becomes transparent | Remove any compositor rule reducing whole-window opacity. |
| Dark rectangle around the prompt | Confirm the latest `glass.css` was prepared into the runtime; report the affected view and theme if Claude's web layout changed. |
| Preparation says the runtime is running | Use Quit/Exit, not just window close; Claude may stay in the tray. |
| Installer reports an existing record | Use the existing launcher, or roll back before reinstalling. |
| Rollback refuses a launcher | Compare the edited file with its recorded backup before restoring manually. |

## Repository contents

```text
prepare.py         Exact-build patch and user-local runtime preparation
install.py         Launcher installation and backups
launch.sh          Guarded launch with Wayland/flags handling
glass.css          Main Claude web-view material
shell.css          Clear shell underneath the web view
rollback.py        Restore recorded launcher files
rollback.sh        Installed rollback entry point
check-theme.py     Isolated theme/composer fixture
check-window.py    Extracted native window/CSS hook smoke check
check-install.py   Disposable-home installation and rollback checks
```

## Contributing

For a visual issue, include the package version, theme, affected view, and a screenshot with private information removed. For a new build, include the original archive fingerprint, inspected patch locations, and test results.

Never submit full ASAR archives, copied application binaries, account profiles, session cookies, tokens, or conversation exports. Test probes and runtime screenshots are development artifacts and are intentionally excluded.

## Related projects

- [hyprglass-liquid](https://github.com/adenanteng/hyprglass-liquid) — compositor rendering and optical glass contours.
- [chatgpt-liquid](https://github.com/adenanteng/chatgpt-liquid) — the companion ChatGPT surface patch and original launcher workflow.
- [dotfiles](https://github.com/adenanteng/dotfiles) — the Hyprland, Noctalia, and GTK desktop profile.

## License

The integration scripts and styles are provided under the [MIT License](LICENSE). Claude application code, icons, and bundled resources retain their original licenses and are not redistributed by this repository. This project is not affiliated with or endorsed by Anthropic.
