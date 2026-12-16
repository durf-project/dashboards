"""Execute the exact SQL exposed by the UI and compare every metric to client math."""
from pathlib import Path
import json,duckdb,hashlib
root=Path(__file__).resolve().parents[2]
run=Path(json.loads((root/'data/requirements-v2/latest.json').read_text())['path'])
manifest=json.loads((run/'manifest.json').read_text())
c=duckdb.connect(str(run/'metrics.duckdb'),read_only=True)
c.execute("ATTACH '"+manifest['parent_database'].replace("'","''")+"' AS baseline (READ_ONLY)")
cases=json.loads((run/'verification/client-sql-cases.json').read_text())
for panel_case in (run/'verification').glob('panel-*-sql.json'):cases+=json.loads(panel_case.read_text())
canonical=lambda rows:sorted([json.dumps(list(r),sort_keys=True) for r in rows])
for case in cases:
 actual=c.execute(case['sql']).fetchall()
 assert canonical(actual)==canonical(case['expected']),(case['case'],case['metric'],actual[:5],case['expected'][:5])
case_sql=json.loads((run/'dashboard.json.gz').with_name('manifest.json').read_text())
# Parse every complete physical-source query without calling the live catalog.
import gzip
data=json.loads(gzip.decompress((run/'dashboard.json.gz').read_bytes()))
for metric in data['metrics'].values():
 sql=data['ducklake_prefix']+',\n'+metric['sql'].replace('$WHERE','year BETWEEN 2021 AND 2025').replace('$ACCESS_TYPES','0,1,2,4,8').lstrip().removeprefix('WITH ')
 c.extract_statements(sql)
report={'passed':True,'client_sql_reconciliations':len(cases),'selections':sorted({x['case'] for x in cases}),'complete_ducklake_queries_parsed':len(data['metrics']),'live_source_requeried':False,'code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
(run/'verification/client-sql-verification.json').write_text(json.dumps(report,indent=2)+'\n')
(run/'verification/verify_client_sql.py').write_bytes(Path(__file__).read_bytes())
print(json.dumps(report,indent=2))
