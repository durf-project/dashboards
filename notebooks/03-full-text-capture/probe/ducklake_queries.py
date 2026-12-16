"""Compile standalone, read-only DuckLake queries from the exact retained stage SQL.

The public query needs only lake.cris.publications. Every derived field and
the versioned host rules are defined inside WITH; no local table is assumed.
"""
import re

PARENT_STAGES=['bronze','identity','record_versions','records','file_entries','files','record_files']
PUBLICATION_STAGES=['author_records','taverne_markers','identity_candidates','title_dois','publication_records','publication_summary','publication_memberships']


def select_body(sql,name):
    match=re.match(r'\s*CREATE\s+(?:OR\s+REPLACE\s+)?(?:TABLE|VIEW)\s+'+re.escape(name)+r'\s+AS\s+([\s\S]*)',sql,re.I)
    if not match:raise ValueError('Cannot compile retained stage '+name)
    return match.group(1).strip().rstrip(';')


def literal(value):return "'"+value.replace("'","''")+"'"


def prefix(parent_sql,stage_sql,host_policy):
    rules=[(repo,domain) for repo,domains in host_policy['repositories'].items() for domain in domains]
    hosts='host_rules(repository, domain) AS (VALUES\n  '+',\n  '.join('('+literal(r)+', '+literal(d)+')' for r,d in rules)+')'
    ctes=[hosts]
    for name in PARENT_STAGES:
        body=select_body(parent_sql[name],name)
        if name=='bronze' and 'lake.cris.publications' not in body:
            raise ValueError('The retained source SQL is not a direct DuckLake projection')
        if name=='records':body+="\nAND NOT starts_with(publication_type, 'COAR') AND publication_type <> 'Doctoral thesis'"
        ctes.append(name+' AS (\n'+body+'\n)')
    ctes.append('authors_source AS (\n'+select_body(parent_sql['authors_source'],'authors_source')+'\n)')
    ctes.append('publishers_source AS (\n'+select_body(parent_sql['publishers_source'],'publishers_source')+'\n)')
    rules=host_policy['publisher_aliases']
    ctes.append('publisher_aliases(normalized_name,parent_group) AS (VALUES '+','.join('('+literal(a)+','+literal(b)+')' for a,b in rules)+')')
    aliases={'input_publishers':'publishers_source','input_authors':'authors_source','input_records':'records','input_record_files':'record_files','input_files':'files'}
    for name in PUBLICATION_STAGES+['publisher_records','publisher_memberships']:
        body=select_body(stage_sql[name],name)
        for source,target in aliases.items():body=re.sub(r'\b'+source+r'\b',target,body)
        ctes.append(name+' AS (\n'+body+'\n)')
    return 'WITH\n'+',\n\n'.join(ctes)


def complete(cte_prefix,metric_sql):
    if not re.match(r'^\s*WITH\s+',metric_sql,re.I):raise ValueError('Metric must start with a scoped WITH clause')
    return cte_prefix+',\n\n'+re.sub(r'^\s*WITH\s+','',metric_sql,count=1,flags=re.I)
