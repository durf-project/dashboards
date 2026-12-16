"""Reconcile partner PDF redundancy with raw records and repository overlap."""
from pathlib import Path
import json, datetime as dt, hashlib, duckdb

root = Path(__file__).resolve().parents[2]
run = Path(json.loads((root / 'data/requirements-v2/latest.json').read_text())['path'])
manifest = json.loads((run / 'manifest.json').read_text())
con = duckdb.connect(manifest['parent_database'], read_only=True)
con.execute("ATTACH '" + str(run / 'metrics.duckdb').replace("'", "''") + "' AS curated (READ_ONLY)")
partners = json.loads((root / 'v2/partners.json').read_text())['partners']
quote = lambda value: "'" + value.replace("'", "''") + "'"
rules = ','.join('(' + quote(repo) + ',' + quote(partner['id']) + ')' for partner in partners for repo in partner['repositories'])
prefix = '''WITH rules(repository,institution) AS (VALUES ''' + rules + '''),
population AS (SELECT DISTINCT publication_key FROM publication_memberships JOIN rules USING(repository) WHERE year BETWEEN 2021 AND 2025),
raw AS (SELECT m.*,h.institution partner_institution FROM publication_memberships m JOIN rules h USING(repository) JOIN population p USING(publication_key)),
pubs AS (SELECT publication_key,
COUNT(DISTINCT repository) record_repositories,
COUNT(DISTINCT partner_institution) record_institutions,
COUNT(DISTINCT repository) FILTER(WHERE local_pdf) pdf_repositories,
bool_or(local_pdf AND year BETWEEN 2021 AND 2025) selected_pdf,
COUNT(DISTINCT partner_institution) FILTER(WHERE local_pdf) pdf_institutions
FROM raw GROUP BY publication_key) '''
queries = {
    'pdf-bearing-distribution-d008': prefix + '''SELECT CASE WHEN pdf_repositories=1 THEN '1' ELSE '2+' END pdf_locations,COUNT(DISTINCT publication_key) publications FROM pubs WHERE selected_pdf GROUP BY ALL ORDER BY ALL''',
    'overlap-vs-pdf-locations': prefix + '''SELECT record_repositories,pdf_repositories,COUNT(DISTINCT publication_key) publications FROM pubs GROUP BY ALL ORDER BY ALL''',
    'headline-and-overlap': prefix + '''SELECT COUNT(DISTINCT publication_key) publications,
COUNT(DISTINCT publication_key) FILTER(WHERE record_repositories>=2) multiple_record_repositories,
COUNT(DISTINCT publication_key) FILTER(WHERE record_institutions>=2) multiple_record_institutions,
COUNT(DISTINCT publication_key) FILTER(WHERE pdf_repositories>=2) multiple_pdf_repositories,
COUNT(DISTINCT publication_key) FILTER(WHERE pdf_institutions>=2) multiple_pdf_institutions,
COUNT(DISTINCT publication_key) FILTER(WHERE pdf_repositories>=1) any_pdf,
COUNT(DISTINCT publication_key) FILTER(WHERE record_repositories>=2 AND pdf_repositories<2) shared_records_without_two_pdfs FROM pubs''',
    'doi-vs-fallback': prefix + '''SELECT starts_with(publication_key,'doi:') doi_identity,COUNT(DISTINCT publication_key) publications,COUNT(DISTINCT publication_key) FILTER(WHERE pdf_repositories>=2) multiple_pdf_repositories FROM pubs GROUP BY ALL''',
    'all-source-comparison-not-dashboard-scope': prefix + ''', all_sources AS (SELECT m.publication_key,COUNT(DISTINCT repository) FILTER(WHERE local_pdf) locations FROM publication_memberships m JOIN population USING(publication_key) GROUP BY m.publication_key) SELECT COUNT(DISTINCT publication_key) publications,COUNT(DISTINCT publication_key) FILTER(WHERE locations>=2) multiple_pdf_repositories FROM all_sources''',
    'distinct-file-evidence-recomputation': prefix + ''', file_locations AS (SELECT b.publication_key,COUNT(DISTINCT b.repository) locations FROM raw b JOIN input_files f USING(record_key) WHERE f.hosting='Institutional' AND f.format='PDF' AND f.uri IS NOT NULL GROUP BY b.publication_key) SELECT COUNT(DISTINCT p.publication_key) publications,COUNT(DISTINCT p.publication_key) FILTER(WHERE p.pdf_repositories<>coalesce(f.locations,0)) mismatches FROM pubs p LEFT JOIN file_locations f USING(publication_key)''',
    'raw-vs-dashboard-location-counts': prefix + '''SELECT COUNT(DISTINCT p.publication_key) publications,COUNT(DISTINCT p.publication_key) FILTER(WHERE d.publication_key IS NULL OR p.pdf_repositories<>d.pdf_repositories) mismatches FROM pubs p LEFT JOIN curated.v2_partner_publication_evidence d USING(publication_key)''',
    'shared-publication-examples': prefix + '''SELECT publication_key,list_sort(list(DISTINCT repository)) repositories,list_sort(list(DISTINCT repository) FILTER(WHERE local_pdf)) pdf_repositories FROM raw GROUP BY publication_key HAVING COUNT(DISTINCT repository)>=2 ORDER BY publication_key LIMIT 8'''
}
stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
out = run / 'verification/redundancy-audit' / stamp
out.mkdir(parents=True)
results = {}
for name, sql in queries.items():
    cur = con.execute(sql)
    results[name] = {'columns': [x[0] for x in cur.description], 'rows': cur.fetchall()}
    (out / (name + '.sql')).write_text(sql + ';\n')
    (out / (name + '.json')).write_text(json.dumps(results[name], indent=2, default=str) + '\n')
assert results['distinct-file-evidence-recomputation']['rows'][0][1] == 0
assert results['raw-vs-dashboard-location-counts']['rows'][0][1] == 0
columns = results['headline-and-overlap']['columns']
counts = dict(zip(columns, results['headline-and-overlap']['rows'][0]))
ratios = {key: {'numerator': value, 'denominator': counts['publications'], 'percent': 100 * value / counts['publications']} for key, value in counts.items() if key != 'publications'}
ratios['multiple_pdf_among_pdf_bearing'] = {'numerator': counts['multiple_pdf_repositories'], 'denominator': counts['any_pdf'], 'percent': 100 * counts['multiple_pdf_repositories'] / counts['any_pdf']}
(out / 'ratios.json').write_text(json.dumps(ratios, indent=2) + '\n')
(out / Path(__file__).name).write_bytes(Path(__file__).read_bytes())
(out / 'manifest.json').write_text(json.dumps({'status': 'complete', 'snapshot': manifest['source_snapshot_id'], 'code_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), 'source_manifest_sha256': manifest['source_manifest_sha256'], 'scope': 'Distinct selected partner publications, 2021–2025; PDF locations across partner snapshot; all-source comparison diagnostic only', 'live_urls_verified': False, 'artifact_sha256': {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(out.iterdir()) if f.is_file()}}, indent=2) + '\n')
print(json.dumps({'audit': str(out), 'results': results}, indent=2, default=str))
