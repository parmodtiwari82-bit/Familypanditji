# Free Scripture Source Audit (2026-11-29)

This is a discovery and rights-screening record, not an approval to ingest. The Family Pandit Ji free-source-first policy remains controlling: a source is ingestible only when the exact digital edition and exact content layer permit redistribution and the app's intended commercial use in relevant territories. Free-to-read or a repository-level licence is not enough.

## Candidate review

| Candidate | What the source says | Current decision | Why |
|---|---|---|---|
| Heritage Scripture Server / Heritage IIT Kanpur | Its May 2026 Heritage Content Access Licence says original Sanskrit moolam and transliterations derived solely from source texts may be used for personal, educational, and commercial purposes. Translations/commentaries are copyrighted and commercial use requires direct permission. Its developer docs say API requests (except discovery/licence) require an API key and are rate-limited. | **Promising; not yet ingested** | The moolam permission is explicit, but access cost/terms, API key availability, exact work/edition provenance, exportability, and whether downloadable bulk text is permitted still need confirmation. Use only original Sanskrit moolam if those checks pass. |
| Digital Corpus of Sanskrit (DCS) | The sanskrit-lexicon/DCS repository README identifies the data as CC BY-SA 4.0 and describes parsed words with grammatical tags plus abbreviation/bibliography lists. | **Hold for content-level review** | This is primarily linguistic/reference data, not automatically a scripture verse corpus. Need inspect exact data files, source bibliography, and per-text rights before treating any passage as scripture content. CC BY-SA obligations must be preserved for adaptations. |
| AnotherAdhikari / indic-primary-sources | README describes 234 texts across Vedic, Purāṇic, Āgamic, Tantric, and other categories. It mixes pre-1929 US-public-domain editions with GRETIL CC BY-NC-SA 4.0 texts; its compilation/index/extracted artifacts from PD originals are stated to be CC0. | **Do not bulk ingest; item-by-item audit only** | US public-domain status does not establish worldwide/India commercial clearance. GRETIL CC BY-NC-SA is non-commercial and is blocked. Every candidate needs exact edition, publication/author facts, source scan, and territorial rights review. |
| GRETIL texts | GRETIL's stated terms restrict files to scholarly reference and exclude commercial use. | **Blocked** | Conflicts with intended commercial use. |
| Bhagavad Gita gita/gita dataset | Previously ingested from pinned commit c6fce39595445768876ddbb8d1268a9c935e1d2b; upstream repository uses The Unlicense. Only Sanskrit text field was extracted. | **Ingested; keep caveats** | 701 records/18 chapters are present. This is a community transcription, not a critical edition; translations/commentaries were excluded and textual accuracy is not independently certified. |

## Source links

- Heritage licence: https://heritage.iitk.ac.in/license
- Heritage developer docs (API key and rate limits): https://heritage.iitk.ac.in/docs
- DCS repository and stated CC BY-SA 4.0 licence: https://github.com/sanskrit-lexicon/DCS
- Indic Primary Sources README: https://github.com/AnotherAdhikari/indic-primary-sources
- Indic Primary Sources copyright inventory: https://github.com/AnotherAdhikari/indic-primary-sources/blob/master/COPYRIGHT_TEXTS_IN_CORPUS.md
- GRETIL terms: https://gretil.sub.uni-goettingen.de/gretil.html
- Existing Gita upstream pin: https://github.com/gita/gita/tree/c6fce39595445768876ddbb8d1268a9c935e1d2b

## Next verification gates

1. For Heritage, verify whether API access and required key are genuinely free, whether the applicable terms permit local storage/republication of fetched moolam, and obtain stable work/section/verse identifiers plus source-edition metadata.
2. For DCS, inspect the actual corpus files and bibliography; separate grammatical data from primary-text content and establish source-specific rights for each text.
3. For Indic Primary Sources, inspect COPYRIGHT_NOTICES.md and each exact item; exclude GRETIL NC material and do not infer worldwide commercial rights from US-only public-domain claims.
4. Do not add candidate text to the scripture artefact store until all rights, provenance, checksum, extraction, and citation requirements pass the repository verifier.

## Research references

- Heritage Content Access Licence, issued May 2026: original Sanskrit moolam is described as freely usable commercially; translations/commentaries are not.
- Heritage developer docs: API key required for most endpoints; rate limits apply. The docs reviewed here do not establish that API access is free.
- DCS repository README: CC BY-SA 4.0 and linguistic-data focus.
- Indic Primary Sources README: mixed public-domain and CC-licensed content, including explicitly non-commercial GRETIL content.