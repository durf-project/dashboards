-- Each source alias is read-only and bound to the checksum-identified baseline.
-- @stage v2_file_licences
CREATE TABLE v2_file_licences AS
SELECT f.record_key,f.file_ordinal,
 coalesce(list_sort(list(DISTINCT lower(trim(json_extract_string(j.value,'$."#text"'))))
 FILTER(WHERE nullif(trim(json_extract_string(j.value,'$."#text"')),'') IS NOT NULL)),[]::VARCHAR[]) licence_codes
FROM input_files f LEFT JOIN json_each(f.file_licences) j ON true
GROUP BY f.record_key,f.file_ordinal;

-- @stage v2_file_facts
CREATE VIEW v2_file_facts AS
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
FROM input_files f JOIN v2_file_licences l USING(record_key,file_ordinal);

-- @stage v2_record_file_facts
CREATE TABLE v2_record_file_facts AS
SELECT r.record_key,
 coalesce(bit_or(f.file_access_bit) FILTER(WHERE f.eligible_pdf),0) pdf_access_bits,
 coalesce(bit_or(f.licence_bits) FILTER(WHERE f.eligible_pdf),0) pdf_licence_bits,
 coalesce(bool_or(f.file_taverne_marker AND f.eligible_pdf),false) linked_taverne_pdf,
 coalesce(bool_or(f.file_taverne_marker AND f.eligible_pdf AND f.file_access_bit=1),false) linked_open_taverne_pdf,
 COUNT(DISTINCT f.file_entry_key) FILTER(WHERE f.eligible_pdf) institutional_pdf_entries
FROM publication_memberships r LEFT JOIN v2_file_facts f USING(record_key) GROUP BY r.record_key;

-- @stage v2_partner_publication_evidence
CREATE TABLE v2_partner_publication_evidence AS
SELECT m.publication_key,m.publication_id,
 COUNT(DISTINCT m.repository) FILTER(WHERE m.local_pdf) pdf_repositories,
 bool_or(m.any_pdf) any_pdf_anywhere,COUNT(DISTINCT m.record_key) entity_source_records
FROM publication_memberships m JOIN v2_institution_rules h USING(repository)
WHERE h.durf_partner GROUP BY m.publication_key,m.publication_id;

-- @stage v2_record_facts
CREATE VIEW v2_record_facts AS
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
JOIN v2_partner_publication_evidence p USING(publication_key,publication_id) WHERE h.durf_partner;

-- @stage v2_memberships
CREATE VIEW v2_memberships AS
SELECT publication_key,publication_id,repository,institution_key,year,publication_type,access_bit,flags,
 pdf_access_bits,pdf_licence_bits,publisher_group,publisher_status,
 max(pdf_repositories) pdf_repositories,
 COUNT(DISTINCT record_key) source_records,
 COUNT(DISTINCT record_key) FILTER(WHERE NOT doi_usable) no_doi_records
FROM v2_record_facts GROUP BY ALL;

-- @stage v2_file_cube
CREATE TABLE v2_file_cube AS
SELECT r.publication_id,r.repository,r.year,r.publication_type,f.file_access_bit,f.licence_bits,
 CAST(f.reported_file_version AS VARCHAR) reported_file_version,
 COUNT(DISTINCT f.file_entry_key) file_entries,f.licence_codes reported_licence_codes
FROM v2_record_facts r JOIN v2_file_facts f USING(record_key) WHERE f.eligible_pdf
GROUP BY ALL;
