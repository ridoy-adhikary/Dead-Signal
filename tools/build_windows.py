"""Build with standard Windows 64-bit CPython and requirements-build.txt."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
if sys.platform != 'win32':
    raise SystemExit('Build on Windows using standard 64-bit CPython.')
subprocess.run([
    sys.executable, '-m', 'PyInstaller', '--noconfirm', '--clean',
    '--onefile', '--windowed', '--noupx', '--name', 'Dead-Signal-Windows-x64',
    '--distpath', str(ROOT / 'dist'), '--workpath', str(ROOT / 'build'),
    '--specpath', str(ROOT / 'build'),
    '--paths', str(ROOT / 'dead-signal-game'),
    '--paths', str(ROOT / 'dead-signal-game' / 'tests'),
    '--exclude-module', 'pgzero', '--exclude-module', 'pgzrun',
    '--collect-all', 'pygame',
    '--add-data', f'{ROOT / "LICENSE"}:.',
    '--add-data', f'{Path(sys.base_prefix) / "LICENSE.txt"}:licenses/python',
    str(ROOT / 'dead-signal-game' / 'desktop.py'),
], check=True, cwd=ROOT)
