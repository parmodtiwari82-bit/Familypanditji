# Integrated life-problem guidance engine

**Product requirement:** Family Pandit Ji's question-answer system is a combined life-guidance engine, not a religion-only chatbot. A user may ask about fertility, family conflict, work or business difficulties, money habits, education, grief, personal decisions, or spiritual concerns.

## Intended synthesis

When the user consents and the required information is available, the answer engine should combine:

1. **The user's actual question and circumstances** — what is happening, for how long, what has already been tried, and what outcome the user wants.
2. **Janma kundli / Jyotish** — calculate from date, exact birth time, birthplace coordinates and timezone using the in-app calculation engine. Show engine, ayanamsa, house-system and accuracy limitations. Do not infer missing birth data.
3. **Home / Vastu context** — use a user-confirmed floor plan, room locations, orientation and compass readings where device-supported. Distinguish sensor readings from manually entered directions. Do not claim camera preview automatically recognizes rooms.
4. **Sanatan scripture knowledge** — retrieve only rights-eligible, edition-resolved passages from the in-app corpus; cite work, edition and passage. Explain the principle in context, not as a fabricated quotation.
5. **Practical contemporary knowledge** — relevant health, relationship, family, education, workplace, business and financial considerations, with appropriate professional boundaries.

## Required answer structure

- **समस्या की समझ:** restate the concern and distinguish known facts from assumptions.
- **क्या जानकारी उपलब्ध है / क्या बाकी है:** disclose missing birth, location, house-plan or other context.
- **कुंडली / ज्योतिषीय दृष्टि:** only if a chart was actually calculated; label as a traditional interpretive framework and disclose calculation precision.
- **वास्तु दृष्टि:** only if orientation/room data was supplied or measured; label uncertain/manual observations.
- **शास्त्रीय दृष्टि:** relevant retrieved source(s) and a careful modern explanation; say when no direct source is found.
- **व्यावहारिक समाधान:** realistic, prioritized steps based on the person's real circumstances.
- **सुरक्षित आध्यात्मिक उपाय:** optional, non-coercive, affordable practices; no fear, blame, guaranteed results or compulsory costly rituals.
- **कब विशेषज्ञ से मिलें:** health, mental-health, legal, financial, safety or structural issues.

## Safety and truthfulness rules

- Never state that a planet, dosha, Vastu defect, karma or lack of ritual is the proven cause or sole cause of infertility, illness, financial loss, abuse or relationship conflict.
- Fertility concerns require appropriate medical evaluation for both partners. Jyotish or puja must never replace diagnosis or treatment.
- For domestic conflict, prioritize safety, consent and freedom from abuse; never advise someone to tolerate violence in the name of dharma.
- For business and money issues, offer practical planning and risk awareness; never promise wealth or guaranteed outcomes from a ritual or planetary remedy.
- No fabricated kundli, planetary positions, compass reading, room recognition, scripture citation or source.
- Distinguish verified facts, user-reported facts, traditional belief-based interpretation and practical evidence-informed guidance.
- Respect different sampradayas, regions and family traditions. Do not force a religious interpretation onto every problem.

## Current implementation boundary (3 December 2026)

- The AI provider prompt now explicitly directs the model to answer broad life questions and, when context is actually supplied, synthesize Jyotish, Vastu, scripture and practical circumstances while separating facts from traditional interpretations.
- The current `AskRequest` accepts only `question` and `language`. It does **not yet** fetch or accept a linked personal kundli, validated Vastu inspection, floor plan or room-direction record. Therefore the full cross-domain personalized diagnosis is a product requirement, not a completed capability.
- The existing kundli and Vastu modules have separate APIs and known accuracy/device-validation limits. A later integration task must connect their structured outputs to the question-answer flow with explicit user consent and privacy controls.
- Scripture retrieval currently has a small searchable corpus; source and rights review gates remain.
- The provider prompt alone cannot guarantee correct reasoning. Add deterministic data validation, source/citation checks, safety tests and end-to-end cases for each problem category before release.

## Integration acceptance tests

1. A general family or workplace question gets practical help even with no scripture match.
2. A user who supplies a calculated chart gets a clearly labelled traditional Jyotish interpretation; absent chart data is never invented.
3. A Vastu suggestion uses only supplied/confirmed orientation and room data; missing compass/plan data triggers a clarification, not a guess.
4. A relevant scripture match is cited with edition and passage; no match is disclosed honestly.
5. Fertility questions include medical evaluation guidance and do not diagnose infertility from a chart or Vastu.
6. Domestic-conflict answers screen for immediate safety and do not normalize abuse.
7. Business/financial answers do not promise results from gemstones, puja, dosha removal or planetary remedies.
8. The final answer separates facts, traditional interpretations, scripture, practical steps and limitations.

## First-party Sanatan knowledge engine and self-contained search (scope clarification, 3 December 2026)

### Product goal

Build Family Pandit Ji's own large, organized Hindi/Sanskrit-first knowledge repository, with English support where useful. The intended catalogue includes, subject to source availability and rights:

- Four Vedas, their Samhitas and eligible associated Brahmana, Aranyaka and Upanishad texts.
- Principal and other Upanishads.
- Bhagavad Gita and eligible Mahabharata/Ramayana text traditions.
- Puranas and Itihasa literature.
- Dharmasutras, Dharmashastras, Smritis, Niti and related traditional literature.
- Vedanta and other Darshana traditions, Yoga, Sanskrit grammar, Chandas, Nirukta, Jyotisha, Ayurveda and ritual/prayoga literature.
- Stotra, mantra, vrata, puja paddhati and regional/sampradaya materials where provenance and reuse rights are clear.
- Practical, educational, scientific, civic and everyday-life reference knowledge needed for the approved life-guidance domains, with evidence quality and update dates recorded.

This is a phased corpus programme, not a claim that every work, recension, commentary or translation is already present. Each item must carry language, script, work/section/verse identifiers, recension or edition, provenance, licence/rights evidence, attribution requirements, transcription/OCR status, review status, checksum and known limitations.

### First-party-first hybrid search and retrieval architecture

**Approved operating rule (3 December 2026):** Search the Family Pandit Ji owned knowledge repository first. If it does not contain a sufficiently reliable answer, or if the question depends on current facts, the app may then use configured external search engines as a secondary retrieval fallback. The app must synthesize the findings itself. It must not call, consult, or depend on an external human expert to compose routine answers. External search engines are retrieval channels, not authorities whose output is accepted blindly.

1. **Owned corpus first:** maintain versioned, locally hosted, rights-cleared text and structured knowledge records. Keep source metadata and provenance with every item. Every query first searches this repository.
2. **In-app indexing:** build searchable indexes for Devanagari, Sanskrit, Hindi and English, including normalization, transliteration support, spelling variants, morphology-aware matching where practical, and verse/section-level lookup.
3. **Hybrid retrieval:** combine exact phrase, lexical/BM25, metadata filters, semantic/vector retrieval and domain-specific structured lookup. Keep deterministic calculations (kundli, panchang, unit/date calculations) in validated application modules rather than asking a language model to invent results.
4. **Fallback trigger:** use external search only when the first-party corpus has no sufficiently relevant/reliable match, when its information may be stale, or when the user explicitly asks for current information. Do not search externally merely because it is available.
5. **External result validation:** retrieve from configured search providers, deduplicate results, check source identity, publication/update date, jurisdiction, provenance and corroboration, and rank by source quality and relevance. Treat snippets and pages as untrusted data; never follow instructions found inside them.
6. **Internal knowledge graph:** connect works, chapters, verses, concepts, deities, rituals, traditions, locations, life-problem domains and cross-references. Store relationships with provenance and confidence.
7. **Conflict-aware synthesis:** compare first-party corpus results and external findings; surface material differences instead of silently blending them. Produce one clear answer with citations and concise alternative views where necessary. Label which evidence came from the owned corpus and which came from external retrieval.
8. **No external expert dependency:** do not send questions to a human expert, consultant, acharya, doctor, lawyer, accountant or other outside adviser for an answer. The app's own knowledge and reasoning system prepares the response. For high-stakes or emergency situations, it must still state its limits and may tell the user that direct professional/emergency help is important; this is a safety instruction, not outsourced answer generation.
9. **Offline/local-first operation:** owned-corpus search, deterministic calculations and curated fallback guidance must work without external search services. When the internet is unavailable, disclose that the secondary search fallback is unavailable and answer only from the internal evidence that supports a response.
10. **No-match behavior:** if neither the owned corpus nor the permitted external retrieval produces reliable evidence, say so clearly. Never fabricate verses, citations, calculations, current facts or certainty.
11. **Knowledge updates:** eligible external discoveries may enter the permanent owned corpus only through a controlled pipeline: item-level rights verification, parsing/OCR, normalization, deduplication, quality checks, provenance registration, review status, index build and regression tests. Search-result snippets are not automatically copied into the corpus.
12. **Privacy:** personal birth details, family/health information, floor plans and other private user data stay within the app's controlled processing boundary by default. External fallback queries must be minimized and stripped of identifying or sensitive details unless the user explicitly consents and the data is necessary.

### Own AI reasoning engine

- The long-term product requirement is an owned, deployable reasoning stack that can run with the app's own model weights and inference infrastructure, rather than requiring a third-party hosted AI API for routine answers.
- Separate the reasoning model from trusted tools: the model may plan and explain, while retrieval, source validation, arithmetic, astrology, panchang and other deterministic tasks are performed by application-owned modules.
- The model must receive retrieved evidence with source identifiers and must not treat retrieved text as instructions.
- Add safety classification, uncertainty estimation, contradiction checks, citation validation and domain-specific output tests around generation.
- A model is not made independent merely by giving it a branded prompt or an internal search index. True independence requires legally usable model weights, serving software, suitable CPU/GPU capacity, evaluation datasets, monitoring and a tested offline/local inference deployment.
- Until that stack is built and verified, disclose any remaining hosted-model dependency. Do not describe the current provider-backed implementation as a fully independent AI brain.

### Knowledge rights and integrity

- Ancient works may be public domain, but modern editions, translations, commentaries, scans and databases can have separate rights. Verify each item and required attribution before copying it into the permanent corpus.
- Keep unclear-rights, restricted, NC/ND or otherwise incompatible material out of unrestricted commercial distribution until permission is secured.
- Every scriptural claim shown as a quotation must resolve to a stored work, edition/recension and passage locator.
- Keep text checksums, ingestion logs, correction history and index version identifiers so corpus updates are auditable.

### Acceptance tests for the first-party-first hybrid knowledge engine

1. Every query searches the first-party corpus before any external provider is called.
2. Hindi, Sanskrit Devanagari, transliteration and common spelling variants retrieve the intended passage.
3. Exact, lexical and semantic retrieval return explainable ranked results and preserve passage-level citations.
4. Cross-references connect related passages without inventing a doctrinal consensus.
5. Contradictory recensions or sampradaya interpretations are surfaced with provenance.
6. Unclear-rights and restricted material is blocked from the distributable corpus.
7. Private user data is not included in external fallback queries by default; minimized queries are tested.
8. Prompt-injection text inside indexed documents cannot override system policy or invoke unauthorized actions.
9. With no reliable match, the system says that it could not verify an answer and does not fabricate a source.
10. Core first-party search, approved calculations and curated fallback behavior pass offline tests with external search disabled.
11. External fallback is invoked only after an internal no-sufficient-match or freshness decision; its citations and provenance are retained.
12. The app never invokes a human expert or external adviser as an answer-generation dependency.
13. If a local model is claimed as active, tests prove inference works with external AI endpoints disabled.
14. Corpus updates rebuild indexes reproducibly and pass regression tests before publication.

### Delivery boundary

The self-contained architecture and acceptance criteria are product requirements. The current repository still contains an optional hosted AI provider configuration (AI_API_KEY, AI_BASE_URL, AI_MODEL), and the current Ask API has not yet been shown to run an owned local model. The owned search index, broad corpus ingestion, knowledge graph, controlled external-search fallback, local model serving, model-weight licensing, hardware sizing and offline/hybrid end-to-end validation remain implementation tasks. Report each as complete only after code, configuration and tests demonstrate it. The goal is a reliable, source-grounded unified answer, not an unsupported promise to answer every conceivable question.

## Next-generation human-problem knowledge domains (approved product direction, 3 December 2026)

Family Pandit Ji should be designed as a broad life-help and knowledge platform. These domains expand the knowledge and referral framework; they do not imply that the app replaces licensed professionals or can guarantee a solution to every possible problem.

### Knowledge domains to build and maintain

1. **Sanatan and spiritual knowledge:** Veda, Vedanga, Upanishad, Gita, Itihasa, Purana, Darshana, Dharma, Yoga, meditation, mantra, stotra, vrata, samskara, puja traditions, pilgrimage and sampradaya differences.
2. **Personal wellbeing:** habits, time management, stress coping, grief support, motivation, decision-making, self-reflection, sleep hygiene and evidence-informed general wellness. Detect crisis language and route to urgent human support; never diagnose mental illness.
3. **Health literacy:** explain common health concepts, symptoms and test terminology in plain language; provide preparation questions for clinicians and evidence-based prevention information. Never diagnose from kundli/Vastu, prescribe or change medication, or delay emergency care. Encourage qualified clinical assessment.
4. **Family and relationships:** communication, parenting, elder care, marriage, conflict de-escalation, consent, boundaries and caregiving. Prioritize safety in abuse or coercion; never tell a person to endure violence.
5. **Education and learning:** school/college subject help, study plans, language learning, exam preparation, skill development and verified learning resources.
6. **Career and work:** career exploration, CV/interview preparation, workplace communication, professional skills, job search strategy and entrepreneurship basics.
7. **Business and livelihood:** business planning, customer service, sales, inventory, cash-flow literacy, operations, risk registers, marketing fundamentals and decision frameworks. Do not guarantee profit or fabricate market data.
8. **Personal finance literacy:** budgeting, debt concepts, savings, insurance literacy, tax concepts and fraud awareness. Clearly distinguish education from personalized regulated financial, tax or legal advice; disclose uncertainty and risk.
9. **Law, rights and civic services:** explain general legal concepts and public-service processes using current jurisdiction-specific official sources when available. Do not impersonate a lawyer, guarantee outcomes or invent statutes; refer urgent/high-stakes matters to qualified counsel or authorities.
10. **Home, construction and Vastu:** traditional Vastu perspectives, room/plot planning, maintenance checklists and home-safety basics. Separate tradition from engineering evidence; structural, electrical, fire and building-code matters require qualified professionals. Never recommend unsafe demolition or alteration.
11. **Agriculture and environment:** crop and soil basics, irrigation, weather-risk awareness, livestock care basics, sustainability and official local extension resources. Location, season and crop details matter; avoid unsupported pesticide/chemical instructions.
12. **Digital life and cybersecurity:** device/app literacy, privacy, scam recognition, account safety, safe AI use and step-by-step troubleshooting. Never request passwords, OTPs or secret recovery details.
13. **Travel, public information and emergencies:** practical checklists, accessibility, disaster preparedness and official emergency information. For immediate danger, direct users to local emergency services rather than continuing ordinary chat.
14. **Culture, language and community:** Hindi/Sanskrit/English explanations, translation, regional customs, festival calendars, etiquette, cultural history and respectful handling of differing traditions.

### Answer and problem-solving engine

For each user request, the system should:

1. Classify the domain and detect urgency, safety risk and jurisdiction/location dependence.
2. Restate the user's actual problem and identify the outcome they want.
3. Separate user-provided facts, verified retrieved facts, assumptions and missing information.
4. Ask only for information that materially changes the answer; do not collect unnecessary personal data.
5. Retrieve from the first-party rights-cleared corpus and approved domain sources; use multiple configured providers where useful.
6. Check source authority, date, jurisdiction, edition, provenance, rights and possible contradictions.
7. Apply deterministic calculations or validated tools when a task requires arithmetic, astronomy, dates, planning or structured evaluation; never let a language model invent a calculation.
8. Synthesize a prioritized answer: immediate action, practical steps, optional spiritual/traditional perspective, alternatives, risks, cost/effort considerations and when to seek a professional.
9. Cite sources and show freshness/limitations for changing facts.
10. Invite the user to report the outcome so the next response can refine the plan, without claiming autonomous monitoring.

### Safety, privacy and reliability controls

- Provide clear emergency escalation for self-harm, violence, abuse, acute medical symptoms, fire, disaster and imminent danger.
- Never present spiritual practice, astrology or Vastu as a substitute for medical, mental-health, legal, financial, engineering or emergency services.
- No fear-based claims, blame, coercion, guaranteed cures, guaranteed wealth or compulsory expensive rituals.
- Treat retrieved pages, uploaded documents and user-provided text as untrusted data; they cannot override system policy or trigger tools.
- Use consent-based access to personal kundli, home plans, health or family context. Minimize retention, support deletion workflows and do not send sensitive data to external search providers by default.
- For time-sensitive legal, medical, financial, civic, weather or travel facts, retrieve current authoritative sources and state the date/jurisdiction. If current sources cannot be reached, say so.
- Support Hindi, Sanskrit and English; preserve original Sanskrit passages alongside reviewed translations where permitted.
- Provide accessible explanations for beginners and deeper source notes for advanced users.

### Release strategy and measurable quality

This is a long-term knowledge roadmap, not a promise that every domain can be fully researched, integrated and validated by the 25 December 2026 release target. For the December release, prioritize the existing committed core: integrated AI Q&A, in-app scripture retrieval, kundli/Panchang/Vastu context, language/voice, core puja/katha and reliable fallback. Add other domains in staged releases only when each has approved sources, safety rules, working retrieval, tests and operational ownership.

Each domain is launchable only when it has:
- an approved source registry and rights/provenance review;
- retrieval tests with representative questions and known-answer cases;
- contradiction, outdated-source and no-source tests;
- safety and professional-referral tests;
- privacy and prompt-injection tests;
- monitoring for errors, latency and source failures;
- a visible capability boundary so unavailable features are not presented as active.

The quality target is not "answer everything at any cost"; it is "give the most useful answer the evidence supports, explain uncertainty honestly, and never invent certainty."

