# Premium feature specification: Pandit Ji Morning Alarm

**Status: planned; not implemented.** This document defines the product and engineering acceptance criteria. It must not be presented as a working alarm until native-device tests pass.

## Product promise

A subscriber can schedule a daily or selected-day alarm that starts a calm, devotional morning sequence: a short greeting, a selected or rotating mantra/shloka, an optional meaning, and a brief positive sankalp. The feature is an audio companion, not a substitute for medical alarms or emergency alerts.

## User experience

1. User chooses alarm time, repeat days, timezone, volume behavior, and optional gentle fade-in.
2. User chooses a playlist mode: aarti only, chapter only, aarti plus chapter, daily rotation, a selected mantra, or a curated morning sequence.
3. User can preview each audio item and its text/source before saving.
4. At the scheduled time, show a prominent alarm notification/screen with Stop and Snooze controls.
5. Playback continues only while the user has granted the required OS permissions; explain device-specific restrictions and provide a clear fallback.
6. User can disable, edit, skip a day, or delete an alarm at any time.

## Default and customer-created playlists

The first-run experience must include a ready-to-use **Family Pandit Ji Morning Sadhana** playlist. Customers should not need to build a playlist before setting their first alarm. The default playlist is a curated sequence and can be previewed, selected, and used immediately.

Proposed default sequence (each item can be skipped or reordered by the customer):
1. Gentle Omkar / ॐकार नाद (short, calm opening)
2. Morning prayer and Gayatri Mantra
3. Navagraha shanti selections (clearly labelled as devotional prayers, not guaranteed remedies)
4. Positive sankalp / gratitude reflection
5. Optional 2–5 minute silent meditation bell

Provide additional curated starter playlists, for example:
- Positive Energy & Inner Strength
- Navagraha Shanti
- Shiva Dhyan & Mahamrityunjaya
- Hanuman Bhakti & Courage
- Peaceful Night / Sleep Preparation

**Customer playlist builder (all users):**
- Create multiple personal playlists with a customer-chosen title and optional description.
- Add items from the approved catalogue; remove items; reorder by drag/drop or accessible move-up/down controls.
- Choose language, audio voice/recording, meaning on/off, item duration where supported, and repeat behavior.
- Preview text, pronunciation/audio, source, meaning, duration, and rights/review status before adding an item.
- Duplicate a curated playlist as a starting point; edit the copy without changing the shared default.
- Save, rename, duplicate, archive, and delete personal playlists; choose one as the default for a specific alarm.
- Build separate schedules for different days/times and select a different personal playlist per schedule.
- Keep personal playlists private to their owner by default. Sharing/community playlists are out of scope until moderation, rights, and consent controls exist.

**Ownership and data rules:**
- A customer can edit their own playlists only; server-side authorization must reject cross-account reads/writes.
- Curated Family Pandit Ji playlists are read-only templates. Customer edits create a personal copy.
- Store playlist items as stable catalogue item IDs plus explicit order; do not copy unreviewed text/audio into user-created content.
- Deleting a personal playlist must not delete shared catalogue items or other customers' playlists.
- Export/delete account flows must include personal playlists and alarm schedules.
- If an item is withdrawn for rights or safety review, prevent new scheduling and show a clear replacement notice; do not silently substitute a different mantra.

## Initial content pack

- Gayatri Mantra
- Mahamrityunjaya Mantra
- Selected Bhagavad Gita shloka with a concise meaning
- Morning stotra/prarthana
- Aarti library: Ganesha, Shiva, Hanuman, Durga and Krishna (selectable; text/audio must be rights-cleared)
- Scripture chapter reading: selectable Bhagavad Gita chapters, with chapter-by-chapter daily rotation
- Short positive sankalp

Every item (including each aarti and chapter) must carry language, source/edition, text, audio provenance, rights status, duration, and review status. Users may choose aarti-only, chapter-only, both together, or daily rotation. Do not ship copyrighted recordings or translations without permission. Prefer original recordings or properly licensed/public-domain material. Sanskrit pronunciation and meaning require review; do not imply acharya approval before it exists.

## Free vs Premium entitlement proposal

| Capability | Free (proposed) | Premium (proposed) |
|---|---|---|
| Morning audio | Small starter selection | Full curated library |
| Scheduled alarm | One basic alarm | Multiple alarms and family profiles |
| Daily rotation | Limited preview | Full daily rotation and custom playlists |
| Meanings | Selected items | Expanded shloka/mantra meanings |
| Offline playback | No/limited | Downloaded, rights-cleared audio |

Entitlements, limits, pricing, billing provider, trial, cancellation, refund, and grace-period behavior are **not decided**. Keep all limits server-configurable; never hard-code a price in the client.

## Android implementation requirements

A browser tab or PWA cannot reliably guarantee audio autoplay when the app is closed or the device is locked. Reliable alarm behavior requires a native Android implementation (Flutter with platform channels or native Android):

- Schedule exact alarms using the Android-supported alarm APIs and request exact-alarm permission only when needed and permitted by the OS/policy.
- Use an appropriate notification channel and foreground media service for ongoing playback; comply with current Android foreground-service and notification requirements.
- Handle lock screen, Stop/Snooze actions, audio focus, volume, Do Not Disturb policy, and interruption by calls/other audio.
- Re-register alarms after reboot, app update, time/timezone change, and daylight-saving/timezone changes.
- Handle battery optimization/vendor restrictions with transparent guidance; never promise guaranteed playback on every device.
- Persist schedules locally and define safe backup/account-sync behavior. Do not store birth details or unrelated sensitive data for this feature.
- Cache only audio that is licensed for offline use; verify checksum and handle storage exhaustion/corrupt downloads.
- Avoid duplicate playback when an alarm is rescheduled or the process is restarted.

## Backend/API contract to implement

Suggested resource model:

- `AlarmSchedule`: id, owner_id, local_time, timezone, repeat_days, enabled, playlist_id, snooze_minutes, created_at, updated_at.
- `MorningPlaylist`: id, title, language, items, entitlement_tier, active.
- `AudioItem`: id, title, language, text, meaning, source_id, audio_asset_id, duration_seconds, rights_status, review_status.
- `Entitlement`: owner_id, tier, status, valid_until, feature_flags.

Suggested endpoints (not yet implemented):
- `GET /api/morning-alarm/catalogue`
- `GET /api/morning-alarm/schedules`
- `POST /api/morning-alarm/schedules`
- `PATCH /api/morning-alarm/schedules/{schedule_id}`
- `DELETE /api/morning-alarm/schedules/{schedule_id}`
- `GET /api/subscription/entitlements`

The server validates ownership, schedule bounds, repeat days, playlist rights/review status, and entitlement. The device is responsible for local alarm scheduling and playback; server availability must not be required at alarm time after content is downloaded.

## Privacy, safety, accessibility

- Request only permissions needed for alarm delivery, notifications, and optional audio downloads.
- Explain exact-alarm, notification, and battery settings in plain Hindi/English.
- Provide large accessible Stop/Snooze controls and text alternatives.
- Do not use guilt, fear, or claims that a mantra guarantees health, wealth, or outcomes.
- Let users choose language and disable spoken meanings.
- Provide deletion/export behavior for schedules and downloaded content.

## Acceptance tests / release gate

- Alarm fires at the configured local time on supported Android versions with app foregrounded, backgrounded, and process killed; document any OS/vendor limitation.
- Reboot, timezone change, daylight-saving transition, app update, permission denial, and battery restriction are tested.
- Stop and Snooze work from lock screen/notification and prevent duplicate playback.
- Offline playback works after a completed download; network loss does not break a scheduled local alarm.
- Free/Premium entitlements are enforced server-side and tested for expiry, cancellation, restore purchase, and offline grace behavior.
- Audio rights, Sanskrit text, pronunciation, translation, and source citations are verified before publication.
- Privacy, permission rationale, accessibility, and subscription disclosures are reviewed.
- Automated tests and a device test matrix pass on the release commit.

## Delivery sequence

1. Finalize content metadata and entitlement rules.
2. Implement backend catalogue, schedule validation, and entitlement APIs.
3. Build Android alarm scheduling, notification, media service, reboot/time-change rescheduling.
4. Add app UI, preview, playlist selection, and subscription paywall.
5. Add offline asset delivery and license controls.
6. Run physical-device QA and release-gate checks.

**Current repository status:** this is a product/engineering specification only. No API, native alarm service, subscription billing, audio pack, or production alarm playback is claimed as implemented.


## Seven-day default rotation and Lakshmi content

The catalogue now declares a weekday-based starter rotation (weekday numbering: Sunday=0 through Saturday=6). Friday's default devotional set is dedicated to Mahalakshmi and includes the Lakshmi Beej Mantra, Mahalakshmi Mantra, and Lakshmi Aarti. The catalogue also lists the Mahalakshmi Gayatri Mantra, Sri Sukta, Kanakadhara Stotram, and Mahalakshmi Ashtakam as selectable content.

Other days have starter themes for Omkar/Sun prayer, Shiva, Hanuman, Ganesha, Gayatri/Gita, and Shani peace prayer. The customer may replace any day's playlist with a personal playlist, reorder or remove items, or copy a curated playlist before editing it.

These are catalogue and product requirements only. Mantra wording, pronunciation, source/recension, translations, audio provenance, and rights remain subject to verification; audio is not yet available. The weekly rotation does not mean an Android alarm or customer playlist backend has shipped.
