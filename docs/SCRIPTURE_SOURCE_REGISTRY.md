# Scripture Source Registry and Ingestion Policy

## Purpose

The registry separates a canonical work from a specific edition or repository copy. This prevents citations from silently mixing recensions, translations, or page numbering.

## Registry files

- `schemas/scripture-source-registry.schema.json`: machine-readable metadata contract.
- `data/scripture_source_registry.json`: current source and edition registry.
- `data/scripture_ingestion_manifest.json`: acquired digital artefacts, checksums and extraction metadata.
- `data/scripture_passages.json`: edition-aware passage index.
- `schemas/scripture-passage-catalogue.schema.json`: passage record contract.
- `scripts/validate_source_registry.py`: referential-integrity and conservative rights-policy checks.
- `scripts/verify_scripture_artifacts.py`: stored artefact and passage-reference verification.
- `backend/scripture_citations.py`: local, edition-aware citation resolver.

## Required source metadata

Each source record identifies the work, tradition, language, script, source type, access state, rights state/evidence, and ingestion state. Each edition record identifies its parent source, edition label, publisher/repository, language, publication year or explicit null, text status, and rights evidence.

Each acquired artefact records a stable ID, source and edition IDs, repository storage path, acquisition method/date, SHA-256, extraction method/tool/version, language/script and structural scope.

## Safe ingestion sequence

1. Identify a candidate source and record its stable source ID. Do not infer rights from a public URL.
2. Identify the exact edition, publisher/repository, publication details, and stable catalogue identifier where available.
3. Record rights evidence for that edition. Unknown or restricted rights block digitization/transcription for public redistribution.
4. Acquire only material whose reuse rights permit the intended operation. Preserve checksums, acquisition date, file provenance, and licence conditions in the ingestion record.
5. Record OCR/transcription tool and version, confidence, language/script checks, and the edition-native structural location for each passage.
6. Resolve every emitted citation to an ingested edition and exact location before allowing a scripture-specific claim to be labelled source-backed.

## Current corpus state

The checked-in repository contains **701 Sanskrit Bhagavad Gita passage records across 18 chapters**, stored locally in `data/scripture_artifacts/bhagavad_gita_sanskrit_unlicense.json`. The ingestion manifest pins the upstream `gita/gita` commit `c6fce39595445768876ddbb8d1268a9c935e1d2b`, records the Unlicense status and includes a SHA-256 for the normalized local artefact.

This is a community transcription, not a critical edition. The stored Sanskrit text has not been independently collated against a critical edition. The repository's automated checks verify the artefact checksum, 701-record count, chapter/verse index consistency and source/edition/artefact linkage. These checks do not prove textual authenticity, religious correctness or the legal status of material outside the exact pinned upstream dataset.

The separate Sanskrit Wikisource records are candidate metadata only. The landing page is a table of contents; chapter pages have separate revisions and page-specific rights evidence. Do not ingest those pages or treat them as the source of the current 701-record corpus unless each exact chapter revision, licence and verse-only extraction scope is independently verified.

## Edition-aware citation resolver

- `backend/scripture_citations.py` resolves a passage only when its source, edition and acquired artefact IDs all resolve, source/edition rights are eligible, the artefact belongs to that exact edition, the artefact checksum is well-formed, extraction confidence is at least 0.90, and passage text/location/ID are present.
- `GET /api/scripture/search?q=...` exposes resolved passage matches.
- `POST /api/ask` returns a structured `scripture_citations` array when passages resolve. When no AI provider is configured but a passage resolves, the fallback can return retrieved original passage text with its edition-specific citation.
- The resolver reads checked-in repository files at question time; it does not fetch scripture text from a live search engine or third-party content endpoint.
- Romanized Sanskrit support currently uses ITRANS-to-Devanagari query conversion. This is not general-purpose transliteration, Hindi romanization or semantic search.

Automated resolver tests cover local corpus integrity, edition-specific resolution, unknown/restricted rights, low extraction confidence, mismatched artefact editions and unsupported/no-match queries. The 0.90 confidence threshold is a conservative product rule, not proof that OCR text is correct. Rights metadata validation is not legal advice or proof of authenticity.

## Expansion rule

A candidate can enter the registry with unknown rights, but it cannot become ingestion-ready or be marked text-ingested until the required rights evidence is recorded. Never change a record to cleared merely to make a test pass.

The next corpus expansion must prioritize exact source editions, free/open rights compatible with the intended app use, reproducible acquisition, checksums, native section/verse identifiers and negative retrieval tests. Do not bulk ingest mixed-licence collections. In particular, exclude non-commercial texts and modern translations/commentaries without documented permission.
