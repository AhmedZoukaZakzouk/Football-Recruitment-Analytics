from pathlib import Path
import json
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
df=pd.read_csv(ROOT/'data/processed/provisional_recruitment.csv');s=json.loads((ROOT/'output/tables/analysis_summary.json').read_text());page=json.loads((ROOT/'output/tables/page_data.json').read_text())
checks={
 'signing_key_unique':not df.duplicated(['player_id','transfer_date','from_club_id','to_club_id']).any(),
 'positive_fees':bool(df.acquisition_fee_eur.gt(0).all()),
 'no_future_valuation_leak':bool((pd.to_datetime(df.followup_valuation_date)<=pd.to_datetime(df.followup_date)).all()),
 'valuation_within_180_days':bool(((pd.to_datetime(df.followup_date)-pd.to_datetime(df.followup_valuation_date)).dt.days<=180).all()),
 'valid_minute_share':bool(df.first_year_minutes_share.between(0,1).all()),
 'target_matches_definition':bool((df.sporting_success==(df.first_year_minutes_share>=.5).astype(int)).all()),
 'all_model_rows_used':all(v['n']==len(df) for v in s['models'].values()),
 'page_row_count_matches':len(page['rows'])==len(df),
 'page_success_count_matches':sum(r['sporting_success'] for r in page['rows'])==int(df.sporting_success.sum()),
 'no_names_or_birth_dates_in_processed':not any(x in df.columns for x in ['name','player_name','date_of_birth']),
 'seven_figure_files':len(list((ROOT/'output/figures').glob('*.png')))==7,
 'page_has_no_external_asset_loads':not any(x in (ROOT/'docs/index.html').read_text() for x in ['<script src=','<link ','<img '])
}
(ROOT/'output/tables/validation.json').write_text(json.dumps(checks,indent=2));print(json.dumps(checks,indent=2));assert all(checks.values())
