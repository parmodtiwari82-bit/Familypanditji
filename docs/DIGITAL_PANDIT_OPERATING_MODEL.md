# Digital Pandit Operating Model

## Product objective

Family Pandit Ji should guide a household through a broad range of Hindu devotional and ritual activities as a step-by-step digital ceremony companion. It is more than a chat assistant, catalogue, or audio player: each supported activity is a guided session with preparation, materials, spoken instructions, mantras, actions for the household, checkpoints, and a respectful completion flow.

The app does not physically perform actions. A household member lights the lamp, offers water, performs the havan or abhisheka, and handles other physical steps while the app explains and coordinates them. Do not claim that the app replaces a person's physical actions or that every ritual can be performed without an appropriately trained person where safety, law, or a family's tradition requires one.

## Product principles

1. **Local-first religious library:** runtime answers and ritual sessions use versioned content packaged with the application or its configured local data store. Do not depend on a general-purpose search engine at answer time.
2. **Evidence before certainty:** every scripture quotation, mantra, ritual instruction, and claimed procedure must carry source, edition/recension, location, language, rights status, and verification state. A missing source is shown as missing; never invent citations.
3. **Tradition-aware:** ask for or let the household choose a tradition/region when it materially changes the procedure. Show alternatives side by side where sources differ. Never present one regional custom as universal.
4. **No mandatory human runtime dependency:** ordinary guidance should be derived from the licensed corpus, explicit rule sets, and tested procedures. Optional human consultation may be offered, but must not be silently required for routine answers.
5. **Safe execution:** distinguish low-risk home worship from fire, fasting, health, animal, legal, life-event, and other higher-risk procedures. Give clear stop/escalation guidance when needed.
6. **Honest audio:** identify whether playback is a verified recording, locally bundled audio, or device text-to-speech. Do not describe TTS as a recording.
7. **Inclusive and accessible:** Hindi, Sanskrit and English interfaces; readable text, transliteration, pronunciation help, adjustable pace, repeat/pause/resume, and captions/transcripts.

## Guided ritual session lifecycle

Every supported puja, katha, aarti, japa, havan, abhisheka, vrata, samskara, or path should be represented as a versioned session definition and follow this lifecycle:

1. **Choose activity:** user selects a named ritual or describes the intended purpose; app resolves it to a supported session, not a free-form invented procedure.
2. **Context:** collect only necessary inputs such as date, location, language, family tradition, deity/form, participant role, and optional sankalpa details. Explain why each input is needed.
3. **Eligibility and safety:** disclose prerequisites, restrictions, fire precautions, fasting cautions, and when the session is not suitable for self-guidance.
4. **Materials check:** show required, optional, substitute, and unavailable items with quantities and tradition notes. Let users mark each item ready.
5. **Preparation:** explain setup and offer a readiness checklist before starting.
6. **Sankalpa and opening:** provide the relevant text/audio and clearly indicate which words the user repeats and which actions they perform.
7. **Main sequence:** deliver one step at a time. Each step has an instruction, spoken prompt, mantra/text, transliteration, meaning, physical action, duration/repetition, and source references as applicable.
8. **Checkpoint:** user confirms completion, repeats, pauses, skips only where the procedure permits, or asks for an explanation. Do not auto-advance through physical actions.
9. **Conclusion:** guide completion, offerings/prasad handling, cleanup/disposal, and closing prayers where the source procedure specifies them.
10. **Session record:** save a user-controlled local history of activity, date, completed steps, selected tradition/profile, and content version. Do not store sensitive sankalpa details by default.

## Ritual session data contract

A future implementation should validate each session against a JSON schema with at least:

- `id`, `title`, `activity_type`, `version`, `languages`, `tradition_profiles`
- `purpose`, `duration_estimate`, `difficulty`, `risk_level`
- `required_context`, `safety_notices`, `prerequisites`
- `materials[]`: item, quantity, required/optional, substitutes, tradition notes
- `steps[]`: stable step id/order, instruction, spoken prompt, physical action, mantra/text, transliteration, meaning, repetition/duration, completion rule
- `sources[]`: source id, edition id, exact structural location, rights status, provenance status
- `audio[]`: asset id/path, licence, language, voice type, transcript, checksum; or explicit `device_tts` mode
- `completion`: closing steps, cleanup, prasad/offering handling, follow-up
- `quality`: schema status, citation resolution, safety review status, automated regression status, known limitations

A session is not eligible for a “complete guided ritual” label if required steps, source provenance, rights evidence, or safety metadata are missing. It may instead be listed as an introductory overview with a clear limitation label.

## Required product families

Build the catalogue by families, not as isolated demos:

- Daily home worship and deity-specific puja.
- Katha and vrata-katha, with chapter navigation and full text/audio.
- Aarti and stotra collections.
- Mantra and japa with configurable counts, mala counter, pronunciation and meaning.
- Havan and homa, with explicit fire-safety guidance.
- Abhisheka including Rudrabhisheka, with materials and action-by-action prompts.
- Path and recitation including Hanuman Chalisa, Sundarkand, Durga Saptashati and Akhand Ramayan where rights-cleared texts/audio exist.
- Festivals, vrata and regional observances.
- Samskara and life-event guidance, with clear boundaries for ceremonies that require a qualified officiant or legal formalities.

Initial examples to prioritize: Ganesh puja, daily puja, Satyanarayan katha, Shiva puja/Rudrabhisheka, Mahamrityunjaya japa, havan, aarti, Sundarkand, and common festival/vrata sessions. Prioritization is not a claim that these are already implemented.

## Voice-led interaction requirements

- One-step-at-a-time playback with Play, Pause, Resume, Repeat, Previous, Next, and Stop.
- Separate controls for spoken instruction and mantra recitation.
- Configurable pace and silence between repetitions.
- Always keep the current step visible as text.
- Never advance past a physical action without user confirmation.
- Resume from the last confirmed step after interruption.
- Clearly disclose device TTS versus licensed, verified audio.
- Support offline playback only for assets actually bundled and licensed for offline use.

## Release gates for each ritual

A ritual can move through these states:

`planned` → `outline` → `source_mapped` → `rights_cleared` → `structured` → `automated_checks_passed` → `safety_checked` → `ready_for_beta`

Human review can be an optional additional signal, not a mandatory runtime dependency. Automated checks must not be described as proof of religious correctness. The app must show the actual state and unresolved limitations.

Minimum automated checks:
- Schema validation and stable step ordering.
- All citations resolve to an ingested source edition/location.
- Rights metadata is present and compatible with the intended distribution.
- No empty required mantra, instruction, or material list.
- Language parity and transliteration checks where claimed.
- Step transition and resume tests.
- Fire/fasting/health risk notices for tagged procedures.
- Golden session tests for required steps and completion.
- No unsupported claim that a draft or TTS asset is canonical, recorded, reviewed, or complete.

## Implementation sequence

1. Introduce the ritual-session schema and state model.
2. Convert the existing puja guide and Satyanarayan demo into explicit, honestly labelled session records without upgrading their verification status.
3. Implement a reusable guided-session API and frontend runner with checkpoints and resume.
4. Add audio abstraction that distinguishes bundled recordings from device TTS.
5. Add session test fixtures and automated quality gates.
6. Expand the library family by family only as sources, rights, procedure structure, and safety metadata are available.
7. Connect the session runner to the Pandit Ji answer engine so it can recommend a supported session and explain source-backed steps without inventing missing steps.

## Current repository gap

The current repository contains starter puja/aarti outlines and material checklists whose source provenance is missing, plus a five-chapter simplified Satyanarayan Katha demo using browser/device speech. These are not yet a complete guided ritual engine and must not be marketed as a full physical-pundit replacement. Panchang/Jyotish precision, full scripture coverage, production voice, booking/payment, and production operations are separate release tracks.

This document defines the target operating model; it does not claim that the implementation described above already exists.
