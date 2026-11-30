from pathlib import Path
import urllib.request,hashlib,subprocess
R=Path(__file__).resolve().parents[1];p=R/'data/raw/transfermarkt-datasets.duckdb'
p.parent.mkdir(parents=True,exist_ok=True)
expected='ba1eff7337b8ca78cb533df0b6eba0d6fc58218e0767460f6770e0b37f5a2113'
if not p.exists():
 subprocess.run(['curl','--fail','--location','--max-time','180','--output',str(p),'https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data/transfermarkt-datasets.duckdb'],check=True)
actual=hashlib.sha256(p.read_bytes()).hexdigest()
assert actual==expected,'Snapshot changed. Preserve raw file and review provenance; do not silently continue.'
print('Source checksum verified')
