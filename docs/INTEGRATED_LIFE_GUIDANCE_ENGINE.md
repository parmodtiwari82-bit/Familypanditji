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
