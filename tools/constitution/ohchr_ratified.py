"""Record the UN human-rights treaties a state has ratified, from the OHCHR ratification status page, in notes.json.

For constitutions that give rank to "all ratified human-rights treaties" without naming them (open-ended
incorporation): writes (or updates) the "ratified" list of <folder>/notes.json, keeping its "status" and "notes".
Standard library only. Run from the repository root:

    python -X utf8 tools/constitution/ohchr_ratified.py --country-id 170 --country "Syrian Arab Republic" --folder DIR

--country-id is the CountryID of https://tbinternet.ohchr.org/_layouts/15/TreatyBodyExternal/Treaty.aspx (the page's
country list gives it); --country is the name in the table's first column. Each entry: treaty, abbreviation,
signature (or null), ratification_or_accession ("(a)" marks accession), source. Procedures (individual complaints,
inquiry) that the state has accepted are listed too, as the page gives them.
"""
import argparse
import html
import json
import re
import urllib.request
from pathlib import Path

PAGE = 'https://tbinternet.ohchr.org/_layouts/15/TreatyBodyExternal/Treaty.aspx?CountryID=%s&Lang=EN'


def ratified(cid, country):
    url = PAGE % cid
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    page = urllib.request.urlopen(req, timeout=60).read().decode('utf-8', 'replace')
    out = []
    for row in re.findall(r'<tr[^>]*>(.*?)</tr>', page, re.S):
        c = [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()
             for x in re.findall(r'<td[^>]*>(.*?)</td>', row, re.S)]
        if len(c) > 6 and c[0] == country and re.search(r'\d{4}', c[6]):
            out.append({"treaty": c[3], "abbreviation": c[4],
                        "signature": c[5] if re.search(r'\d{4}', c[5]) else None,
                        "ratification_or_accession": c[6], "source": url})
    if not out:
        raise SystemExit('no rows read for %s' % country)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--country-id', required=True)
    ap.add_argument('--country', required=True)
    ap.add_argument('--folder', required=True)
    a = ap.parse_args()
    f = Path(a.folder) / 'notes.json'
    data = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {"status": [], "notes": []}
    data['ratified'] = ratified(a.country_id, a.country)
    f.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(f, len(data['ratified']), 'ratified instruments')


if __name__ == '__main__':
    main()
