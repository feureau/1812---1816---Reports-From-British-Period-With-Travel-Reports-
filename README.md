# 1812–1816 British Period Reports (with Travel Reports)

Archival transcription corpus, research database, and static digital portal covering Professor Peter Carey's 1812–1816 British-period reports and travel reports on Java (John Crawfurd on Landed Tenures, the "Sultan's Country", Kěḍu, and Pacitan; Capt. G. P. Baker's *Memoir of a Survey*; Pemberton on Jipang; Jourdan on Japan & Wirasaba; Raffles–Minto memoranda; Dutch Residency comparative statistics; and 14 high-resolution Kěḍu and Yogyakarta–Pacitan maps).

---

## Corpus Overview

- **Total Folios:** **363** synchronized scans and Markdown transcriptions (`transcriptions/`):
  - **349** binder scans (`jpg/IMG_1896.jpg`–`IMG_2244.jpg`)
  - **14** 600-DPI flatbed map scans (`jpg/IMG_20261206_0001.jpg`–`IMG_20261206_0014.jpg`)
- **Manifest Index:** [`data.json`](data.json) (and synchronized compatibility copy [`transcriptions-data.json`](transcriptions-data.json)) using POSIX `/` paths.
- **Reference Glossary:** [`39_Expanded_Keyword_Index.md`](39_Expanded_Keyword_Index.md) (**strictly read-only ground truth**, indexed into `scripts/entity_database.json` and [`dictionary.html`](dictionary.html)).

---

## Launching Locally (Windows / CLI)

Because modern browsers block `fetch("data.json")` over `file://` CORS restrictions, launch the built-in local HTTP server:

- **One-click Windows launcher:** Double-click [`launch_server.bat`](launch_server.bat).
- **Command line:**
  ```powershell
  python scripts/serve.py
  ```
- **GitHub Pages:** Ready to serve statically as-is (`.nojekyll` disables Jekyll processing).

---

## Portal Pages & Features

1. **[`index.html`](index.html)** — Main landing portal with collection summary, GitHub repository link, whole-collection exporter (`js/export.js`), and navigation cards.
2. **[`transcriptions.html`](transcriptions.html)** — Side-by-side manuscript image viewer (zoom & pan) and rendered GFM Markdown panel with folio jump, keyboard navigation, per-folio downloads, and selection-aware GitHub Issue errata reporting.
3. **[`full.html`](full.html)** — Streaming full-corpus reader rendering all 363 folios sequentially with progress indicator, smooth-scroll jump selector, and whole-collection `.md`/`.html`/`.doc`/`.pdf`/`.zip` exports.
4. **[`dictionary.html`](dictionary.html)** — Searchable historical reference dictionary (650 entries across 12 categories) generated from `39_Expanded_Keyword_Index.md`.

---

## Maintenance & Verification Scripts (`scripts/`)

| Script | Purpose |
| :--- | :--- |
| `scripts/convert_to_jpg.py` | Parallel `.CR3` (locked `user_flip=5`) & `.tif` → `.jpg` converter (`quality=75`) |
| `scripts/build_entity_index.py` | Parses read-only `39_Expanded_Keyword_Index.md` into `scripts/entity_database.json` |
| `scripts/build_manifest.py` | Builds `data.json` and `transcriptions-data.json` from `jpg/` and `transcriptions/` |
| `scripts/fix_table_pipes.py` | Escapes stray inner pipes `\|` inside Markdown table prose cells |
| `scripts/format_all_transcriptions_markdown.py` | Normalizes CommonMark/GFM spacing, metadata line breaks, and UTF-8 (no BOM) |
| `scripts/validate_transcriptions.py` | Full corpus validator checking concordance, structure, HTML balance, GFM columns, and `#L` citations |
| `scripts/build_dictionary_html.py` | Regenerates `dictionary.html` from `39_Expanded_Keyword_Index.md` |
| `scripts/serve.py` | Zero-dependency local HTTP server with `Cache-Control: no-store` |
