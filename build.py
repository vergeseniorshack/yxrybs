# free signals: https://194-242-56-10.sslip.io/m/gh
"""Run from this source folder after installing requirements-build.txt."""
from pathlib import Path
import PyInstaller.__main__

if __name__=='__main__':
    base=Path(__file__).resolve().parent
    PyInstaller.__main__.run([
        '--noconfirm','--clean','--onefile','--windowed','--name=QuantDrill',
        '--icon='+str(base/'app.ico'),
        '--add-data='+str(base/'app.ico')+';.',
        '--version-file='+str(base/'version_info.txt'),
        '--distpath='+str(base/'dist'), '--workpath='+str(base/'build'),
        '--specpath='+str(base),str(base/'app.py')])
