"""Rebuild the historical baseline, approved extension and current review deliverables."""
from pathlib import Path
import subprocess,sys,time
R=Path(__file__).resolve().parents[1];start=time.monotonic()
for folder in ('data/processed', 'output/tables'):
    (R / folder).mkdir(parents=True, exist_ok=True)
for name in ['run_all.py','run_extended.py','19_consolidate_report.py','20_consolidate_html.py','21_progress_workbook.py','22_check_consolidated.py']:
 print('Running',name,flush=True);subprocess.run([sys.executable,str(R/'scripts'/name)],cwd=R,check=True)
print(f'Finished in {time.monotonic()-start:.1f} seconds. External Overleaf, GitHub/Pages and public fresh-copy checks remain separate.')
