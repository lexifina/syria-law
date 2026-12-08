# Structure of syria-law

Folder names are in Arabic, the language people search Syrian law in. Years and numbers use Western digits.
No folder holds more than 1,000 entries.

| Folder | What | One file is |
| --- | --- | --- |
| `الدستور-2012/` | The Constitution of 2012 | one article (`art-001.md`) |
| `الإعلان-الدستوري-2025/` | The Constitutional Declaration of 13 March 2025 | one article |
| `التشريعات/<السنة>/` | Laws, legislative decrees and decrees | one instrument (`<النوع>-<الرقم>.md`, e.g. `مرسوم-تشريعي-54.md`, `قانون-59.md`) |
| `الأحكام/<المحكمة>/<السنة>/<الشهر>/<اليوم>/` | Court decisions (محكمة-النقض, محكمة-النقض/الهيئة-العامة, المحكمة-الإدارية-العليا), one per decision, dated by the decision day | one decision (`قرار-<الرقم>.md`) |
| `data/`, `tools/` | Tables, charts and the tools to read the history | |

## Versions and dates

- One commit per instrument, in the order they took effect.
- The author date is 12:00 Damascus time on the in-force day the instrument's own clause gives (its issue day for
  "من تاريخ صدوره", its publication day for "من تاريخ نشره", or a stated day or delay). Before 1970 the date is
  1970-01-01 and the real day starts the subject.
- Trailers on every commit: `Kind:` (law, legislative-decree, decree, layout, documentation), `In-force:`,
  `In-force-basis:` (the clause and field the day comes from) and `Source:`.
- An instrument without an in-force clause (most acts since the 2000s end with "يُنشر هذا القانون في الجريدة الرسمية" only) is dated by its issue day: the signature line ("دمشق في ... الموافق لـ ..."), else the database field التاريخ-ميلادي; `In-force-basis:` says so. An instrument in force a period after publication, or one with no text (a scan only), is held, not committed.

## Court decisions

- `الأحكام/` holds Syrian court decisions, one file per decision, committed at 12:00 Damascus time on the
  decision day the citation gives (`تاريخ 5/4/2005`). Decisions cited with a year only are left out.
- Until an official source is reachable they are read from mohamah.net, which re-publishes the principles
  printed in مجلة المحامين (the Syrian Bar journal) and مجلة القانون: a secondary copy, marked on every commit
  (`Source-copy:`, `Source-copy-status: secondary copy; verification against the official text pending`).
- Personal-status, juvenile and sexual-offence decisions are not published here.

## Sources

- The People's Assembly legislation database (parliament.gov.sy, node=201). The host no longer resolves (it is gone,
  not blocking), so the text is read from Internet Archive copies of its pages; each commit names the capture
  (`Source-status: Internet Archive copy of parliament.gov.sy`).
- The 2025 Constitutional Declaration from an official Syrian publication.

`constitution-2012/` was renamed `الدستور-2012/` on 2026-11-26 (a rename only; no text changed).
