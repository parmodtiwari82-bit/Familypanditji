# AI Vastu inspection and in-app compass

**Status: partial client-side foundation implemented; full feature not complete or device-validated.** The current web UI includes an in-app orientation-sensor compass with manual N/E/S/W fallback, camera preview start/stop, user-selected room labels/directions, and basic new-build directional zoning suggestions. It does not yet perform AI camera/room recognition, capture or analyze a floor plan, generate a dimensioned 2D layout, or provide a source-cited Vastu rule engine. Do not advertise those unfinished capabilities as working. Sensor behavior, camera permissions, and cleanup still require supported-device QA.

## Current implementation boundary (verified 3 December 2026)

- Implemented in `index.html`: in-app compass interface using device orientation events where supported, iOS permission request path, heading display, and manual cardinal-direction fallback.
- Implemented in `index.html`: camera preview start/stop using browser media capture; camera tracks are stopped on explicit stop, restart, and page hide.
- Implemented in `index.html`: manual room label/direction selection and a basic direction-based new-house zoning suggestion panel.
- Implemented safety hardening: Vastu output is rendered with text nodes rather than interpolating user input into HTML; orientation listeners are removed during cleanup.
- Implemented in `backend/main.py`: camera permission is allowed for the same origin so the in-app camera preview can request access.
- Not implemented: AI vision/room recognition, automatic room-direction inference, intentional still-image capture and analysis, editable 2D floor-plan generation, measured/dimensioned plan, structured source-cited Vastu knowledge catalogue, and persisted private inspection reports.
- Not yet verified on physical devices: sensor accuracy/calibration, magnetic-vs-true-north behavior, camera permission denial/revocation, and supported-browser compatibility. CI validates syntax and repository tests, not physical sensor/camera behavior.

## Product goal

Add an in-app **AI Vastu Inspection** flow. A user can describe the concern, set the home's orientation, walk through the home with the camera, and label the main entrance, rooms, kitchen, puja place, toilets, bathrooms, stairs, windows and other relevant areas. The app combines explicitly confirmed room labels, measured/selected directions, optional floor-plan notes and visible camera context to provide cautious guidance based on clearly named traditional Vastu references.

The feature must not claim that Vastu causes illness, financial loss, relationship problems or other misfortune. It must not frighten users, guarantee outcomes, or recommend demolition or expensive remedies as a default. Distinguish traditional belief from measurable building-safety concerns.

## In-app compass requirements

- Provide a compass screen inside Family Pandit Ji; never require a separate compass app.
- On supported phones, use the device magnetometer/orientation sensors through the platform's native capability or supported browser APIs, subject to permission and secure-context requirements.
- Show heading in degrees and N/E/S/W/NE/SE/SW/NW, plus a visible accuracy/availability state.
- Provide calibration instructions and warn about magnetic interference from steel, appliances, vehicles, speakers and magnetic phone cases.
- State whether the displayed reference is magnetic north or true north. Apply magnetic declination only when a trusted location/time source is available; disclose the source and date. Do not silently label magnetic north as true north.
- If the device has no magnetometer, sensor access is denied, or readings are unreliable, clearly switch to **manual direction setup**. Let the user align a known north direction from a reliable map/compass reference and confirm it. Keep the source marked as user-set, not sensor-measured.
- GPS course-over-ground may be offered only while the user is moving and only as a rough travel bearing. Never present stationary GPS as a compass.
- Never fabricate a heading or infer precise room orientation from a single camera frame.

## Camera walkthrough

1. Explain camera permission and privacy before activation.
2. Let the user start/stop preview and capture still images or short clips intentionally; do not record continuously in the background.
3. Ask the user to confirm the entrance direction and room labels. Offer a simple room-by-room checklist and optional rough floor-plan sketch.
4. For each room, collect its label, floor, approximate position, door/window orientation and the compass heading recorded at the doorway or selected wall.
5. Show the heading and confidence while the user points the phone; prompt the user to pause and calibrate if readings fluctuate.
6. Do not upload photos/video by default. If remote AI analysis is later enabled, obtain separate explicit consent, disclose retention/use, allow deletion, and avoid capturing faces, documents, valuables or neighbouring homes where possible.
7. Provide manual entry for users who do not want to use the camera.

## Vastu knowledge and answer contract

- Build a structured, source-traceable knowledge catalogue covering foundational Vastu concepts, directional associations, plot/entrance, rooms, kitchen/fire, water, puja place, toilets/bathrooms, stairs, ventilation/light, proportions and practical low-cost corrections.
- Record the named text/tradition, edition/source, language, passage/page, interpretation and review status for each rule. Do not present modern popular claims as universal ancient scripture.
- Where schools or regional practices differ, show the difference and ask which tradition the user follows; do not collapse conflicting rules into one absolute verdict.
- The response should contain: observed/user-confirmed layout facts; sensor/manual direction source and confidence; applicable traditional principle with citation; possible concern (not a diagnosis); low-cost reversible options; what cannot be concluded; and when to consult an architect/electrician/plumber/structural engineer.
- Prefer non-destructive changes (placement, lighting, ventilation, storage, screens and routine adjustments). Never advise unsafe structural changes or blocking exits, ventilation, electrical access or plumbing.
- Do not promise that a remedy will solve life problems or guarantee prosperity, health or peace.

## Suggested flow

1. User asks a Vastu question in Pandit Ji chat.
2. Assistant offers the optional Vastu inspection flow.
3. User sets location permission only if needed for declination/map context; location is not mandatory for manual mode.
4. In-app compass test → calibration → confirm north.
5. Add entrance and room labels; camera walkthrough or manual floor plan.
6. Review the collected layout and direction data with the user before analysis.
7. Generate a cited, confidence-labelled traditional Vastu explanation and practical suggestions.
8. Save the report only after explicit user consent; provide delete/export controls.

## API/data model proposal

Keep this as a client-first feature until authentication, private media storage, retention and deletion controls are ready. Do not persist home photos or precise home layouts in public/static paths.

A future inspection record may include:
- opaque inspection ID and owner ID from authenticated server-side identity;
- direction source: sensor, user-manual, or moving-GPS-estimate;
- heading degrees, north reference, accuracy/confidence and calibration timestamp;
- room labels and user-confirmed relative positions;
- optional private media references with explicit consent and retention metadata;
- analysis version, cited rule IDs, limitations and user approval timestamp.

Never accept a client-supplied owner ID as proof of ownership. Do not enable cloud image analysis or save a floor plan until access control and deletion are tested.

## Acceptance tests

- Sensor-capable Android device returns a changing heading and all cardinal/intercardinal labels correctly.
- Sensor permission denied/unavailable produces a usable manual setup and never invents a sensor reading.
- Magnetic interference/unstable readings trigger a calibration warning.
- Magnetic vs true north is labelled correctly; declination is never guessed.
- GPS bearing is labelled as moving-only estimate and unavailable while stationary.
- User can complete a camera-free manual walkthrough.
- User reviews and confirms rooms/directions before analysis.
- Camera permission denial does not block the feature's manual path.
- No photo, video or floor plan is uploaded or retained without explicit consent.
- Vastu answers cite the exact source/tradition and disclose uncertainty/disagreement.
- No deterministic claims that Vastu caused personal misfortune; no guaranteed or destructive remedies.
- Safety-critical building concerns are referred to qualified professionals.


## New-build house planning assistant (plot-to-layout)

Add a second entry point: **"घर बनवाने के लिए वास्तु-अनुकूल नक्शा सुझाएँ"**. This is a planning assistant, separate from inspection of an existing home.

### User inputs

Collect the minimum data needed before drawing a concept:
- plot width and length, unit, plot shape and any irregular corners;
- which side(s) face a public road and the confirmed north direction;
- plot entrance/gate position and any known easements or site restrictions;
- desired floors, bedrooms, bathrooms, kitchen, puja space, parking, utility/laundry, store and family/living areas;
- household needs such as accessibility, ventilation, daylight and privacy;
- local authority/building rules and setback/FAR/height limits, if known. If unknown, mark these as requiring local verification.

Allow a "quick concept" with partial inputs, but clearly label assumptions and never pretend an incomplete plan is construction-ready.

### What the app should generate

- A direction-aware **conceptual room-zoning plan** with a compass rose and labelled north/east/south/west.
- Suggested zones for kitchen, puja/mandir, bedrooms, living/dining, toilets/bathrooms, stairs, parking, water/storage and open spaces, based on the selected Vastu tradition and the user's stated priorities.
- A readable 2D schematic/floor-plan preview with approximate room dimensions only when plot dimensions and constraints support them.
- A room-by-room explanation: suggested location, traditional Vastu basis/source, alternative placements where schools differ, practical pros/cons, and confidence/assumption notes.
- At least one practical non-Vastu layout alternative where daylight, cross-ventilation, plumbing, circulation, privacy, accessibility or site constraints make the traditional placement unsuitable.
- A downloadable/shareable brief for an architect, not a stamped engineering/municipal drawing.

### Design principles

- Never force every room into a rigid universal direction. Vastu schools, regional practice and texts differ; show the selected rule-set and cite its source.
- Prioritize safe circulation, daylight, ventilation, sanitation, fire egress, structural grid, plumbing efficiency and accessibility. Vastu suggestions must not override these.
- Do not calculate structural members, foundations, beams, columns, electrical load, plumbing sizing or code compliance as if professionally certified.
- Do not label the output "approved", "sanctioned", "architectural working drawing" or "construction-ready".
- Before construction, require review by a locally licensed architect/engineer and verification against the applicable development authority, bylaws, setbacks, FAR/FSI, fire and safety requirements.

### Proposed output contract

The plan response should include:
1. confirmed plot orientation and input assumptions;
2. compass-marked site outline and road edge(s);
3. room-zone diagram with labels and approximate dimensions (or explicitly "not dimensioned");
4. Vastu rule references and tradition profile used;
5. conflicts, alternatives and practical building-design notes;
6. items requiring architect/engineer/local-authority verification;
7. clear disclaimer that this is an educational concept, not a construction drawing.

### Acceptance tests

- Rotating the plot orientation rotates all direction labels and suggested zones consistently.
- Road frontage on any cardinal side is supported; corner plots can show two road edges.
- Missing or conflicting north input blocks directional recommendations until user confirmation or marks the result as provisional.
- Dimensions, unit conversions and room-area totals are internally consistent.
- The generator never claims code compliance or construction readiness.
- The output always shows at least one non-Vastu practical constraint note.
- The user can select a named Vastu tradition or choose "compare traditions"; conflicting rules are displayed as alternatives.
- The schematic is clearly distinguished from a professional CAD/structural drawing.
