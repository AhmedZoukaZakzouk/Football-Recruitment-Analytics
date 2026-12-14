from pathlib import Path
import subprocess,sys
R=Path(__file__).resolve().parents[1]
# 02 recreates the historical comparison used by the current design audit.
for name in ['00_download.py','01_audit.py','02_build_provisional.py','06_refine.py','07_review_analysis.py','10_document_review.py','08_review_reports.py','11_review_html.py','12_storyboard.py','09_review_validate.py','14_selection_review.py']:
 subprocess.run([sys.executable,str(R/'scripts'/name)],check=True,cwd=R)
