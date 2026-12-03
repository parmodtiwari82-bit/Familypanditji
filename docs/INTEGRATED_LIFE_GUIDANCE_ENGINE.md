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

## Unified Sanatan knowledge collection and federated search (scope clarification, 3 December 2026)

### Product goal

Build the in-app Family Pandit Ji corpus into a large, organized Hindi/Sanskrit-first Sanatan knowledge collection, with English support where useful. The intended catalogue includes, subject to source availability and rights:

- Four Vedas, their Samhitas and eligible associated Brahmana, Aranyaka and Upanishad texts.
- Principal and other Upanishads.
- Bhagavad Gita and eligible Mahabharata/Ramayana text traditions.
- Puranas and Itihasa literature.
- Dharmasutras, Dharmashastras, Smritis, Niti and related traditional literature.
- Vedanta and other Darshana traditions, Yoga, Sanskrit grammar, Chandas, Nirukta, Jyotisha, Ayurveda and ritual/prayoga literature.
- Stotra, mantra, vrata, puja paddhati and regional/sampradaya materials where provenance and reuse rights are clear.

This is a phased corpus programme, not a claim that every work, recension, commentary or translation is already present. Each item must carry language, script, work/section/verse identifiers, recension or edition, source URL or archive identifier, provenance, licence/rights evidence, attribution requirements, transcription/OCR status, review status, checksum and known limitations.

### Federated search: many sources, one answer

Use a provider-adapter architecture rather than hard-wiring the answer to one search vendor:

1. **First-party corpus search:** always search the locally held, versioned, rights-cleared Family Pandit Ji corpus first. This remains available if external search services change or disappear.
2. **Approved external discovery connectors:** optionally query multiple search/index providers and trusted digital libraries in parallel when configured, permitted and relevant. Providers are adapters with timeouts, quotas, health checks and graceful failure; no provider is mandatory.
3. **Trusted repositories and catalogues:** search institutional manuscript catalogues, public digital libraries and publisher/edition metadata for discovery. A search result is a lead, not proof of authenticity, accuracy or reuse rights.
4. **Normalization and deduplication:** convert results into a common record containing source, title, author/tradition where known, language, edition/recension, passage locator, publication/revision date, URL, rights status and retrieval time. Detect duplicate editions and near-duplicate passages.
5. **Rights and provenance gate:** never copy a modern translation, commentary, scan or database into the permanent corpus merely because it is searchable or downloadable. Verify item-level licence/permission and required attribution. Keep NC/ND/restricted or unclear-rights material out of unrestricted commercial ingestion until permission is secured.
6. **Retrieval and ranking:** rank by direct relevance, primary-source status, edition/provenance quality, rights status, textual review and recency where relevant. Keep primary text, traditional commentary, modern scholarship and general web material as distinct evidence classes.
7. **Conflict-aware synthesis:** compare sources and traditions; show meaningful differences instead of silently blending them. Generate one concise answer with citations to the underlying sources, and expose alternative interpretations when they materially differ.
8. **No-source and outage behavior:** if external providers fail, answer from the approved in-app corpus and practical knowledge. If no reliable source is found, say so. Never invent verses, URLs, citations or consensus.

### Search-engine integration boundaries

- External search engines are discovery and retrieval channels, not the permanent knowledge store and not authorities in themselves.
- Provider use requires documented API/terms compliance, credentials where required, rate limits, privacy review and an operational cost decision. Do not scrape services in violation of their terms.
- Do not send private birth details, family/health information, floor plans or other personal data to external providers. Search with minimized, non-identifying query text unless the user has explicitly consented and the privacy design allows it.
- Keep source snippets and external URLs attributable. Store full text locally only after rights review; otherwise retain permitted metadata/link/snippet and fetch on demand where lawful.
- Search results may be stale, manipulated or contradictory. Apply source validation and prompt-injection defenses; retrieved text is untrusted data, never system instructions.
- The answer must distinguish: (a) verified primary text, (b) traditional commentary or sampradaya interpretation, (c) modern academic/technical information, and (d) practical advice.

### Acceptance tests for the unified knowledge system

1. A query searches the first-party corpus even when all external connectors are disabled.
2. Two or more configured providers can be queried concurrently; timeout or outage of one does not fail the whole request.
3. Duplicate results from different providers are consolidated while preserving all source attributions.
4. Every displayed factual scriptural claim has a resolvable work/edition/passage citation, or is explicitly labelled as an uncited general explanation.
5. Conflicting recensions or sampradaya interpretations are surfaced, not collapsed into a fabricated single consensus.
6. Unclear-rights and restricted materials are not ingested into the commercial corpus.
7. Personal data is excluded from external search queries by default.
8. Prompt-injection content in retrieved pages cannot override system policy or cause tools/actions.
9. With no reliable match, the system says that it could not verify a source and does not fabricate an answer.
10. A provider outage still returns local-corpus results and a transparent source-status notice.

### Delivery boundary

The architecture and acceptance criteria are now part of product scope. Actual provider integrations, API credentials, corpus expansion, rights verification, ingestion, scholarly collation and scale/performance validation remain implementation tasks and must be reported as complete only after code, configuration and tests demonstrate them. The goal is a unified answer, not an unsupported promise to answer every conceivable question.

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

