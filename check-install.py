"""Test launcher installation in a disposable home. Requires the supported package."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
import tempfile

base = Path(__file__).resolve().parent
archive = Path('/usr/lib/claude-desktop/resources/app.asar')
with tempfile.TemporaryDirectory(prefix='claude-glass-install-') as directory:
    home = Path(directory)
    env = dict(os.environ, HOME=directory)
    data = home / '.local/share/claude-liquid-glass'
    version = data / '6.28899.6'
    version.mkdir(parents=True)
    (version / 'build-info.json').write_text(json.dumps({
        'version': '6.28899.6', 'original_asar_sha256': hashlib.sha256(archive.read_bytes()).hexdigest()}))
    desktop = home / '.local/share/applications/com.anthropic.Claude.desktop'
    desktop.parent.mkdir(parents=True)
    desktop.write_text('original desktop entry\n')
    def run(script, success=True):
        result = subprocess.run([sys.executable, str(base / script)], env=env,
                                capture_output=True, text=True)
        assert (result.returncode == 0) == success, result.stderr
    run('install.py')
    text = desktop.read_text()
    assert text.count('Exec="' + str(home / '.local/bin/claude-liquid-glass') + '"') == 3
    assert 'claude://claude.ai/new?surface=chat&source=desktop_action' in text
    assert 'claude://code/new?source=desktop_action' in text
    assert 'MimeType=x-scheme-handler/claude;' in text
    run('install.py', success=False)
    launcher = home / '.local/bin/claude-liquid-glass'
    installed = launcher.read_text()
    launcher.write_text(installed + '# user edit\n')
    run('rollback.py', success=False)
    assert desktop.read_text() == text
    launcher.write_text(installed)
    run('rollback.py')
    assert desktop.read_text() == 'original desktop entry\n'
    assert not launcher.exists()
print('Installer checks passed: backup, desktop actions, duplicate guard, edit guard, rollback.')
