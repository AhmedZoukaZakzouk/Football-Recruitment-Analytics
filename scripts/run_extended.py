from pathlib import Path
import subprocess,sys
R=Path(__file__).resolve().parents[1]
# Requires the original pipeline's data/processed/review_recruitment.csv and raw snapshot.
for name in ['16_build_extended.py','17_analyze_extended.py','18_validate_extended.py']:
 subprocess.run([sys.executable,str(R/'scripts'/name)],check=True,cwd=R)
