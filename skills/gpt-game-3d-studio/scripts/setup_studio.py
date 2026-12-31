"""Check dependencies. --install sets up a workspace-local runtime without changing global packages."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import venv

HERE=Path(__file__).resolve().parent
RUNTIME=Path.cwd()/'.studio-runtime'
PY=RUNTIME/('Scripts/python.exe' if os.name=='nt' else 'bin/python')

def check(py):
    return json.loads(subprocess.check_output([str(py),str(HERE/'studio.py'),'doctor'],text=True))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--install',action='store_true',help='create a Python venv and install project dependencies')
    args=parser.parse_args()
    if sys.version_info<(3,9):sys.exit('Install Python 3.9+ with venv.')
    if not shutil.which('node') or int(subprocess.check_output(['node','-p','process.versions.node.split(".")[0]']))<18:
        sys.exit('Install Node.js 18+ and npm, then rerun this command.')
    if args.install:
        npm=shutil.which('npm')
        if not npm:sys.exit('Install npm with Node.js, then retry.')
        if RUNTIME.is_symlink() or (RUNTIME.exists() and not (RUNTIME/'pyvenv.cfg').is_file()):
            sys.exit('Choose a workspace with no existing .studio-runtime directory.')
        if not PY.exists():venv.create(str(RUNTIME),with_pip=True)
        subprocess.run([str(PY),'-m','pip','install','-r',str(HERE.parent/'requirements.txt')],check=True)
        subprocess.run([npm,'install','--prefix',str(RUNTIME),'--no-fund','--no-audit','--ignore-scripts','playwright@^1.50.0'],check=True)
        if not os.getenv('STUDIO_CHROME'):
            subprocess.run(['node',str(RUNTIME/'node_modules/playwright/cli.js'),'install','chromium'],check=True)
    py=PY if PY.exists() else Path(sys.executable)
    r=check(py)
    print(json.dumps({k:r[k] for k in ('version','ready','missing','browser_files','ffmpeg')},indent=2))
    if not r['ready']:sys.exit('Run setup_studio.py --install, or supply the missing dependencies in your environment.')
    print('Python for factory.py:',py)
    print('Chromium files detected. Confirm WebGL by running a sample.')
if __name__=='__main__':main()
