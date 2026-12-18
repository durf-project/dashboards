"""One registry for inspected SQL, retained checks and UI query panels."""
def registry():
 p='''WITH selected AS (SELECT * FROM v2_memberships WHERE $WHERE), pubs AS (
 SELECT publication_key,bit_or(flags) flags,bit_or(pdf_access_bits) file_access_bits,bit_or(pdf_licence_bits) licence_bits,max(pdf_repositories) pdf_repositories
 FROM selected GROUP BY publication_key
)'''
 queries={
 'overview':('Selected scholarly publications and institutional PDF evidence',p+''' SELECT COUNT(DISTINCT publication_key) publications,COUNT(DISTINCT publication_key) FILTER(WHERE flags&1<>0) with_pdf,COUNT(DISTINCT publication_key) FILTER(WHERE flags&1=0) no_pdf,COUNT(DISTINCT publication_key) FILTER(WHERE flags&1=0 AND pdf_repositories>0) pdf_outside_selection FROM pubs;'''),
 'file_access':('Access of the attached institutional PDFs',p+''' SELECT file_access_bits,COUNT(DISTINCT publication_key) publications FROM pubs GROUP BY file_access_bits ORDER BY file_access_bits;'''),
 'licences':('Exact combinations of reported PDF licence categories',p+''' SELECT licence_bits,COUNT(DISTINCT publication_key) publications FROM pubs WHERE flags&1<>0 GROUP BY licence_bits ORDER BY publications DESC;'''),
 'taverne':('Same-file Taverne marker and explicit Open access; denominator all selected publications',p+''' SELECT COUNT(DISTINCT publication_key) publications,COUNT(DISTINCT publication_key) FILTER(WHERE flags&1<>0) with_pdf,COUNT(DISTINCT publication_key) FILTER(WHERE flags&2048<>0) marked_pdf,COUNT(DISTINCT publication_key) FILTER(WHERE flags&4096<>0) open_taverne_pdf,COUNT(DISTINCT publication_key) FILTER(WHERE flags&64<>0) legacy_marker FROM pubs;'''),
 'legacy_taverne_pdf':('Historical v1.1 Taverne marker plus any PDF; PDF-bearing denominator',p+''' SELECT COUNT(DISTINCT publication_key) FILTER(WHERE flags&65=65) legacy_taverne_pdf,COUNT(DISTINCT publication_key) FILTER(WHERE flags&1<>0) with_pdf FROM pubs;'''),
 'redundancy':('Partner-snapshot PDF locations among selected PDF-bearing publications',p+''' SELECT CASE WHEN pdf_repositories=0 THEN '0' WHEN pdf_repositories=1 THEN '1' ELSE '2+' END pdf_locations,COUNT(DISTINCT publication_key) publications FROM pubs WHERE flags&1<>0 GROUP BY ALL;'''),
 'registered_records':('Distinct source record identities: reconciliation only','''WITH selected AS (SELECT * FROM v2_record_facts WHERE $WHERE) SELECT COUNT(DISTINCT record_key) source_records,COUNT(DISTINCT publication_key) publications FROM selected;'''),
 'file_entries':('Institutional PDF entries, not deduplicated scholarly publications','''WITH selected AS (SELECT * FROM v2_record_facts WHERE $WHERE) SELECT f.file_access_bit,COUNT(DISTINCT f.file_entry_key) pdf_entries FROM selected r JOIN v2_file_facts f USING(record_key) WHERE f.eligible_pdf GROUP BY f.file_access_bit;'''),
 }
 for name,col in [('years','year'),('types','publication_type'),('institutions','institution_key')]:
  queries[name]=('Publication and PDF counts by '+col,'''WITH selected AS (SELECT * FROM v2_memberships WHERE $WHERE), pubs AS (
 SELECT '''+col+''',publication_key,bit_or(flags) flags FROM selected GROUP BY '''+col+''',publication_key
) SELECT '''+col+''',COUNT(DISTINCT publication_key) publications,COUNT(DISTINCT publication_key) FILTER(WHERE flags&1<>0) with_pdf FROM pubs GROUP BY '''+col+' ORDER BY '+col+';')
 queries['publishers']=('Publisher-specific gaps; shared publications counted once per selected publisher assignment','''WITH selected AS (SELECT * FROM v2_memberships WHERE $WHERE), pubs AS (
 SELECT publication_key,bool_or(flags&1<>0) pdf,bool_or(publisher_status='multiple_publishers') source_error,
 COUNT(DISTINCT publisher_group) FILTER(WHERE publisher_status='valid') publisher_groups,
 min(publisher_group) FILTER(WHERE publisher_status='valid') publisher_group
 FROM selected GROUP BY publication_key
) SELECT publisher_group,COUNT(DISTINCT publication_key) publications,
 COUNT(DISTINCT publication_key) FILTER(WHERE NOT pdf) missing_pdf
 FROM pubs WHERE NOT source_error AND publisher_groups=1 GROUP BY publisher_group ORDER BY missing_pdf DESC,publications DESC,publisher_group;''')
 queries['publisher_years']=('Publisher gaps by publication year','''WITH selected AS (SELECT * FROM v2_memberships WHERE $WHERE), pubs AS (
 SELECT year,publication_key,bool_or(flags&1<>0) pdf,bool_or(publisher_status='multiple_publishers') source_error,
 COUNT(DISTINCT publisher_group) FILTER(WHERE publisher_status='valid') publisher_groups,min(publisher_group) FILTER(WHERE publisher_status='valid') publisher_group
 FROM selected GROUP BY year,publication_key
) SELECT year,publisher_group,COUNT(DISTINCT publication_key) publications,COUNT(DISTINCT publication_key) FILTER(WHERE NOT pdf) missing_pdf
 FROM pubs WHERE NOT source_error AND publisher_groups=1 GROUP BY year,publisher_group ORDER BY year,missing_pdf DESC,publisher_group;''')
 for suffix,col in [('years','year'),('institutions','institution_key')]:
  grouped='''WITH selected AS (SELECT * FROM v2_memberships WHERE $WHERE), pubs AS (
 SELECT '''+col+''',publication_key,bit_or(flags) flags,bit_or(pdf_access_bits) mask,max(pdf_repositories) locations FROM selected GROUP BY '''+col+''',publication_key
 )'''
  queries['access_'+suffix]=('Attached-PDF access combinations by '+col,grouped+' SELECT '+col+',mask,COUNT(DISTINCT publication_key) publications FROM pubs GROUP BY '+col+',mask;')
  queries['redundancy_'+suffix]=('Partner-snapshot PDF locations among selected PDF-bearing publications by '+col,grouped+" SELECT "+col+",CASE WHEN locations=0 THEN '0' WHEN locations=1 THEN '1' ELSE '2+' END pdf_locations,COUNT(DISTINCT publication_key) publications FROM pubs WHERE flags&1<>0 GROUP BY ALL;")
  queries['taverne_'+suffix]=('Same-file open Taverne evidence by '+col,grouped+' SELECT '+col+',COUNT(DISTINCT publication_key) publications,COUNT(DISTINCT publication_key) FILTER(WHERE flags&4096<>0) open_taverne_pdf FROM pubs GROUP BY '+col+';')
 queries['source_access_counts']=('Distinct publication-access counts; repeated identical reports collapse','''WITH selected AS (SELECT * FROM v2_memberships WHERE $WHERE) SELECT access_bit,COUNT(DISTINCT publication_key) publications FROM selected WHERE access_bit IN ($ACCESS_TYPES) GROUP BY access_bit ORDER BY access_bit;''')
 queries['source_access_quality']=('Multiple source access reports across and within institutions','''WITH selected AS (SELECT * FROM v2_memberships WHERE $WHERE), org_types AS (
 SELECT publication_key,institution_key,list_sort(list(DISTINCT access_bit)) reported_types FROM selected WHERE access_bit IN ($ACCESS_TYPES) GROUP BY publication_key,institution_key
 ), per_pub AS (
 SELECT publication_key,COUNT(*) institutions,COUNT(DISTINCT reported_types) different_sets,bool_or(len(reported_types)>1) within_institution FROM org_types GROUP BY publication_key
 ), pair_counts AS (SELECT publication_key,COUNT(DISTINCT access_bit) accesses FROM selected WHERE access_bit IN ($ACCESS_TYPES) GROUP BY publication_key)
 SELECT COUNT(DISTINCT p.publication_key) publications,coalesce(SUM(c.accesses),0) access_counts,COUNT(DISTINCT p.publication_key) FILTER(WHERE c.accesses>1) multiple_access,COUNT(DISTINCT p.publication_key) FILTER(WHERE p.institutions>1 AND p.different_sets>1) cross_institution,COUNT(DISTINCT p.publication_key) FILTER(WHERE p.within_institution) within_institution FROM per_pub p JOIN pair_counts c USING(publication_key);''')
 for suffix,dimension in [('',None),('_institutions','institution_key'),('_years','year')]:
  dims=(dimension+',') if dimension else ''
  queries['source_access_pdf'+suffix]=('Institutional PDF evidence within each source-reported publication access category'+(' by '+dimension if dimension else ''),"""WITH selected AS (SELECT * FROM v2_memberships WHERE $WHERE), category_publications AS (
 SELECT """+dims+"""access_bit,publication_key,bool_or(flags&1<>0) pdf FROM selected WHERE access_bit IN ($ACCESS_TYPES) GROUP BY """+dims+"""access_bit,publication_key
 ) SELECT """+dims+"""access_bit,COUNT(DISTINCT publication_key) publications,COUNT(DISTINCT publication_key) FILTER(WHERE pdf) with_pdf,COUNT(DISTINCT publication_key) FILTER(WHERE NOT pdf) no_pdf FROM category_publications GROUP BY """+dims+"""access_bit ORDER BY """+dims+"""access_bit;""")
 queries['taverne_institution_years']=('Annual Taverne counts within each institution; local institution search preserves global filters',"""WITH selected AS (SELECT * FROM v2_memberships WHERE $WHERE), pubs AS (
 SELECT institution_key,year,publication_key,bit_or(flags) flags FROM selected GROUP BY institution_key,year,publication_key
 ) SELECT institution_key,year,COUNT(DISTINCT publication_key) publications,COUNT(DISTINCT publication_key) FILTER(WHERE flags&4096<>0) open_taverne_pdf FROM pubs GROUP BY institution_key,year ORDER BY institution_key,year;""")
 queries['file_licence_codes']=('Exact source licence combinations; attachment-entry counts','''WITH selected AS (SELECT * FROM v2_record_facts WHERE $WHERE) SELECT coalesce(nullif(array_to_string(f.licence_codes,' + '),''),'Not reported') licence_codes,COUNT(DISTINCT f.file_entry_key) pdf_entries FROM selected r JOIN v2_file_facts f USING(record_key) WHERE f.eligible_pdf GROUP BY f.licence_codes ORDER BY pdf_entries DESC;''')
 detail_sql=queries['publishers'][1].replace('bool_or(flags&1<>0) pdf,', 'bool_or(flags&1<>0) pdf,list(DISTINCT access_bit) reported_access,')
 detail_sql=detail_sql.replace('missing_pdf\n FROM pubs', 'missing_pdf,\n '+',\n '.join('COUNT(DISTINCT publication_key) FILTER(WHERE list_contains(reported_access,'+str(bit)+') AND '+str(bit)+' IN ($ACCESS_TYPES)) '+name for bit,name in [(1,'access_open'),(4,'access_embargoed'),(2,'access_restricted'),(8,'access_metadata_only'),(0,'access_unknown')])+'\n FROM pubs')
 queries['publisher_detail']=('Publisher detail and distinct publication/source-access counts; repeated reports collapse and category counts can overlap',detail_sql)
 return {key:{'name':name,'sql':sql,'unit':'deduplicated publication_key unless explicitly stated otherwise'} for key,(name,sql) in queries.items()}
if __name__=='__main__':
 import json
 from pathlib import Path
 (Path(__file__).parent/'metric-definitions.json').write_text(json.dumps(registry(),indent=2)+'\n')
