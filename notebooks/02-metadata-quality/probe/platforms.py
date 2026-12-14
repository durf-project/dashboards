"""The software platform of each CRIS system and repository in the OpenAIRE tab.

For every datasource in ../static.html (<script id="openaire-data">, written by openaire.py):

  1. the platform registered in the OpenAIRE Datasource Manager (field "platform", from
     POST https://services.openaire.eu/openaire/ds/searchdetails with the datasource id);
  2. otherwise inferred from the URLs of its harvesting interfaces and website, with known
     patterns (Pure: /ws/oai or a pure. host; DSpace: /server/oai, /oai/request, dspace;
     Metis, Converis, EPrints, SURFsharekit, Dataverse, Figshare, ...).

The basis is kept with each value ("registered in OpenAIRE" or "inferred from the URL"), so the
dashboard can show how sure it is. Embeds the result in ../static.html (<script id="platforms-data">):

    uv run platforms.py
"""
# /// script
# requires-python = ">=3.10"
# ///
import json, pathlib, re, time, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
PAGE = HERE.parent / "static.html"
DSM = "https://services.openaire.eu/openaire/ds/searchdetails/0/1?order=ASCENDING&requestSortBy=officialname"

# names as registered vary in spelling; one name per platform
NORMAL = [(r"^pure|elsevier pure", "Pure"), (r"dspace[- ]?cris", "DSpace-CRIS"), (r"dspace", "DSpace"), (r"metis", "Metis"),
          (r"converis", "Converis"), (r"eprints", "EPrints"), (r"sharekit", "SURFsharekit"), (r"dataverse", "Dataverse"),
          (r"figshare", "Figshare"), (r"fedora", "Fedora"), (r"invenio|zenodo", "InvenioRDM / Invenio"), (r"islandora", "Islandora"),
          (r"ojs|open journal systems", "OJS"), (r"omeka", "Omeka"), (r"worktribe", "Worktribe"), (r"bepress|digital commons", "Digital Commons"),
          (r"easy|dans", "DANS EASY / Data Station"), (r"narcis", "NARCIS")]
# patterns in interface base URLs and websites, for datasources without a registered platform
URL_HINTS = [(r"/ws/oai|//pure\.|//research\.[^/]+/ws/|portal\.[^/]+/ws/", "Pure"), (r"metis", "Metis"), (r"converis", "Converis"),
             (r"/server/oai|/oai/request|dspace|/xmlui|/jspui", "DSpace"), (r"/cgi/oai2", "EPrints"), (r"sharekit", "SURFsharekit"),
             (r"dataverse", "Dataverse"), (r"figshare", "Figshare"), (r"zenodo|invenio", "InvenioRDM / Invenio"), (r"/fedora", "Fedora"),
             (r"/index\.php/[^/]+/oai|/ojs/", "OJS"), (r"easy\.dans|dans\.knaw|datastation", "DANS EASY / Data Station")]


def normal(name):
    n = (name or "").strip().lower()
    if not n or n in ("other", "unknown", "n/a", "none", "-"):
        return None
    for pat, label in NORMAL:
        if re.search(pat, n):
            return label
    return name.strip()


def registered(dsm_id):
    req = urllib.request.Request(DSM, data=json.dumps({"id": dsm_id}).encode(), headers={"Content-Type": "application/json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                info = (json.load(r).get("datasourceInfo") or [{}])[0]
            return info.get("platform")
        except Exception:
            time.sleep(2 * (attempt + 1))
    return None


def inferred(ds):
    urls = " ".join([i.get("baseurl") or "" for i in ds.get("interfaces") or []] + [ds.get("website") or ""]).lower()
    for pat, label in URL_HINTS:
        if re.search(pat, urls):
            return label
    return None


def main():
    page = PAGE.read_text(encoding="utf-8")
    oa = json.loads(re.search(r'<script id="openaire-data" type="application/json">(.*?)</script>', page, re.S).group(1))
    out = {}
    for ds_id, ds in oa["datasources"].items():
        reg = normal(registered(ds["dsm_id"])) if ds.get("dsm_id") else None
        if reg:
            out[ds_id] = [reg, "registered in OpenAIRE"]
        elif (inf := inferred(ds)):
            out[ds_id] = [inf, "inferred from the URL"]
        else:
            out[ds_id] = ["Unknown", "not registered, not recognised"]
        time.sleep(0.2)
    data = {"checked": time.strftime("%Y-%m-%d"), "source": "OpenAIRE Datasource Manager (platform), else the interface and website URLs", "platforms": out}
    tag = '<script id="platforms-data" type="application/json">' + json.dumps(data, separators=(",", ":")) + "</script>"
    if 'id="platforms-data"' in page:
        page = re.sub(r'<script id="platforms-data" type="application/json">.*?</script>', lambda m: tag, page, count=1, flags=re.S)
    else:
        end = page.index("</script>", page.index('<script id="openaire-data"')) + len("</script>")
        page = page[:end] + "\n" + tag + page[end:]
    PAGE.write_text(page, encoding="utf-8")
    from collections import Counter
    print(Counter(v[0] for v in out.values()).most_common())
    print(Counter(v[1] for v in out.values()).most_common())


if __name__ == "__main__":
    main()
