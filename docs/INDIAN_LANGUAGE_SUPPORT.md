# Indian Language Compatibility Plan

## Product commitment

Family Pandit Ji is intended to support people across India, not only Hindi, Sanskrit and English speakers. The product architecture must be language-extensible from the beginning. The initial national coverage target is all 22 languages in the Eighth Schedule of the Constitution, plus English. This is a coverage target and implementation plan, not a claim that every translation or voice is already available.

## Initial language catalogue

Use stable BCP-47 language tags and preserve the user's chosen script. The initial catalogue is:

| Language | Primary tag | Common script / notes |
|---|---|---|
| Assamese | as-IN | Assamese |
| Bengali | bn-IN | Bengali |
| Bodo | brx-IN | Devanagari (verify community preference) |
| Dogri | doi-IN | Devanagari (support other community usage where applicable) |
| Gujarati | gu-IN | Gujarati |
| Hindi | hi-IN | Devanagari |
| Kannada | kn-IN | Kannada |
| Kashmiri | ks-IN | Perso-Arabic and Devanagari; user-selectable |
| Konkani | kok-IN | Devanagari initially; script variants need explicit support |
| Maithili | mai-IN | Devanagari |
| Malayalam | ml-IN | Malayalam |
| Manipuri / Meitei | mni-IN | Meitei Mayek and Bengali script; user-selectable |
| Marathi | mr-IN | Devanagari |
| Nepali | ne-IN | Devanagari |
| Odia | or-IN | Odia |
| Punjabi | pa-IN | Gurmukhi; Shahmukhi can be added where requested |
| Sanskrit | sa-IN | Devanagari initially; transliteration support planned |
| Santali | sat-IN | Ol Chiki; script must not be silently converted |
| Sindhi | sd-IN | Perso-Arabic and Devanagari; user-selectable |
| Tamil | ta-IN | Tamil |
| Telugu | te-IN | Telugu |
| Urdu | ur-IN | Perso-Arabic, right-to-left layout |
| English | en-IN | Latin |

The list is extensible to additional Indian languages, regional varieties and scripts. A scheduled-language list is a baseline, not a claim that it represents every language spoken in India.

## Compatibility requirements

1. Store language and script separately where a language has more than one writing system.
2. Keep UI labels, navigation, help, notifications, onboarding and error messages localizable independently from religious content.
3. Every content record must carry language, script, source edition, provenance, rights status and review status.
4. Search must normalize Unicode safely, support native-script queries and approved transliteration aliases, and never merge distinct words merely because they look similar.
5. Use locale-aware sorting, dates, numbers and accessibility labels. Urdu and other right-to-left content must render with correct direction without reversing mixed Sanskrit/Latin text.
6. The user can change language at any time. Do not silently replace a requested language with Hindi or English.
7. If a translation is unavailable, clearly say so and offer the available source language; do not label an unreviewed machine translation as authoritative.
8. Mantras and scripture passages must preserve the source text. Translation, transliteration, pronunciation guide and explanation are separate fields.
9. Never machine-translate a mantra or scripture and present it as a verified canonical text. Translation drafts require source/edition traceability and review by competent language and tradition reviewers before publication.
10. Store language preference per user/device and allow per-session overrides.

## Voice and speech requirements

- Text-to-speech and speech-to-text are separate capabilities with per-language status.
- Maintain a capability matrix for each language: UI, search, answer generation, speech input, speech output, voice quality, script support and review status.
- Detect actual device/browser voice availability at runtime. Do not promise a voice that the user's device does not provide.
- Provide text fallback and playback controls when speech is unavailable.
- Do not use a Hindi voice to read another Indian language and claim native-language support.
- Sacred recitation audio requires documented source, performer/recording rights, pronunciation review and chapter-level metadata. Browser speech synthesis is a demo fallback, not a substitute for a verified recitation recording.

## Delivery phases

1. **Foundation:** locale registry, script-aware UI, translation keys, RTL handling, Unicode normalization and automated locale tests.
2. **Core UI:** professionally reviewed navigation and essential user journeys in all target languages.
3. **Knowledge and rituals:** source-grounded translations and explanations added language-by-language; retain original Sanskrit/source passages and provenance.
4. **Voice:** verify available speech input/output per language and publish only tested capability statuses.
5. **Quality:** native-speaker review, accessibility checks, search relevance tests, mixed-script tests and regression tests before each language is marked beta-ready.

## Release status rules

Use explicit statuses such as `planned`, `in_progress`, `text_beta`, `voice_limited`, `review_required` and `ready_for_beta`. A language is not marked ready merely because a locale code or a machine translation exists. Public claims must match tested UI, search, answer and voice coverage.

## Current implementation note

The existing app's visible language selector and API language validation do not, by themselves, provide full Indian-language compatibility. The current documented answer path has narrower language coverage. This plan must be implemented across frontend, backend validation, content catalogues, search, speech and tests before the product is advertised as supporting all listed languages.
