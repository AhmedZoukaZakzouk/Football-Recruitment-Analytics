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

supplement=R/'data/raw/supplement_transfers.csv'
if not supplement.exists():
 subprocess.run(['curl','--fail','--location','--max-time','180','--output',str(supplement),'https://raw.githubusercontent.com/d2ski/football-transfers-data/88ffbc211f665e81da9b32f2f7353f3aed14258b/dataset/transfers.csv'],check=True)
assert hashlib.sha256(supplement.read_bytes()).hexdigest()=='d55e546baf3777150b2f3ad6fe18ca984d51ce08705e6bd93c160df752f78922','Supplement snapshot changed; review provenance.'
print('Supplement checksum verified')
