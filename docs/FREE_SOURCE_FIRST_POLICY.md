# Free-source-first policy

This project is built for India and international users with a strict zero-cost-first
procurement rule. Prefer genuinely free, reusable sources and self-hostable open-source
software. Do not introduce paid APIs, subscriptions, proprietary datasets, or metered
services without explicit owner approval.

## 1. What "free" means for scripture content

A source is ingestible only when BOTH conditions are met:

1. Access and acquisition cost is zero for the intended use; and
2. The exact digital text/edition has documented rights that permit redistribution
   and the intended commercial use of Family Pandit Ji.

The ancient underlying work may be public domain while a modern transcription,
translation, commentary, critical apparatus, scan, typesetting, database, or website
markup has separate rights. Verify each edition and content layer independently.

## 2. Accepted licence classes

- Public-domain source text: accept when the specific edition's publication date,
  author/translator death date where relevant, jurisdiction, and digitization rights
  have been checked and recorded.
- CC0 / Unlicense: preferred; preserve provenance even where attribution is not required.
- CC BY: allowed with the required attribution, licence link, change notices, and
  other applicable terms.
- CC BY-SA: allowed only if the team can meet ShareAlike obligations for adaptations
  and downstream distribution. Keep it separate from incompatible assets.
- MIT / Apache-2.0 / BSD for code and data where the licence actually covers the data.

## 3. Blocked sources

Do not ingest or use for commercial app content when the source is:

- CC BY-NC, CC BY-NC-SA, research-only, scholarly-reference-only, or otherwise
  non-commercial;
- marked "all rights reserved" or subject to unclear/unstated terms;
- licensed only for viewing, personal study, or non-redistributable API access;
- a modern translation/commentary whose exact rights are not explicitly cleared.

A source being online, downloadable, ancient, or described as "free" does not by itself
make its digital edition free to reuse.

## 4. Required provenance for every ingested artifact

Record the exact upstream URL and immutable revision/commit or edition identifier,
rights evidence URL and a short rights rationale, acquisition timestamp, file checksum,
extraction method/tool/version, language/script, structural location, and any required
attribution. Keep original source bytes where redistribution is permitted. Never mark
rights as cleared based only on the repository's code licence.

## 5. Answer-engine safeguards

- Cite source, edition, chapter and verse/section whenever available.
- Keep Sanskrit mūla, transliteration, translation, and commentary in separate fields
  with separate rights records.
- Never silently mix commentaries into the original text.
- If no verified passage is available, answer that the source has not yet been acquired;
  do not invent a shloka or citation.
- Treat community transcriptions as transcriptions, not critical editions; record
  verification status separately from extraction confidence.

## 6. Zero-cost-first software and operations

Prefer self-hostable open-source components, free public datasets, local calculations,
and free-tier infrastructure that does not lock the project into paid usage. For
astrology and Panchang, prefer reproducible local astronomical calculations and
open ephemeris data with compatible redistribution terms. For speech, prefer device
TTS or self-hosted open models with compatible licences. For payments, use a provider
only when its unavoidable transaction fees are disclosed; never describe a payment
gateway as entirely free if it charges per transaction.

Paid services, premium API keys, paid hosting, paid fonts/media, or any usage-based
billing require explicit approval before integration. Keep a no-paid-dependency path
for local development and tests wherever technically feasible.

## 7. Current known exclusions and inclusions

- The pinned `gita/gita` Sanskrit Bhagavad Gita dataset at commit
  `c6fce39595445768876ddbb8d1268a9c935e1d2b` is recorded as Unlicense and was
  ingested as 701 Sanskrit text records. It is a community transcription, not a
  critical edition; preserve that limitation.
- GRETIL files explicitly marked scholarly-reference-only / non-commercial are
  excluded from this commercial-use corpus unless separate written permission or
  a clearly compatible edition-specific licence is obtained.
- Wikisource chapter pages whose specific edition/page rights remain unknown stay
  blocked, even if a landing page or another chapter has a licence notice.

This policy is a project gate. A contributor must not weaken it to make ingestion pass.
