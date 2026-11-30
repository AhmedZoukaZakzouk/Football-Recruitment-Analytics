from pathlib import Path
import duckdb,json,hashlib,datetime
ROOT=Path(__file__).resolve().parents[1]
c=duckdb.connect(str(ROOT/'data/raw/transfermarkt-datasets.duckdb'),read_only=True)
results={}
for (t,) in c.sql('show tables').fetchall():
 if t=='version':continue
 cols=c.sql('describe '+t).fetchall();n=c.sql('select count(*) from '+t).fetchall()[0][0]
 results[t]={'rows':n,'columns':len(cols),'fields':[]}
 for col,typ,*_ in cols:
  null=c.sql(f'select count(*) from {t} where "{col}" is null').fetchall()[0][0]
  r={'name':col,'type':typ,'missing_count':null,'missing_share':null/n if n else None}
  if typ in ['DATE','TIMESTAMP']:
   a,b=c.sql(f'select min("{col}"),max("{col}") from {t}').fetchall()[0];r.update(min=str(a),max=str(b))
  results[t]['fields'].append(r)
checks={
 'transfer_composite_duplicates':c.sql('select count(*)-count(distinct (player_id,transfer_date,from_club_id,to_club_id)) from transfers').fetchall()[0][0],
 'transfer_player_date_duplicates':c.sql('select count(*)-count(distinct (player_id,transfer_date)) from transfers').fetchall()[0][0],
 'fees':dict(zip(['all','unknown','zero','positive','future_dated'],c.sql("select count(*),count(*) filter(where transfer_fee is null),count(*) filter(where transfer_fee=0),count(*) filter(where transfer_fee>0),count(*) filter(where transfer_date>date '2026-07-06') from transfers").fetchall()[0])),
 'snapshot_commit':c.sql('select * from version').fetchall()[0][0]}
(ROOT/'output/tables/raw_audit.json').write_text(json.dumps({'tables':results,'checks':checks},indent=2))
raw=ROOT/'data/raw/transfermarkt-datasets.duckdb'
(ROOT/'documentation/data_provenance.md').write_text('# Data provenance\n\nPublisher: David Cariboo transfermarkt-datasets. Original football data: Transfermarkt, assembled by the publisher using scraper and API sources.\n\nDownload URL: https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data/transfermarkt-datasets.duckdb\n\nRetrieved during this work session on 2026-11-30. Exact original retrieval time was not captured. Current provenance record time (UTC): '+datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n\nSHA256: '+hashlib.sha256(raw.read_bytes()).hexdigest()+'\n\nBytes: '+str(raw.stat().st_size)+'\n\nDatabase source commit: '+checks['snapshot_commit']+'\n\nRepository advertises CC0. Original collection terms and academic-use compliance remain UNVERIFIED. Do not redistribute raw data until resolved. Stored raw file is untouched. README documentation reports latest coverage July 2026; transfer dates include future scheduled moves and must not define snapshot coverage.\n')
lines=['# Raw data audit','', '| Table | Rows | Columns |','|---|---:|---:|']
for t,r in results.items():lines.append(f'| {t} | {r["rows"]:,} | {r["columns"]} |')
lines+=['','## Transfer fee limitations',json.dumps(checks,indent=2),'','Publisher schema says zero means a free transfer, but its transformation code also maps all unrecognized fee strings to zero. Transfer type is absent. Loan-related entries cannot be identified reliably from the curated table. Exact realized signing profitability is therefore not established.','', 'Complete field missingness and date ranges: output/tables/raw_audit.json. No raw rows modified.']
(ROOT/'documentation/data_audit.md').write_text('\n'.join(lines))
print(json.dumps(checks,indent=2))
