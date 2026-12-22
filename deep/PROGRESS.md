# Progress: expanding the 40 country chapters (started 2026-12-22)

## Status
- Deep chapters written: ranks 1–31 (`deep/01_*.md` … `deep/31_*.md`).
- Not yet written: ranks 32–40 (Thailand, Colombia, Malaysia, Vietnam, Bangladesh,
  Philippines, Denmark, South Africa, Romania). They print as brief chapters, and the
  book's edition note says so (`DEEP_RANKS` / `BRIEF_RANKS` in `build_book.py`).

## Format and rules
- `deep/NN_name.md` with `@@` sections; see the `deep_render.py` docstring.
- Shared indicators: `deep/context_data.py` (World Bank).
- No number without a source; unknown => «شکاف داده». Fix errors found in
  `data_countries.py` / `exp_*.py` while researching.

## Build
    CHROMIUM_PATH=/path/to/chromium python build_book.py
- Needs Python packages `markdown`, `playwright`, `PyMuPDF`.
- Needs CJK fonts installed (e.g. Noto Sans SC/JP/KR/TC). Without them the Chinese,
  Japanese and Korean terms print blank, although they stay in the PDF text layer.

## Open items
Decisions on the comparison-table figure `repl25`:
- Italy 55, own calculation about 37% (about 45% with the multiplier).
- Switzerland 55, own simulation 43% (25 years) / 63% (40 years).
- Belgium 55 reflects the old 1/50 rate; the new 1/60 rate gives about 42–45%.
- Caveats: Poland 66 is the pre-2013 rule (new entrants 60); Singapore 40 is rough;
  Sweden 6.2% includes elective/Kåpan parts; Japan 60 is an equivalent for a bridge benefit.

Not verified against a source:
- South Korea: MMAA 85.2%; wording of the 70% survivor rate.
- Netherlands: 101.5% transition floor; 107% / 125% renegotiation thresholds.
- Saudi Arabia: "no automatic indexation"; the 20-year combined-service route wording.
- Switzerland: early leave "from 58", CHF 29.5m, CHF 44.9bn / 107.8%.
- Taiwan: fund size TWD 1.43tn and return 225.2bn.
- Belgium: sources 8–9 in `deep/23` were not opened.
- Ireland: the 2024 parliamentary-question finance row has no URL.
- UAE: "no automatic indexation".
- Norway: force figures from source 11.
- Indonesia: the `cond` field is generic.

Layout:
- Page 2 is an overflow of the cover (also in the original upload).
- Front-matter chapters (فصل ۱–۹) and country chapters (فصل ۱–۴۰) share numbering.
