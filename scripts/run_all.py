from pathlib import Path
import subprocess,sys
R=Path(__file__).resolve().parents[1]
for name in ['01_audit.py','02_build_provisional.py','03_analyze.py','04_reports.py','05_validate.py']:
 subprocess.run([sys.executable,str(R/'scripts'/name)],check=True,cwd=R)
