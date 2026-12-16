-- Inspectable reference for matching and PDF rules at this retained source snapshot.
WITH
host_rules(repository, domain) AS (VALUES
  ('pure.buas.nl', 'buas.nl'),
  ('pure.uvt.nl', 'uvt.nl'),
  ('pure.uvt.nl', 'tilburguniversity.edu'),
  ('research.uvh.nl', 'uvh.nl'),
  ('cris.maastrichtuniversity.nl', 'maastrichtuniversity.nl'),
  ('pure.amsterdamumc.nl', 'amsterdamumc.nl'),
  ('pure.hva.nl', 'hva.nl'),
  ('pure.knaw.nl', 'knaw.nl'),
  ('research.hanze.nl', 'hanze.nl'),
  ('ris.utwente.nl', 'utwente.nl'),
  ('pure.eur.nl', 'eur.nl'),
  ('pure.pthu.nl', 'pthu.nl'),
  ('pure.rug.nl', 'rug.nl'),
  ('pure.tue.nl', 'tue.nl'),
  ('research-portal.uu.nl', 'uu.nl'),
  ('research.vumc.nl', 'vumc.nl'),
  ('pure.uva.nl', 'uva.nl'),
  ('research.ou.nl', 'ou.nl'),
  ('research.vu.nl', 'vu.nl')),

bronze AS (
SELECT repository, repository_info.institution AS institution,
 repository_info.ror AS ror, header.identifier AS oai_id, header.datestamp AS datestamp,
 "@id" AS local_id, "pubt:Type"."#text" AS pubtype_uri,
 "cerif:Title"[1]."#text" AS title, "cerif:PublicationDate" AS publication_date,
 "cerif:DOI" AS doi_raw, "ar:Access" AS access_raw,
 "cerif:URL" AS landing_url, "cerif:License" AS publication_licences,
 "cerif:FileLocations" AS file_locations
 FROM lake.cris.publications AT (VERSION => 740)
),

identity AS (
SELECT *,
  md5(to_json(b)) AS source_row_hash,
  repository || '|' || COALESCE(NULLIF(trim(local_id), ''), NULLIF(trim(oai_id), ''),
    'unidentified:' || md5(to_json(b))) AS record_key,
  CASE WHEN NULLIF(trim(local_id), '') IS NOT NULL THEN 'local_id'
       WHEN NULLIF(trim(oai_id), '') IS NOT NULL THEN 'oai_id' ELSE 'content_fingerprint' END AS identity_basis,
  TRY_CAST(regexp_extract(publication_date, '^(\d{4})(?:-|$)', 1) AS INTEGER) AS year,
  CASE WHEN NULLIF(trim(doi_raw), '') IS NULL THEN NULL ELSE
    NULLIF(regexp_replace(lower(trim(doi_raw)), '^(https?://(dx\.)?doi\.org/|doi:\s*)', ''), '') END AS doi_normalized,
  title IS NULL AND pubtype_uri IS NULL AND publication_date IS NULL
    AND doi_raw IS NULL AND file_locations IS NULL AS ghost
FROM bronze b
),

record_versions AS (
SELECT *, row_number() OVER (
  PARTITION BY record_key ORDER BY datestamp DESC NULLS LAST, source_row_hash DESC
) AS version_rank FROM identity
),

records AS (
SELECT *, CASE
  WHEN pubtype_uri = 'http://purl.org/coar/resource_type/c_6501' THEN 'Journal article'
  WHEN pubtype_uri = 'http://purl.org/coar/resource_type/c_0640' THEN 'Journal'
  WHEN pubtype_uri = 'http://purl.org/coar/resource_type/c_3248' THEN 'Book part'
  WHEN pubtype_uri = 'http://purl.org/coar/resource_type/c_5794' THEN 'Conference paper'
  WHEN pubtype_uri = 'http://purl.org/coar/resource_type/c_db06' THEN 'Doctoral thesis'
  WHEN pubtype_uri = 'http://purl.org/coar/resource_type/c_2f33' THEN 'Book'
  WHEN pubtype_uri = 'http://purl.org/coar/resource_type/c_93fc' THEN 'Report'
  WHEN pubtype_uri = 'http://purl.org/coar/resource_type/c_dcae04bc' THEN 'Review article'
  WHEN pubtype_uri = 'http://purl.org/coar/resource_type/c_efa0' THEN 'Review'
  WHEN pubtype_uri = 'http://purl.org/coar/resource_type/c_8042' THEN 'Working paper'
  WHEN pubtype_uri IS NULL THEN 'Type not supplied'
  ELSE 'COAR ' || regexp_extract(pubtype_uri, '([^/]+)$', 1) END AS publication_type,
  regexp_full_match(coalesce(doi_normalized, ''), '10\.\d{4,9}/\S+') AS doi_usable
FROM record_versions WHERE NOT ghost AND version_rank = 1
AND NOT starts_with(publication_type, 'COAR') AND publication_type <> 'Doctoral thesis'
),

file_entries AS (
SELECT r.record_key, r.repository, r.institution, r.year, r.publication_type,
  ordinal AS file_ordinal, to_json(f) AS source_file_json,
  NULLIF(trim(f."cerif:URI"), '') AS uri,
  lower(NULLIF(trim(split_part(f."cerif:MimeType", ';', 1)), '')) AS mime,
  f."ar:Access" AS file_access, to_json(f."cerif:License") AS file_licences
FROM records r, UNNEST(r.file_locations."cerif:Medium") WITH ORDINALITY AS t(f, ordinal)
),

files AS (
WITH parsed AS (
  SELECT *,
    CASE WHEN regexp_matches(uri, '(?i)^https?://[^/?#]*@') THEN '' ELSE
      lower(regexp_extract(uri, '(?i)^https?://([a-z0-9.-]+)(?::\d+)?(?:[/?#]|$)', 1)) END AS host,
    lower(regexp_extract(split_part(split_part(uri, '?', 1), '#', 1), '\.([a-zA-Z0-9]{1,12})$', 1)) AS extension,
    row_number() OVER (PARTITION BY record_key, source_file_json ORDER BY file_ordinal) AS entry_rank
  FROM file_entries
), classified AS (
  SELECT *,
    CASE WHEN mime = 'application/pdf' THEN 'PDF'
         WHEN mime IS NOT NULL AND mime NOT IN ('application/octet-stream', 'binary/octet-stream') THEN 'Other'
         WHEN extension = 'pdf' THEN 'PDF'
         WHEN extension <> '' THEN 'Other' ELSE 'Unknown' END AS format,
    CASE WHEN mime IS NOT NULL AND mime NOT IN ('application/octet-stream', 'binary/octet-stream') THEN 'MIME'
         WHEN extension <> '' THEN 'URL extension' ELSE 'Unclassified' END AS format_basis,
    (mime = 'application/pdf' AND extension NOT IN ('', 'pdf')) OR
      (mime IS NOT NULL AND mime NOT IN ('application/pdf', 'application/octet-stream', 'binary/octet-stream') AND extension = 'pdf') AS format_conflict,
    CASE WHEN host = '' OR host IS NULL THEN 'Unknown'
         WHEN host = lower(repository) OR EXISTS (
           SELECT 1 FROM host_rules h WHERE h.repository = parsed.repository
             AND (parsed.host = h.domain OR ends_with(parsed.host, '.' || h.domain))
         ) THEN 'Institutional' ELSE 'External / unrecognised' END AS hosting
  FROM parsed
)
SELECT * EXCLUDE(entry_rank) FROM classified WHERE entry_rank = 1
),

record_files AS (
SELECT r.record_key, r.repository, r.institution, r.ror, r.year, r.publication_type,
  r.pubtype_uri, r.title, r.doi_raw, r.doi_normalized, r.doi_usable, r.oai_id,
  r.local_id, r.datestamp, r.identity_basis, r.source_row_hash,
  count(f.record_key) AS file_count,
  count(*) FILTER (WHERE hosting = 'Institutional' AND uri IS NOT NULL AND format = 'PDF') AS institutional_pdf_files,
  count(*) FILTER (WHERE hosting = 'Institutional' AND uri IS NOT NULL AND format = 'Other') AS institutional_other_files,
  count(*) FILTER (WHERE hosting = 'Institutional' AND uri IS NOT NULL AND format = 'Unknown') AS institutional_unknown_files,
  count(*) FILTER (WHERE hosting = 'External / unrecognised') AS external_files,
  count(*) FILTER (WHERE hosting = 'Unknown') AS unknown_host_files,
  count(*) FILTER (WHERE format_conflict) AS format_conflicts,
  count(*) FILTER (WHERE format = 'PDF') AS any_pdf_files
FROM records r LEFT JOIN files f USING(record_key)
GROUP BY ALL
),

authors_source AS (
SELECT repository, "@id" AS local_id, header.identifier AS oai_id,
      repository || '|' || coalesce(nullif(trim("@id"),''),nullif(trim(header.identifier),'')) AS record_key,
      list_transform("cerif:Authors"."cerif:Author",
        author -> author."cerif:Person"."cerif:PersonName"."cerif:FamilyNames") AS author_surnames_raw
      FROM lake.cris.publications AT (VERSION => 740)
),

publishers_source AS (
SELECT repository, "@id" AS local_id, header.identifier AS oai_id,
      repository || '|' || coalesce(nullif(trim("@id"),''),nullif(trim(header.identifier),'')) AS record_key,
      "cerif:Publishers"."cerif:Publisher" AS publisher_entries_raw
      FROM lake.cris.publications AT (VERSION => 740)
),

publisher_aliases(normalized_name,parent_group) AS (VALUES ('academic press','Elsevier'),('academic press inc','Elsevier'),('american chemical society','American Chemical Society'),('american chemical society acs','American Chemical Society'),('biomed central','Springer Nature'),('biomed central ltd','Springer Nature'),('blackwell','Wiley'),('blackwell publishing','Wiley'),('blackwell publishing ltd','Wiley'),('blackwell science','Wiley'),('blackwell science ltd','Wiley'),('bmc','Springer Nature'),('bmj','BMJ'),('bmj publishing group','BMJ'),('bmj publishing group limited','BMJ'),('bmj publishing group ltd','BMJ'),('brill','Brill'),('brill academic publishers','Brill'),('brill academic publishers inc','Brill'),('brill rodopi','Brill'),('cambridge university press','Cambridge University Press'),('cambridge university press and assessment','Cambridge University Press'),('cambridge university press cup','Cambridge University Press'),('cell press','Elsevier'),('churchill livingstone','Elsevier'),('crc press','Taylor & Francis'),('elsevier','Elsevier'),('elsevier b v','Elsevier'),('elsevier bv','Elsevier'),('elsevier health sciences','Elsevier'),('elsevier inc','Elsevier'),('elsevier ireland ltd','Elsevier'),('elsevier limited','Elsevier'),('elsevier ltd','Elsevier'),('elsevier masson','Elsevier'),('elsevier north holland','Elsevier'),('elsevier sci ltd','Elsevier'),('elsevier science','Elsevier'),('elsevier science b v','Elsevier'),('elsevier science inc','Elsevier'),('elsevier science ltd','Elsevier'),('elsevier science publishers','Elsevier'),('elsevier science publishers b v','Elsevier'),('elsevier science publishers bv','Elsevier'),('elsevier science publishing co inc','Elsevier'),('elsevier science publishing company inc','Elsevier'),('elsevier singapore pte ltd','Elsevier'),('frontiers','Frontiers'),('frontiers media','Frontiers'),('frontiers media s a','Frontiers'),('frontiers media sa','Frontiers'),('ieee','IEEE'),('ieee computer society','IEEE'),('institute of electrical and electronics engineers','IEEE'),('institute of electrical and electronics engineers inc','IEEE'),('institute of physics','IOP Publishing'),('institute of physics iop','IOP Publishing'),('institute of physics publishing','IOP Publishing'),('institute of physics publishing ltd','IOP Publishing'),('iop publishing','IOP Publishing'),('iop publishing ltd','IOP Publishing'),('john wiley and sons','Wiley'),('john wiley and sons inc','Wiley'),('john wiley and sons ltd','Wiley'),('kluwer academic','Springer Nature'),('kluwer academic publishers','Springer Nature'),('kluwer academic publishers group','Springer Nature'),('koninklijke brill','Brill'),('koninklijke brill nv','Brill'),('koninklijke brill nv leiden','Brill'),('lippincott raven','Wolters Kluwer'),('lippincott williams and wilkins','Wolters Kluwer'),('lippincott williams and wilkins inc','Wolters Kluwer'),('lippincott williams and wilkins ltd','Wolters Kluwer'),('mdpi','MDPI'),('mdpi ag','MDPI'),('mosby','Elsevier'),('multidisciplinary digital publishing institute','MDPI'),('multidisciplinary digital publishing institute mdpi','MDPI'),('nature','Springer Nature'),('nature portfolio','Springer Nature'),('nature publishing group','Springer Nature'),('nature research','Springer Nature'),('north holland','Elsevier'),('oup','Oxford University Press'),('oxford university press','Oxford University Press'),('oxford university press oup','Oxford University Press'),('palgrave','Springer Nature'),('palgrave macmillan','Springer Nature'),('pergamon','Elsevier'),('pergamon press','Elsevier'),('plos','PLOS'),('psychology press','Taylor & Francis'),('public library of science','PLOS'),('public library of science plos','PLOS'),('rodopi','Brill'),('routledge','Taylor & Francis'),('routledge taylor and francis group','Taylor & Francis'),('royal society of chemistry','Royal Society of Chemistry'),('royal society of chemistry rsc','Royal Society of Chemistry'),('sage','Sage'),('sage publications','Sage'),('sage publications inc','Sage'),('sage publications limited','Sage'),('sage publications ltd','Sage'),('saunders','Elsevier'),('springer','Springer Nature'),('springer berlin','Springer Nature'),('springer berlin heidelberg','Springer Nature'),('springer cham','Springer Nature'),('springer heidelberg','Springer Nature'),('springer international publishing','Springer Nature'),('springer international publishing ag','Springer Nature'),('springer international publishing switzerland','Springer Nature'),('springer nature','Springer Nature'),('springer nature limited','Springer Nature'),('springer nature singapore pte ltd','Springer Nature'),('springer nature switzerland ag','Springer Nature'),('springer netherlands','Springer Nature'),('springer new york','Springer Nature'),('springer science and business media','Springer Nature'),('springer science and business media b v','Springer Nature'),('springer science and business media deutschland gmbh','Springer Nature'),('springer science and business media llc','Springer Nature'),('springer science business media','Springer Nature'),('springer science business media b v','Springer Nature'),('springer science business media dordrecht','Springer Nature'),('springer science business media llc','Springer Nature'),('springer singapore','Springer Nature'),('springer us','Springer Nature'),('springer verlag','Springer Nature'),('springer verlag berlin heidelberg','Springer Nature'),('springer verlag gmbh','Springer Nature'),('taylor and francis','Taylor & Francis'),('taylor and francis group','Taylor & Francis'),('taylor and francis inc','Taylor & Francis'),('taylor and francis informa','Taylor & Francis'),('taylor and francis ltd','Taylor & Francis'),('taylor and francis routledge','Taylor & Francis'),('w b saunders','Elsevier'),('w b saunders ltd','Elsevier'),('wiley','Wiley'),('wiley blackwell','Wiley'),('wiley blackwell publishing ltd','Wiley'),('wiley liss','Wiley'),('wiley liss inc','Wiley'),('wiley vch','Wiley'),('wiley vch verlag','Wiley'),('wiley vch verlag gmbh','Wiley'),('wiley vch verlag gmbh and co kgaa','Wiley'),('wolters kluwer','Wolters Kluwer'),('wolters kluwer health','Wolters Kluwer'),('wolters kluwer health inc','Wolters Kluwer')),

author_records AS (
WITH names AS (
  SELECT r.record_key,a.author_surnames_raw,
    coalesce(len(a.author_surnames_raw),0) AS author_count,
    list_transform(a.author_surnames_raw, name ->
      nullif(lower(nfc_normalize(regexp_replace(trim(name), '\s+', ' ', 'g'))),'')) AS normalized_surnames
  FROM records r LEFT JOIN authors_source a USING(record_key)
), completeness AS (
  SELECT *,coalesce(author_count>0 AND len(list_filter(normalized_surnames,name -> name IS NULL))=0,false) AS author_list_complete
  FROM names
)
SELECT *,CASE WHEN author_list_complete THEN to_json(list_sort(normalized_surnames)) ELSE NULL END AS author_signature
FROM completeness
),

taverne_markers AS (
SELECT record_key, 'first licence of first file' AS source_field, file_licences AS evidence
FROM files
WHERE file_ordinal=1 AND json_extract_string(file_licences, '$[0]."#text"')='taverne'
),

identity_candidates AS (
SELECT m.record_key, m.repository, m.institution, m.year, m.publication_type,
  m.title, NULLIF(regexp_replace(lower(trim(m.title)), '\s+', ' ', 'g'), '') AS title_normalized,
  m.doi_normalized, m.doi_usable,
  m.institutional_pdf_files > 0 AS local_pdf,
  m.institutional_other_files > 0 AS local_other,
  m.institutional_unknown_files > 0 AS unknown_format,
  m.any_pdf_files > 0 AS any_pdf,
  m.external_files > 0 AS external_host,
  m.unknown_host_files > 0 AS unknown_host,
  m.file_count = 0 AS no_file_information,
  m.format_conflicts > 0 AS format_conflict,
  coalesce(t.marker, false) AS taverne,
  r.access_raw,a.author_count,a.author_list_complete,a.author_signature,
  CASE r.access_raw
    WHEN 'http://purl.org/coar/access_right/c_abf2' THEN 1
    WHEN 'http://purl.org/coar/access_right/c_16ec' THEN 2
    WHEN 'http://purl.org/coar/access_right/c_f1cf' THEN 4
    WHEN 'http://purl.org/coar/access_right/c_14cb' THEN 8
    ELSE 0 END AS access_bit
FROM record_files m JOIN records r USING (record_key)
JOIN author_records a USING(record_key)
LEFT JOIN (SELECT record_key, true AS marker FROM taverne_markers GROUP BY record_key) t USING(record_key)
),

title_dois AS (
SELECT title_normalized, year, author_signature, count(DISTINCT doi_normalized) AS doi_count,
  min(doi_normalized) AS sole_doi
FROM identity_candidates
WHERE doi_usable AND title_normalized IS NOT NULL AND year IS NOT NULL AND author_list_complete
GROUP BY title_normalized, year, author_signature
),

publication_records AS (
SELECT r.*,
  CASE WHEN doi_usable THEN 'doi:' || doi_normalized
       WHEN title_normalized IS NULL OR year IS NULL OR NOT author_list_complete THEN 'record:' || record_key
       WHEN d.doi_count = 1 THEN 'doi:' || d.sole_doi
       ELSE 'title-year-authors:' || sha256(to_json(struct_pack(title := title_normalized, year := r.year, authors := r.author_signature))) END AS publication_key,
  CASE WHEN doi_usable THEN 'DOI'
       WHEN title_normalized IS NULL OR year IS NULL OR NOT author_list_complete THEN 'Separate record (incomplete matching fields)'
       WHEN d.doi_count = 1 THEN 'Title/year/surnames to one DOI'
       ELSE 'Title/year/surnames' END AS match_basis,
  coalesce(d.doi_count > 1, false) AND NOT doi_usable AS ambiguous_title_year
FROM identity_candidates r LEFT JOIN title_dois d USING(title_normalized,year,author_signature)
),

publication_summary AS (
SELECT row_number() OVER (ORDER BY publication_key) - 1 AS publication_id, publication_key,
  count(DISTINCT record_key) AS source_records,
  count(DISTINCT repository) FILTER(WHERE local_pdf) AS pdf_repositories,
  bool_or(any_pdf) AS any_pdf_anywhere,
  bool_or(local_pdf) AS institutional_pdf_anywhere,
  bool_or(taverne) AS taverne_anywhere,
  bool_or(NOT doi_usable) AS title_year_used,
  bool_or(ambiguous_title_year) AS ambiguous_title_year,
  count(DISTINCT doi_normalized) FILTER(WHERE doi_usable) AS distinct_dois
FROM publication_records WHERE publication_key IS NOT NULL GROUP BY publication_key
),

publication_memberships AS (
SELECT r.*, s.publication_id, s.pdf_repositories, s.any_pdf_anywhere,
  s.institutional_pdf_anywhere, s.source_records AS entity_source_records,
  local_other AND NOT coalesce(s.any_pdf_anywhere,false) AND r.publication_key IS NOT NULL AS nonpdf_only,
  local_other AND NOT local_pdf AND coalesce(s.any_pdf_anywhere,false) AS pdf_connection_flag
FROM publication_records r LEFT JOIN publication_summary s USING(publication_key)
),

publisher_records AS (
WITH supplied AS (
  SELECT r.record_key,coalesce(len(p.publisher_entries_raw),0) AS publisher_entry_count,
    p.publisher_entries_raw,
    CASE WHEN len(p.publisher_entries_raw)=1 THEN coalesce(
      list_filter(p.publisher_entries_raw[1]."cerif:OrgUnit"."cerif:Name",n -> lower(n."@xml:lang") IN ('en','eng') AND nullif(trim(n."#text"),'') IS NOT NULL)[1]."#text",
      list_filter(p.publisher_entries_raw[1]."cerif:OrgUnit"."cerif:Name",n -> nullif(trim(n."#text"),'') IS NOT NULL)[1]."#text") END AS publisher_raw
  FROM records r LEFT JOIN publishers_source p USING(record_key)
), names AS (
  SELECT *,nullif(trim(regexp_replace(lower(nfc_normalize(replace(trim(publisher_raw),'&',' and '))), '[^\p{L}\p{N}]+',' ','g')),'') AS publisher_normalized
  FROM supplied
)
SELECT n.*,CASE WHEN publisher_entry_count>1 THEN 'multiple_publishers'
  WHEN publisher_normalized IS NULL THEN 'missing' ELSE 'valid' END AS publisher_status,
  CASE WHEN publisher_entry_count=1 AND publisher_normalized IS NOT NULL
    THEN coalesce(a.parent_group,publisher_normalized) END AS publisher_group,
  CASE WHEN a.parent_group IS NOT NULL THEN 'exact parent alias' ELSE 'reported name; parent unmapped' END AS mapping_basis
FROM names n LEFT JOIN publisher_aliases a ON n.publisher_normalized=a.normalized_name
),

publisher_memberships AS (
SELECT m.*,coalesce(nullif(r.ror,''),'institution:'||r.institution,'repository:'||r.repository) AS organisation_key,
  p.publisher_group,p.publisher_status,p.mapping_basis
FROM publication_memberships m JOIN records r USING(record_key)
JOIN publisher_records p USING(record_key)
),
v2_institution_rules AS (SELECT * FROM (VALUES ('cris.maastrichtuniversity.nl','maastricht','Maastricht University',true),('pure.amsterdamumc.nl','amsterdamumc','Amsterdam UMC (AMC / VUmc)',true),('pure.buas.nl','source:pure.buas.nl','NHTV Breda University of Applied Sciences',false),('pure.eur.nl','source:pure.eur.nl','Erasmus University Rotterdam',false),('pure.hva.nl','source:pure.hva.nl','Amsterdam University of Applied Sciences',false),('pure.knaw.nl','source:pure.knaw.nl','Royal Netherlands Academy of Arts and Sciences',false),('pure.pthu.nl','source:pure.pthu.nl','Protestant Theological University',false),('pure.rug.nl','groningen','University of Groningen',true),('pure.tue.nl','eindhoven','Eindhoven University of Technology',true),('pure.uva.nl','uva','University of Amsterdam',true),('pure.uvt.nl','tilburg','Tilburg University',true),('research-portal.uu.nl','utrecht','Utrecht University',true),('research.hanze.nl','source:research.hanze.nl','Hanze University of Applied Sciences Groningen',false),('research.ou.nl','open','Open University',true),('research.uvh.nl','humanistic','University of Humanistic Studies',true),('research.vu.nl','vu','Vrije Universiteit Amsterdam',true),('research.vumc.nl','amsterdamumc','Amsterdam UMC (AMC / VUmc)',true),('ris.utwente.nl','twente','University of Twente',true)) t(repository,institution_key,institution_name,durf_partner)),
v2_file_licences AS (
SELECT f.record_key,f.file_ordinal,
 coalesce(list_sort(list(DISTINCT lower(trim(json_extract_string(j.value,'$."#text"'))))
 FILTER(WHERE nullif(trim(json_extract_string(j.value,'$."#text"')),'') IS NOT NULL)),[]::VARCHAR[]) licence_codes
FROM files f LEFT JOIN json_each(f.file_licences) j ON true
GROUP BY f.record_key,f.file_ordinal
),
v2_file_facts AS (
SELECT f.*,md5(f.record_key||'|'||CAST(f.file_ordinal AS VARCHAR)) file_entry_key,l.licence_codes,
 (f.hosting='Institutional' AND f.format='PDF' AND f.uri IS NOT NULL) eligible_pdf,
 CASE f.file_access WHEN 'http://purl.org/coar/access_right/c_abf2' THEN 1
 WHEN 'http://purl.org/coar/access_right/c_f1cf' THEN 4
 WHEN 'http://purl.org/coar/access_right/c_16ec' THEN 8
 WHEN 'http://purl.org/coar/access_right/c_14cb' THEN 64
 ELSE CASE WHEN nullif(trim(f.file_access),'') IS NULL THEN 16
 WHEN lower(trim(f.file_access)) IN ('closed','closed access','info:eu-repo/semantics/closedaccess') THEN 2 ELSE 32 END END file_access_bit,
 list_contains(l.licence_codes,'taverne') file_taverne_marker,
 CASE WHEN len(l.licence_codes)=0 THEN 256 ELSE
 coalesce((SELECT bit_or(CASE code WHEN 'cc_by' THEN 1 WHEN 'cc_by_nc' THEN 2 WHEN 'cc_by_nd' THEN 4
 WHEN 'cc_by_nc_sa' THEN 8 WHEN 'cc_by_nc_nd' THEN 16 WHEN 'cc_by_sa' THEN 32
 WHEN 'cc_public_domain' THEN 64 WHEN 'taverne' THEN 128 WHEN 'cc' THEN 1024
 WHEN 'unspecified' THEN 256 ELSE 512 END) FROM UNNEST(l.licence_codes) t(code)),256) END licence_bits,
 json_extract(f.source_file_json,'$."cerif:Type"') reported_file_version,
 NULL::BOOLEAN preservation_verified,NULL::BOOLEAN main_text_role_verified
FROM files f JOIN v2_file_licences l USING(record_key,file_ordinal)
),
v2_record_file_facts AS (
SELECT r.record_key,
 coalesce(bit_or(f.file_access_bit) FILTER(WHERE f.eligible_pdf),0) pdf_access_bits,
 coalesce(bit_or(f.licence_bits) FILTER(WHERE f.eligible_pdf),0) pdf_licence_bits,
 coalesce(bool_or(f.file_taverne_marker AND f.eligible_pdf),false) linked_taverne_pdf,
 coalesce(bool_or(f.file_taverne_marker AND f.eligible_pdf AND f.file_access_bit=1),false) linked_open_taverne_pdf,
 COUNT(DISTINCT f.file_entry_key) FILTER(WHERE f.eligible_pdf) institutional_pdf_entries
FROM publication_memberships r LEFT JOIN v2_file_facts f USING(record_key) GROUP BY r.record_key
),
v2_partner_publication_evidence AS (
SELECT m.publication_key,m.publication_id,
 COUNT(DISTINCT m.repository) FILTER(WHERE m.local_pdf) pdf_repositories,
 bool_or(m.any_pdf) any_pdf_anywhere,COUNT(DISTINCT m.record_key) entity_source_records
FROM publication_memberships m JOIN v2_institution_rules h USING(repository)
WHERE h.durf_partner GROUP BY m.publication_key,m.publication_id
),
v2_record_facts AS (
SELECT m.* EXCLUDE(pdf_repositories,any_pdf_anywhere,institutional_pdf_anywhere,entity_source_records,nonpdf_only,pdf_connection_flag),h.institution_key,
 p.pdf_repositories,p.any_pdf_anywhere,(p.pdf_repositories>0) institutional_pdf_anywhere,p.entity_source_records,(m.local_other AND NOT p.any_pdf_anywhere) nonpdf_only,(NOT m.local_pdf AND p.pdf_repositories>0) pdf_connection_flag,
 f.pdf_access_bits,f.pdf_licence_bits,f.linked_taverne_pdf,f.linked_open_taverne_pdf,f.institutional_pdf_entries,
 (CASE WHEN m.local_pdf THEN 1 ELSE 0 END)+(CASE WHEN m.local_other THEN 2 ELSE 0 END)
 +(CASE WHEN m.unknown_format THEN 4 ELSE 0 END)+(CASE WHEN m.external_host THEN 8 ELSE 0 END)
 +(CASE WHEN m.unknown_host THEN 16 ELSE 0 END)+(CASE WHEN m.no_file_information THEN 32 ELSE 0 END)
 +(CASE WHEN m.taverne THEN 64 ELSE 0 END)+(CASE WHEN m.format_conflict THEN 128 ELSE 0 END)
 +(CASE WHEN NOT m.doi_usable THEN 256 ELSE 0 END)+(CASE WHEN m.ambiguous_title_year THEN 512 ELSE 0 END)
 +(CASE WHEN NOT m.local_pdf AND p.pdf_repositories>0 THEN 1024 ELSE 0 END)
 +(CASE WHEN f.linked_taverne_pdf THEN 2048 ELSE 0 END)+(CASE WHEN f.linked_open_taverne_pdf THEN 4096 ELSE 0 END) flags
FROM publisher_memberships m JOIN v2_record_file_facts f USING(record_key)
JOIN v2_institution_rules h USING(repository)
JOIN v2_partner_publication_evidence p USING(publication_key,publication_id) WHERE h.durf_partner
),
v2_memberships AS (
SELECT publication_key,publication_id,repository,institution_key,year,publication_type,access_bit,flags,
 pdf_access_bits,pdf_licence_bits,publisher_group,publisher_status,
 max(pdf_repositories) pdf_repositories,
 COUNT(DISTINCT record_key) source_records,
 COUNT(DISTINCT record_key) FILTER(WHERE NOT doi_usable) no_doi_records
FROM v2_record_facts GROUP BY ALL
),
v2_file_cube AS (
SELECT r.publication_id,r.repository,r.year,r.publication_type,f.file_access_bit,f.licence_bits,
 CAST(f.reported_file_version AS VARCHAR) reported_file_version,
 COUNT(DISTINCT f.file_entry_key) file_entries,f.licence_codes reported_licence_codes
FROM v2_record_facts r JOIN v2_file_facts f USING(record_key) WHERE f.eligible_pdf
GROUP BY ALL
)
SELECT * FROM v2_memberships LIMIT 0;
