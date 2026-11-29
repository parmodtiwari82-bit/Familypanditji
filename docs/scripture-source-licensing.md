# Scripture corpus: source and licence acquisition policy

Last reviewed: 2026-11-29

## Reuse rule

Ancient Sanskrit compositions are generally outside modern copyright, but a modern edition, transcription, translation, commentary, OCR correction, scan, audio recording, or website compilation can carry separate rights. Family Pandit Ji ingests only a specific edition/file after its own licence and provenance are recorded. A website being free to read or download is not evidence that bulk redistribution is permitted.

For a commercial-capable app, prefer public-domain sources or licences that permit commercial reuse (for example, Unlicense, CC0, CC BY, CC BY-SA). Do not ingest NonCommercial-only material into the distributable corpus.

## Sources assessed

| Source | Material/useful scope | Terms found | Decision |
|---|---|---|---|
| [gita/gita](https://github.com/gita/gita) | Bhagavad Gita Sanskrit JSON, 701 verses | Repository LICENSE is The Unlicense / public-domain dedication | **Ingested** Sanskrit text field only, pinned commit c6fce39595445768876ddbb8d1268a9c935e1d2b; see source registry and manifest |
| [Sanskrit Wikisource](https://sa.wikisource.org/) | Vedas, Upanishads, selected Purana and other Sanskrit texts | Wikisource contributor text is CC BY-SA 4.0 by default; individual source work must itself be public domain or compatibly licensed; each work/page must be checked. Exact page-footer CC BY-SA evidence has now been captured for Rigveda index revision 335727, Vishnu Purana 1.1 revision 415792, and Markandeya Purana 1.1 revision 142907 | **Priority source**. These three pages are rights-cleared metadata candidates, not yet ingested. Reuse is commercially possible with attribution and ShareAlike compliance. Do not infer one chapter's footer/license from another page |
| [Digital Corpus of Sanskrit](https://www.sanskrit-linguistics.org/dcs/index.php?contents=impressum) | Selected Sanskrit corpus texts and structured data | Site states CC BY 3.0; the newer GitHub data export states CC BY-SA 4.0. The corpus is not a complete Veda/Purana collection | **Candidate**. Pin the exact dataset/version and preserve the applicable licence; do not treat the grammar-tag CSV as scripture text |
| [Vedyatra copyright page](https://vedyatra.org/copyright/) | Sanskrit texts of Vedas, Upanishads, Gita, Ramayana and Mahabharata | Site states Sanskrit texts are public domain; translations have per-translation licences; its own draft translations CC BY-SA 4.0 | **Candidate**. Verify the exact verse's named base edition and its text before acquisition; exclude separately licensed translations unless recorded |
| [GRETIL](https://gretil.sub.uni-goettingen.de/gretilbk.htm) | Broad Veda, Upanishad, epic, Purana and Shastra catalog | GRETIL notice says scholarly reference only, commercial use excluded, and copyright remains with original holders; some later derivative projects declare NC-SA | **Do not ingest for the commercial-capable corpus** unless the exact file's rights holder grants a suitable licence |
| [Muktabodha Digital Library](https://muktalib7.com/DL_CATALOG_ROOT/digital_library.htm) | Large Sanskrit e-text and manuscript collections, especially Shaiva literature | Searchable e-texts are CC BY-NC 4.0; manuscript images have separate noncommercial/no-derivatives terms | **Do not ingest for the commercial-capable corpus** without written permission or a different eligible edition |
| [gita/Datasets](https://github.com/gita/Datasets) | Includes a Bhagavata Purana dataset | README says the Bhagavatam data was scraped from vedabase.io and describes files with purports; no clear per-file redistribution licence was established | **Blocked**. Do not ingest the scraped Bhagavatam/purports without explicit rights evidence |
| [Internet Archive scans](https://archive.org/) | Potentially valuable pre-1929 printed editions of Vedas, Upanishads and Puranas | Rights vary by item, scan and jurisdiction; public availability alone is not a licence | **Candidate per item only**. Record the exact item, printed edition, publication date and rights metadata before OCR/transcription |

## Ingestion order

1. Finish validating the Gita artifact and keep its Unlicense provenance attached to all 701 passages.
2. Acquire further Sanskrit Wikisource works one text at a time, pinning the exact page/revision and confirming its source-work status and page licence.
3. For Veda texts, preserve recension, shakha, samhita/pada patha, svara/accents and verse numbering as separate metadata; never silently merge recensions.
4. For Puranas, preserve Purana, khanda/skandha, adhyaya and verse numbering; distinguish moola Sanskrit from modern commentary and translation.
5. Use public-domain scans only after item-level rights and edition details are captured; keep OCR confidence and correction history.
6. Cross-check acquired texts against an independent witness before marking them verified. Licence eligibility is not textual-authenticity certification.

## Explicit exclusions

- No NonCommercial-only source is included in the main redistributable corpus.
- No modern translation, copyrighted commentary/purport, recitation audio, artwork, or scraped content of unclear rights is included.
- No text is called canonical or critically verified merely because it is downloadable or has a permissive licence.
