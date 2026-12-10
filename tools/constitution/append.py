"""Appends the Constitutional Declaration of the Syrian Arab Republic of 13 March 2025 to the syria-law repository
(append-only: one new commit on top of the current branch head).

    python -X utf8 tools/constitution/append.py --repo DIR [--images DIR | --fetch] [--check] [--dry-run]

Source: the declaration as signed by the President of the Syrian Arab Republic on 13 March 2025 (13 Ramadan 1446),
printed on the letterhead of the Presidency (رئاسة الجمهورية العربية السورية) and published that day by the Syrian
Arab News Agency (SANA) as ten page images (SOURCE_URL; image URLs and SHA-256 in PAGES). Article 53 puts it in force
from its publication. It replaced the Constitution of 2012 (الدستور-2012/, kept as history). No amendment under
Article 50 and no permanent constitution were found up to 10 December 2026.

1. Reads constitutional-declaration-2025.txt next to this script: the ten pages transcribed in reading order, one
   paragraph per line, and checked against the page images word by word. Kashida (tatweel) used to justify lines is
   dropped; letters, vowel marks, digits (Arabic-Indic or Western, as printed) and punctuation are as printed; list
   markers are written "١- " and "أ- ". --images DIR checks local copies of the pages (p01.jpg ... p10.jpg) against
   PAGES; --fetch downloads them from SANA first.
2. Writes DEST: README.md, preamble.md, part-1.md ... part-4.md (the headings of the four parts), part-3-1.md ...
   part-3-3.md (the three sections of Part 3, the first with its one unnumbered sentence), art-001.md ... art-053.md
   and signature.md. Each article file is "# المادة N" (the number as printed) followed by its paragraphs.
3. Commits DEST with the author AUTHOR and the committer Lexifina <syria-law@lexifina.com>; the author date is noon
   Damascus time (UTC+3) on the in-force day, the committer date is now (never before the head's committer date);
   Kind/In-force/Source trailers. --dry-run writes the files only. --check compares the files with the transcription
   (whitespace-normalised) and prints "N/N match".
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEXT = HERE / 'constitutional-declaration-2025.txt'
DEST = 'الإعلان-الدستوري-2025'
SOURCE_URL = 'https://sana.sy/locals/2198312/'
PAGES = [
    ('https://cdn.sananews.sy/2025/03/xpP2jMK5-1-23.jpg', '129b46b1f23052f64864ff5b3f66009ef26243cf2ca7c34124c54cec03529421'),
    ('https://cdn.sananews.sy/2025/03/2-19.jpg', 'd9d1e2b0afae57fad9b8dc4d3770efa3ea778bf054aa7fa9176cedf0baf1b033'),
    ('https://cdn.sananews.sy/2025/03/3-14.jpg', '278c1d19f20309570803f159a59aa14d9c3a1d7bc335e25ab18815606f578a70'),
    ('https://cdn.sananews.sy/2025/03/d95vbCPw-4-13.jpg', '38136fb6044e6e5bbc4fc0d562fddf27d65164e3a22dc0797453705305dcf9ad'),
    ('https://cdn.sananews.sy/2025/03/s9RGodpG-5-12.jpg', '7c552126d410c368117f72170b9ad6752518f5ef4e32cf9470e7884dba2d1db0'),
    ('https://cdn.sananews.sy/2025/03/Q5U6DDCY-6-8.jpg', '680cc1fca0a8b759ecafa9f517d0f0b4ae06b90bae5ae7e6236b6870cf775537'),
    ('https://cdn.sananews.sy/2025/03/8QNwPG00-7-8.jpg', 'a822eca47a8b35030a3bc9210285051aba1d34de84a3f4b392175734448fda34'),
    ('https://cdn.sananews.sy/2025/03/8-5.jpg', '108cd5b624759d26bfd04c2d232eacbecdaad2a776c767f54405be9dcd3bb507'),
    ('https://cdn.sananews.sy/2025/03/9-3.jpg', '0c8416d5af9f95c82dc4ba1c448999c0d4bd52e46056898f993e191e624fccd0'),
    ('https://cdn.sananews.sy/2025/03/vvg0wERf-10-4.jpg', '319f25a6a0f40d87fb726d39fb815fd0c8ea506dec655c58222eae316efb9bb4'),
]
RETRIEVED = '2026-12-10'
IN_FORCE = '2025-03-13'
DATE = '2025-03-13T12:00:00+03:00'
AUTHOR = ('الإعلان الدستوري 2025', 'constitutional-declaration-2025@presidency.sy.invalid')
COMMITTER = ('Lexifina', 'syria-law@lexifina.com')
ARTICLES = 53
INDIC = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
ART_RE = re.compile(r'^(?:٣- )?المادة ([٠-٩]+):$')
PART_RE = re.compile(r'^الباب ')
SECTION_RE = re.compile(r'^(أولاً|ثانياً|ثالثاً)[-:] ')
SECTION_N = {'أولاً': 1, 'ثانياً': 2, 'ثالثاً': 3}
SIGNATURE = 'رئيس الجمهورية العربية السورية'


def parse(text):
    """[(file, heading, [paragraph, ...], source heading line)] in source order."""
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    assert lines[0] == 'المقدمة', lines[0]
    units, part = [['preamble.md', 'المقدمة', [], 'المقدمة']], 0
    for line in lines[1:]:
        m = ART_RE.match(line)
        if m:
            n = int(m.group(1).translate(INDIC))
            units.append([f'art-{n:03d}.md', f'المادة {m.group(1)}', [], line])
        elif PART_RE.match(line):
            part += 1
            units.append([f'part-{part}.md', line, [], line])
        elif SECTION_RE.match(line) and part == 3:
            k = SECTION_N[SECTION_RE.match(line).group(1)]
            units.append([f'part-3-{k}.md', line, [], line])
        elif line == SIGNATURE:
            units.append(['signature.md', None, [line], None])
        else:
            units[-1][2].append(line)
    arts = [u for u in units if u[0].startswith('art-')]
    assert [u[0] for u in arts] == [f'art-{n:03d}.md' for n in range(1, ARTICLES + 1)], 'article numbering'
    assert all(u[2] for u in arts), 'empty article'
    return units


def body_md(paras):
    out = ''
    for i, p in enumerate(paras):
        if i:
            out += '\n' if (p.startswith('* ') and paras[i - 1].startswith('* ')) else '\n\n'
        out += p
    return out


def unit_md(u):
    name, heading, paras, _ = u
    if heading is None:
        return body_md(paras) + '\n'
    return f'# {heading}\n' + (f'\n{body_md(paras)}\n' if paras else '')


def readme_md(units, text_sha):
    pages = '\n'.join(f'| {i} | <{u}> | `{s}` |' for i, (u, s) in enumerate(PAGES, 1))
    rows = '\n'.join(f'| {u[1] or u[2][0]} | [{u[0]}]({u[0]}) |' for u in units)
    return f"""# الإعلان الدستوري للجمهورية العربية السورية 2025

الإعلان الدستوري الذي وقّعه رئيس الجمهورية العربية السورية في 13 آذار 2025 (13 رمضان 1446 هـ): مقدمة و{ARTICLES}
مادة في أربعة أبواب، ومرحلة انتقالية مدتها خمس سنوات ميلادية (المادة ٥٢). **حلّ محل دستور 2012**، الذي يبقى نصه
في [`الدستور-2012/`](../الدستور-2012/) للتاريخ. لم يُعثر على أي تعديل له وفق المادة ٥٠، ولا على دستور دائم، حتى
10 كانون الأول 2026.

The Constitutional Declaration of the Syrian Arab Republic, signed by the President on 13 March 2025: a preamble and
{ARTICLES} articles in four parts, setting a transitional period of five calendar years (Article 52). **It replaced the
Constitution of 2012**, whose text stays in [`الدستور-2012/`](../الدستور-2012/) as history. Version: the original text;
no amendment under Article 50 and no permanent constitution found up to 10 December 2026.

- **In force:** {IN_FORCE}. Article 53: "ينشرُ هذا الإعلانُ في الجريدة الرسمية، ويعملُ به من تاريخ نشره" (in force
  from its publication). The signed text is dated "13 رمضان 1446 هـ - 13 آذار 2025 مـ" and the Presidency published
  it through SANA that day; the Official Gazette issue that carries it was not found.
- **Source:** official text of the Presidency of the Syrian Arab Republic, as published by the Syrian Arab News
  Agency (SANA): <{SOURCE_URL}>, ten page images of the signed copy, retrieved {RETRIEVED}.
- **Transcription:** read off the page images word by word. Kashida (tatweel) that justifies lines is dropped;
  letters, vowel marks, digits (Arabic-Indic or Western, as printed) and punctuation are kept as printed, including
  "٢٩ كانون الأول ٢٠٢٥" in the preamble. List markers are written "١- " and "أ- ". The heading of Article 42 is
  printed "٣- المادة ٤٢:", a list number run on from Article 41; the file heading leaves out the "٣-".
  The four part headings and the three section headings of Part 3 are files of their own (`part-*.md`); the one
  sentence printed under "أولاً- السلطة التشريعية:" is in `part-3-1.md`. `signature.md` is the signature line and
  date of the last page.
- **English:** no official English text was found, so none is included.
- Rebuilt by [`tools/constitution/append.py`](../tools/constitution/append.py) from
  `tools/constitution/constitutional-declaration-2025.txt` (SHA-256 `{text_sha}`).

| Page | Image | SHA-256 |
| ---: | --- | --- |
{pages}

| Provision | File |
| --- | --- |
{rows}
"""


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def write(repo, text):
    units = parse(text)
    d = repo / DEST
    d.mkdir(parents=True, exist_ok=True)
    files = {u[0]: unit_md(u) for u in units}
    files['README.md'] = readme_md(units, hashlib.sha256(text.encode('utf-8')).hexdigest())
    for name, body in files.items():
        (d / name).write_text(body, encoding='utf-8', newline='\n')
    return units


def check(repo, text):
    """Every file against the transcription: heading line as printed (article headings without the colon) and the
    paragraphs, whitespace-normalised. Prints N/N match for the articles and for all files."""
    units, ok_arts, ok_all, bad = parse(text), 0, 0, []
    for u in units:
        got = (repo / DEST / u[0]).read_text(encoding='utf-8')
        got = re.sub(r'^# ', '', got)
        want = ' '.join(([u[1]] if u[1] else []) + u[2])
        if norm(got.replace('\n* ', ' * ')) == norm(want):
            ok_all += 1
            ok_arts += u[0].startswith('art-')
        else:
            bad.append(u[0])
    # the files together give back every line of the transcription, in order
    joined = ' '.join(' '.join(([u[3]] if u[3] else []) + u[2]) for u in units)
    whole = norm(joined) == norm(' '.join(l.strip() for l in text.split('\n') if l.strip()))
    print(f'{ok_arts}/{ARTICLES} articles match; {ok_all}/{len(units)} files match; whole text in order: {whole}')
    if bad:
        print('mismatch:', ' '.join(bad))
    return not bad and whole and ok_arts == ARTICLES


def check_pages(folder):
    for i, (url, sha) in enumerate(PAGES, 1):
        got = hashlib.sha256((folder / f'p{i:02d}.jpg').read_bytes()).hexdigest()
        if got != sha:
            sys.exit(f'page {i}: sha256 {got} != {sha}')
    print('page images sha256 ok')


def fetch(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for i, (url, _) in enumerate(PAGES, 1):
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=60) as r:
            (folder / f'p{i:02d}.jpg').write_bytes(r.read())


def git(repo, *args, env=None):
    return subprocess.run(['git', '-C', str(repo), '-c', 'core.autocrlf=false', *args], check=True,
                          capture_output=True, text=True, encoding='utf-8', env=env).stdout


def commit(repo, units):
    git(repo, 'add', '--', DEST)
    if not git(repo, 'diff', '--cached', '--name-only', '--', DEST).strip():
        print('nothing to commit')
        return
    head_ct = int(git(repo, 'log', '-1', '--format=%ct').strip())
    now = max(int(time.time()), head_ct)
    msg = f"""الإعلان الدستوري 2025: the Constitutional Declaration of the Syrian Arab Republic, in force {IN_FORCE}

The Constitutional Declaration signed by the President of the Syrian Arab Republic on 13 March 2025 (13 Ramadan
1446): the preamble and {ARTICLES} articles in four parts (general provisions; rights and freedoms; the system of
government during the transitional period; final provisions), setting a transitional period of five calendar years
(Article 52). It replaced the Constitution of 2012, kept unchanged in الدستور-2012/ as history.

Official text of the Presidency of the Syrian Arab Republic, published by SANA as ten page images of the signed copy,
transcribed and checked against the images word by word ({DEST}/README.md lists the images and their SHA-256). No
amendment under Article 50 and no permanent constitution found up to 2026-12-10. Rebuilt by
tools/constitution/append.py.

Kind: constitution
In-force: {IN_FORCE}
In-force-basis: Article 53 "ينشرُ هذا الإعلانُ في الجريدة الرسمية، ويعملُ به من تاريخ نشره" (in force from publication); the signed text is dated "13 رمضان 1446 هـ - 13 آذار 2025 مـ" and was published by the Presidency through SANA on 2025-03-13; the Official Gazette issue was not found
Issued: 2025-03-13
Act: الإعلان الدستوري 2025
Provisions: {ARTICLES} articles and the preamble
Replaces: دستور 2012 (الدستور-2012/)
Source: {SOURCE_URL}
Publisher: Presidency of the Syrian Arab Republic, through the Syrian Arab News Agency (SANA)
"""
    env = dict(os.environ, GIT_AUTHOR_NAME=AUTHOR[0], GIT_AUTHOR_EMAIL=AUTHOR[1], GIT_AUTHOR_DATE=DATE,
               GIT_COMMITTER_NAME=COMMITTER[0], GIT_COMMITTER_EMAIL=COMMITTER[1],
               GIT_COMMITTER_DATE=f'{now} +0000')
    subprocess.run(['git', '-C', str(repo), '-c', 'core.autocrlf=false', '-c', f'user.name={COMMITTER[0]}',
                    '-c', f'user.email={COMMITTER[1]}', 'commit', '-q', '-F', '-', '--', DEST],
                   input=msg, check=True, text=True, encoding='utf-8', env=env)
    print(git(repo, 'log', '-1', '--format=%H %an | %ad | %cn <%ce> %cd').strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True, type=Path)
    ap.add_argument('--images', type=Path, help='folder with local copies p01.jpg ... p10.jpg to check')
    ap.add_argument('--fetch', action='store_true', help='download the page images from SANA into --images (or a temp folder) and check them')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    if a.fetch:
        folder = a.images or Path(os.environ.get('TMPDIR', os.environ.get('TEMP', '.'))) / 'syria-declaration-pages'
        fetch(folder)
        check_pages(folder)
    elif a.images:
        check_pages(a.images)
    text = TEXT.read_text(encoding='utf-8')
    units = write(a.repo, text)
    if a.check and not check(a.repo, text):
        sys.exit(1)
    if not a.dry_run:
        commit(a.repo, units)


if __name__ == '__main__':
    main()
