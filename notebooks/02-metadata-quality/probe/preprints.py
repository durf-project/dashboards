"""Preprints in the Dutch CRIS systems, for the Preprints tab of the DURF Metadata Monitor.

The CRIS records in the ORI DuckLake (lake.cris.publications) never use the COAR resource type
"preprint" (c_816b), so preprints cannot be counted by type. This script finds them in two ways,
for publication years 1995-2025 and records with a valid DOI:

  1. a DOI of a preprint server (arXiv, bioRxiv/medRxiv, SSRN, OSF and its *Rxiv communities,
     Research Square, Preprints.org, ChemRxiv, TechRxiv, EGUsphere, Authorea, ...; SERVERS below);
  2. OpenAlex types the work as a preprint (lake.openalex.works, type = 'preprint').

openalex.works is 553 GB, so step 2 reads it the DuckLake way: one Parquet data file at a time
(ducklake_list_files), only the doi and type columns, semi-joined with the CRIS DOIs. Per-file
results are cached in probe/.cache/ (not committed), so a run can resume.

Embeds the result in ../static.html (<script id="preprints-data">):

    uv run preprints.py
"""
# /// script
# requires-python = ">=3.10"
# dependencies = ["duckdb>=1.4"]
# ///
import duckdb, json, pathlib, re, time
from concurrent.futures import ProcessPoolExecutor, as_completed

LAKE = "https://objectstore.surf.nl/cea01a7216d64348b7e51e5f3fc1901d:sprouts/catalog.ducklake"
HERE = pathlib.Path(__file__).resolve().parent
PAGE = HERE.parent / "static.html"
CACHE = HERE / ".cache" / "openalex-preprints"
YEARS = (1995, 2025)

# DOI prefixes of preprint servers. F1000 and the other Open Research platforms are left out:
# they publish peer-reviewed articles under the same prefix.
SERVERS = [
    ("10.48550/", "arXiv"), ("10.1101/", "bioRxiv / medRxiv"), ("10.2139/", "SSRN"),
    ("10.31219/", "OSF Preprints"), ("10.31234/", "PsyArXiv"), ("10.31235/", "SocArXiv"), ("10.31222/", "MetaArXiv"),
    ("10.35542/", "EdArXiv"), ("10.31237/", "OSF (other)"), ("10.31224/", "engrXiv"), ("10.31730/", "AfricArXiv"),
    ("10.32942/", "EcoEvoRxiv"), ("10.21203/", "Research Square"), ("10.20944/", "Preprints.org"), ("10.26434/", "ChemRxiv"),
    ("10.36227/", "TechRxiv"), ("10.5194/egusphere", "EGUsphere"), ("10.22541/", "Authorea"), ("10.1002/essoar", "ESS Open Archive"),
]
# the same publication types as the rest of the dashboard (probe/extract.py)
PUBTYPES = {
    "c_6501": "Journal article", "c_3248": "Book part", "c_5794": "Conference paper", "c_db06": "Doctoral thesis",
    "c_2f33": "Book", "c_93fc": "Report", "c_dcae04bc": "Review article", "c_efa0": "Review", "c_8042": "Working paper",
}
DOI_VALID = r"""regexp_full_match("cerif:DOI", '10\.\d{4,9}(\.\d+)*/\S+')"""

_con = None


def _init(dois):
    global _con
    _con = duckdb.connect()
    for ext in ("ducklake", "httpfs"):
        _con.execute(f"LOAD {ext}")
    _con.execute("SET memory_limit = '2GB'; SET threads = 4")
    _con.execute(f"CREATE TABLE g AS SELECT 'https://doi.org/' || doi AS d FROM '{dois}'")


def _one(file):
    out = CACHE / (pathlib.Path(file).stem + ".parquet")
    if not out.exists():
        tmp = out.with_suffix(".tmp")
        _con.execute(f"""COPY (SELECT lower(replace(w.doi, 'https://doi.org/', '')) AS doi
          FROM read_parquet('{file}') w SEMI JOIN g ON w.doi = g.d WHERE w.type = 'preprint') TO '{tmp}' (FORMAT parquet)""")
        tmp.rename(out)
    return out


def main():
    con = duckdb.connect()
    for ext in ("ducklake", "httpfs"):
        con.execute(f"INSTALL {ext}; LOAD {ext}")
    con.execute(f"ATTACH 'ducklake:{LAKE}' AS lake (READ_ONLY)")
    snapshot = con.execute("SELECT max(snapshot_id) FROM ducklake_snapshots('lake')").fetchone()[0]
    con.execute("CREATE TABLE types(code VARCHAR, label VARCHAR)")
    con.executemany("INSERT INTO types VALUES (?, ?)", list(PUBTYPES.items()))
    con.execute("CREATE TABLE servers(prefix VARCHAR, name VARCHAR)")
    con.executemany("INSERT INTO servers VALUES (?, ?)", SERVERS)

    # 1. CRIS records with a valid DOI, and the COAR preprint type check
    t = time.time()
    con.execute(f"""
    CREATE TABLE c AS
    SELECT repository_info.institution AS inst, TRY_CAST(LEFT("cerif:PublicationDate", 4) AS INTEGER) AS yr,
      coalesce(ty.label, 'Other') AS pt, lower("cerif:DOI") AS doi, "cerif:FileLocations" IS NOT NULL AS has_file
    FROM lake.cris.publications
    LEFT JOIN types ty ON ty.code = regexp_extract("pubt:Type"."#text", '([^/]+)$', 1)
    WHERE TRY_CAST(LEFT("cerif:PublicationDate", 4) AS INTEGER) BETWEEN {YEARS[0]} AND {YEARS[1]} AND {DOI_VALID}""")
    coar_preprint = con.execute("""SELECT count(*) FROM lake.cris.publications WHERE "pubt:Type"."#text" = 'http://purl.org/coar/resource_type/c_816b'""").fetchone()[0]
    con.execute("CREATE TABLE c2 AS SELECT c.*, (SELECT any_value(name) FROM servers s WHERE starts_with(c.doi, s.prefix)) AS server FROM c")
    print("CRIS records with a DOI", con.execute("SELECT count(*) FROM c2").fetchone()[0], round(time.time() - t), "s")

    # 2. OpenAlex: which of those DOIs are typed as a preprint, one data file at a time
    CACHE.mkdir(parents=True, exist_ok=True)
    dois = CACHE.parent / "cris-dois.parquet"
    con.execute(f"COPY (SELECT DISTINCT doi FROM c2) TO '{dois}' (FORMAT parquet)")
    files = [r[0] for r in con.execute("SELECT data_file FROM ducklake_list_files('lake', 'works', schema => 'openalex')").fetchall()]
    oa_date = str(max(con.execute(f"SELECT max(updated_date) FROM read_parquet('{f}')").fetchone()[0] for f in files[::90]))[:10]
    t = time.time()
    with ProcessPoolExecutor(3, initializer=_init, initargs=(str(dois),)) as pool:
        for i, fut in enumerate(as_completed([pool.submit(_one, f) for f in files]), 1):
            fut.result()
            if i % 100 == 0:
                print(f"  openalex: {i} of {len(files)} files, {round(time.time() - t)} s", flush=True)
    con.execute(f"CREATE TABLE oa AS SELECT DISTINCT doi FROM read_parquet('{CACHE}/*.parquet')")

    # 3. aggregate by institution x year x publication type, and by preprint server
    con.execute("CREATE TABLE r AS SELECT c2.*, c2.doi IN (SELECT doi FROM oa) AS openalex FROM c2")
    insts = [r[0] for r in con.execute("SELECT DISTINCT inst FROM r ORDER BY 1").fetchall()]
    pts = [r[0] for r in con.execute("SELECT DISTINCT pt FROM r ORDER BY 1").fetchall()]
    names = [s[1] for s in SERVERS]
    rows = con.execute("""
      SELECT inst, yr, pt,
        count(*) FILTER (WHERE server IS NOT NULL) AS server,
        count(*) FILTER (WHERE openalex) AS openalex,
        count(*) FILTER (WHERE server IS NOT NULL AND openalex) AS both,
        count(*) FILTER (WHERE (server IS NOT NULL OR openalex) AND has_file) AS with_file
      FROM r GROUP BY ALL HAVING server > 0 OR openalex > 0 ORDER BY ALL""").fetchall()
    srows = con.execute("SELECT inst, yr, pt, server, count(*) FROM r WHERE server IS NOT NULL GROUP BY ALL ORDER BY ALL").fetchall()
    data = {
        "extracted": time.strftime("%Y-%m-%d"), "catalog_snapshot": snapshot, "openalex_data": oa_date, "years": list(YEARS),
        "coar_preprint_records": coar_preprint,
        "servers": [[p, n] for p, n in SERVERS],
        "dims": {"institution": insts, "pubtype": pts, "server": names},
        "columns": ["institution", "year", "pubtype", "server_doi", "openalex_preprint", "both", "with_file"],
        "rows": [[insts.index(a), b, pts.index(c), d, e, f, g] for a, b, c, d, e, f, g in rows],
        "server_rows": [[insts.index(a), b, pts.index(c), names.index(d), n] for a, b, c, d, n in srows],
    }
    tot = con.execute("SELECT count(*) FILTER (WHERE server IS NOT NULL), count(*) FILTER (WHERE openalex), count(*) FILTER (WHERE server IS NOT NULL OR openalex) FROM r").fetchone()
    print("server DOI, OpenAlex preprint, either:", tot, "| COAR preprint type:", coar_preprint, "| OpenAlex data of", oa_date)

    # 4. embed in the page
    page = PAGE.read_text(encoding="utf-8")
    tag = '<script id="preprints-data" type="application/json">' + json.dumps(data, separators=(",", ":")) + "</script>"
    if 'id="preprints-data"' in page:
        page = re.sub(r'<script id="preprints-data" type="application/json">.*?</script>', lambda m: tag, page, count=1, flags=re.S)
    else:
        anchor = page.index('<script id="openaire-data"')
        end = page.index("</script>", anchor) + len("</script>")
        page = page[:end] + "\n" + tag + page[end:]
    PAGE.write_text(page, encoding="utf-8")
    print("embedded in", PAGE.name, len(tag) // 1024, "KB")


if __name__ == "__main__":
    main()
