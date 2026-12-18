"""Independent raw-source references and semantic edge cases for v2. No live reharvest."""
from pathlib import Path
import sys,json,re,duckdb,hashlib
HERE=Path(__file__).resolve().parents[1];ROOT=HERE.parent

def rows(c,q):
 cur=c.execute(q);return {'columns':[r[0] for r in cur.description],'rows':cur.fetchall()}
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return h.hexdigest()
def main():
 run=Path(json.loads((ROOT/'data/requirements-v2/latest.json').read_text())['path']);manifest=json.loads((run/'manifest.json').read_text());c=duckdb.connect(str(run/'metrics.duckdb'),read_only=True);c.execute("ATTACH '"+manifest['parent_database'].replace("'","''")+"' AS baseline (READ_ONLY)");out=run/'verification';out.mkdir(exist_ok=True)
 parent=Path(manifest['parent_database']).parent;source=json.loads((parent/'manifest.json').read_text());checks=[]
 for entry in source['inputs']:
  actual=sha(Path(entry['path']));checks.append({'name':entry['name'],'path':entry['path'],'expected_sha256':entry['sha256'],'actual_sha256':actual,'passed':actual==entry['sha256']})
 for entry in source['stages']:
  actual=sha(parent/entry['sql']);checks.append({'name':'matching_sql:'+entry['name'],'expected_sha256':entry['sql_sha256'],'actual_sha256':actual,'passed':actual==entry['sql_sha256']})
 (out/'source-checksums.json').write_text(json.dumps(checks,indent=2)+'\n');assert all(e['passed'] for e in checks),'Retained source/checksum mismatch; inspect source-checksums.json'
 partner=[r[0] for r in c.execute('SELECT repository FROM v2_institution_rules WHERE durf_partner').fetchall()];quote=lambda s:"'"+s.replace("'","''")+"'"
 cases=[('all_sources',"year BETWEEN 2021 AND 2025"),('durf_partners',"year BETWEEN 2021 AND 2025 AND repository IN ("+','.join(map(quote,partner))+')'),('amsterdam_umc',"year BETWEEN 2021 AND 2025 AND repository IN ('pure.amsterdamumc.nl','research.vumc.nl')"),('vu_2021',"year=2021 AND repository='research.vu.nl'"),('journal_2025',"year=2025 AND publication_type='Journal article'"),('unknown_years',"year IS NULL"),('empty','FALSE')]
 allowed='repository IN ('+','.join(map(quote,partner))+')';cases=[(name,'('+where+') AND '+allowed) for name,where in cases if name!='all_sources']
 refs=[]
 for name,where in cases:
  # This reference does not read any v2 evidence facts or flags.
  prefix='''WITH partner_locations AS (SELECT publication_key,COUNT(DISTINCT repository) FILTER(WHERE local_pdf) locations FROM baseline.publication_memberships WHERE '''+allowed+''' GROUP BY publication_key), scope_records AS (SELECT * FROM baseline.publication_memberships WHERE '''+where+'''), raw_evidence AS (
 SELECT m.record_key,coalesce(bit_or(CASE f.file_access WHEN 'http://purl.org/coar/access_right/c_abf2' THEN 1 WHEN 'http://purl.org/coar/access_right/c_f1cf' THEN 4 WHEN 'http://purl.org/coar/access_right/c_16ec' THEN 8 WHEN 'http://purl.org/coar/access_right/c_14cb' THEN 64 ELSE CASE WHEN nullif(trim(f.file_access),'') IS NULL THEN 16 WHEN lower(trim(f.file_access)) IN ('closed','closed access','info:eu-repo/semantics/closedaccess') THEN 2 ELSE 32 END END) FILTER(WHERE f.hosting='Institutional' AND f.format='PDF' AND f.uri IS NOT NULL),0) access_bits,
 coalesce(bool_or(f.hosting='Institutional' AND f.format='PDF' AND f.uri IS NOT NULL AND EXISTS (SELECT 1 FROM json_each(f.file_licences) l WHERE lower(trim(json_extract_string(l.value,'$."#text"')))='taverne')),false) marked,
 coalesce(bool_or(f.hosting='Institutional' AND f.format='PDF' AND f.uri IS NOT NULL AND f.file_access='http://purl.org/coar/access_right/c_abf2' AND EXISTS (SELECT 1 FROM json_each(f.file_licences) l WHERE lower(trim(json_extract_string(l.value,'$."#text"')))='taverne')),false) opened
 FROM scope_records m LEFT JOIN baseline.input_files f USING(record_key) GROUP BY m.record_key
), pubs AS (
 SELECT m.publication_key,bool_or(m.local_pdf) pdf,bit_or(e.access_bits) access_bits,bool_or(e.marked) marked,bool_or(e.opened) opened,max(l.locations) locations FROM scope_records m JOIN raw_evidence e USING(record_key) JOIN partner_locations l USING(publication_key) GROUP BY m.publication_key
)'''
  queries={'overview':prefix+''' SELECT COUNT(DISTINCT publication_key) total,COUNT(DISTINCT publication_key) FILTER(WHERE pdf) pdf,COUNT(DISTINCT publication_key) FILTER(WHERE marked) marked,COUNT(DISTINCT publication_key) FILTER(WHERE opened) opened,COUNT(DISTINCT publication_key) FILTER(WHERE NOT pdf AND locations>0) outside FROM pubs''','access':prefix+' SELECT access_bits,COUNT(DISTINCT publication_key) publications FROM pubs GROUP BY access_bits ORDER BY access_bits','entries':'''WITH scope_records AS (SELECT * FROM baseline.publication_memberships WHERE '''+where+''') SELECT COUNT(DISTINCT (f.record_key,f.file_ordinal)) entries FROM baseline.input_files f JOIN scope_records r USING(record_key) WHERE hosting='Institutional' AND format='PDF' AND uri IS NOT NULL'''}
  queries['redundancy']=prefix+" SELECT CASE WHEN locations=1 THEN '1' ELSE '2+' END pdf_locations,COUNT(DISTINCT publication_key) publications FROM pubs WHERE pdf GROUP BY ALL ORDER BY pdf_locations"
  queries['taverne_institution_years']=prefix+" , annual AS (SELECT i.institution_key,m.year,m.publication_key,bool_or(e.opened) opened FROM scope_records m JOIN raw_evidence e USING(record_key) JOIN v2_institution_rules i USING(repository) GROUP BY i.institution_key,m.year,m.publication_key) SELECT institution_key,year,COUNT(DISTINCT publication_key) publications,COUNT(DISTINCT publication_key) FILTER(WHERE opened) open_taverne_pdf FROM annual GROUP BY institution_key,year ORDER BY institution_key,year"
  queries['source_access_pdf']="""WITH raw AS (SELECT m.*,CASE access_raw WHEN 'http://purl.org/coar/access_right/c_abf2' THEN 1 WHEN 'http://purl.org/coar/access_right/c_f1cf' THEN 4 WHEN 'http://purl.org/coar/access_right/c_16ec' THEN 2 WHEN 'http://purl.org/coar/access_right/c_14cb' THEN 8 ELSE 0 END raw_access FROM baseline.publication_memberships m WHERE """+where+"""), p AS (SELECT r.raw_access,r.publication_key,coalesce(bool_or(f.hosting='Institutional' AND f.format='PDF' AND f.uri IS NOT NULL),false) pdf FROM raw r LEFT JOIN baseline.input_files f USING(record_key) GROUP BY r.raw_access,r.publication_key) SELECT raw_access,COUNT(DISTINCT publication_key),COUNT(DISTINCT publication_key) FILTER(WHERE pdf),COUNT(DISTINCT publication_key) FILTER(WHERE NOT pdf) FROM p GROUP BY raw_access ORDER BY raw_access"""
  case={'name':name,'where':where,'results':{}}
  for key,q in queries.items():
   (out/(name+'-'+key+'.sql')).write_text(q+';\n');case['results'][key]=rows(c,q);(out/(name+'-'+key+'.json')).write_text(json.dumps(case['results'][key],indent=2,default=str)+'\n')
  # Compare an independently aggregated stage query with the source reference.
  expected=case['results']['overview']['rows'][0];cur=c.execute('''WITH p AS (SELECT publication_key,bit_or(flags) flags,bit_or(pdf_access_bits) mask,max(pdf_repositories) loc FROM v2_memberships WHERE '''+where+''' GROUP BY publication_key) SELECT COUNT(DISTINCT publication_key),COUNT(DISTINCT publication_key) FILTER(WHERE flags&1<>0),COUNT(DISTINCT publication_key) FILTER(WHERE flags&2048<>0),COUNT(DISTINCT publication_key) FILTER(WHERE flags&4096<>0),COUNT(DISTINCT publication_key) FILTER(WHERE flags&1=0 AND loc>0) FROM p''').fetchone();assert list(cur)==list(expected),(name,cur,expected)
  refs.append(case)
 (out/'source-reference.json').write_text(json.dumps(refs,indent=2,default=str)+'\n')
 # Production SQL on deliberate false-positive fixtures, independent expected results.
 f=duckdb.connect();f.execute('CREATE TABLE publication_memberships(record_key VARCHAR)');f.executemany('INSERT INTO publication_memberships VALUES (?)',[(str(i),) for i in range(1,9)])
 f.execute('CREATE TABLE input_files(record_key VARCHAR,file_ordinal INTEGER,file_licences JSON,source_file_json JSON,hosting VARCHAR,format VARCHAR,uri VARCHAR,file_access VARCHAR)')
 OA='http://purl.org/coar/access_right/c_abf2';EMB='http://purl.org/coar/access_right/c_f1cf';META='http://purl.org/coar/access_right/c_14cb';lic=lambda codes:json.dumps([{'#text':v} for v in codes])
 fixture=[('1',1,lic(['taverne']),'{}','Institutional','PDF','https://inst/1.pdf',EMB),('1',2,lic(['cc_by']),'{}','Institutional','PDF','https://inst/2.pdf',OA),('2',1,lic(['cc_by','taverne']),'{}','Institutional','PDF','https://inst/3.pdf',OA),('3',1,lic(['taverne']),'{}','Institutional','Other','https://inst/4.docx',OA),('3',2,lic(['cc_by']),'{}','Institutional','PDF','https://inst/5.pdf',OA),('5',1,None,'{}','Institutional','PDF','https://inst/6.pdf','closed'),('6',1,lic(['taverne']),'{}','External / unrecognised','PDF','https://publisher/7.pdf',OA),('7',1,None,'{}','Institutional','PDF','https://inst/8.pdf',None),('8',1,None,'{}','Institutional','PDF','https://inst/9.pdf',META)]
 f.executemany('INSERT INTO input_files VALUES (?,?,?,?,?,?,?,?)',fixture)
 stages=re.split(r'^-- @stage (\w+)\s*$',(HERE/'stages.sql').read_text(),flags=re.M)
 for name,sql in zip(stages[1::2],stages[2::2]):
  if name in ['v2_partner_publication_evidence','v2_record_facts']:break
  f.execute(sql)
 actual={r[0]:r[1:] for r in f.execute('SELECT record_key,pdf_access_bits,linked_taverne_pdf,linked_open_taverne_pdf FROM v2_record_file_facts').fetchall()}
 expected={'1':(5,True,False),'2':(1,True,True),'3':(1,False,False),'4':(0,False,False),'5':(2,False,False),'6':(0,False,False),'7':(16,False,False),'8':(64,False,False)};assert actual==expected,(actual,expected)
 (out/'verify.py').write_bytes(Path(__file__).read_bytes())
 report={'passed':True,'verification_code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'independent_source_selections':[r['name'] for r in refs],'semantic_fixtures':8,'guarantees':['same-file linkage','all licence entries','no cross-file openness splicing','PDF proxy retained','external publisher excluded','no-file not Closed','missing file access explicit','Metadata only source code not Closed'],'source_snapshot':manifest['source_snapshot_id']};(out/'verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
