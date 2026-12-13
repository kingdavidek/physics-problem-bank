# Zorp expressions, poses and turning (E8)

**Status:** Phase 0 built and committed (17b8b38); Phase 1 built and committed upstream (a951fd5); Phase 2 built 2026-09-29; Phase 3 (views and the pinch-turn) built 2026-09-29; Phase 4 (pose library, arm shapes, beat engine, fist-pump jump) built 2026-09-30; Phase 5 (wiring into app moments) built 2026-09-30; Phase 7 (polish, idle life, performance, docs) built 2026-10-01, awaiting David's review. **Phase 6 (pose-kit parity and the static-still helper) is not built**: David asked to go straight to Phase 7, and Phase 7 does not depend on it. Decisions D1–D5 confirmed by David 2026-09-29 (§7.1); §2 is frozen. Written 2026-09-29 against `main` at 4db62e2. Sources read: `templates/partials/buddy.html`, `partials/zorp_overlays.html`, `partials/zorp_kit.html`, `models/zorp_kit.py`, `static/js/zorp-motion.js`, `zorp-triggers.js`, `celebrate.js`, `study-buddy.js`, `guide.js`, `guide-catalog.js`, `welcome.js`, `styleguide.js`, `static/css/motion.css`, `chrome.css`, `static/js/sw.js`, `docs/MASCOT_MOTION_AND_ONBOARDING.md` (E7), `docs/ANIMATION_ONBOARDING.md` (E6), `docs/SECURITY_AND_GDPR.md`, `docs/DPIA.md`, `docs/AI_HANDOFF.md`, and every smoke test that pins the mascot.
**Owner of decisions:** David. **Builder:** any agent. One phase per commit. David confirms each phase before the next one starts. Commit and push only when David explicitly asks.
**Read first:** `docs/AI_HANDOFF.md` §3 rule 17 (`AI_HANDOFF.md:88`), `docs/MASCOT_MOTION_AND_ONBOARDING.md` §2 (E7 decisions; all still stand), `docs/SECURITY_AND_GDPR.md` §6.1 (`:346-351`), the DPIA nudge row (`docs/DPIA.md:48`, `:70`).
**Epic id:** E8. Checked: no `E8` exists anywhere in `docs/`, `app.py`, `static/js/` or `scripts/`. The ids in use are E1–E7 plus the G8/ES tracks, which use different prefixes.

---

## 0. What we are building, in one paragraph

Zorp stays the same hand-drawn inline SVG character: the same blob, face plate, antennae and colours. What changes is that the face stops being seven hard-coded drawings and becomes a set of parts that can be combined. There are separate channels for **eyes, brows, mouth, cheeks and effects**, drawn once in a shared parts library. Named **presets** combine them: several kinds of smile, a closed-eyes "^^" smile, rosy cheeks, bashful blush with a sweat drop, "aww" goo-goo eyes, wow, dizzy, sleepy, sparkle and love eyes, and more. The body gets **views** (front, ¾, side profile at 90°, back, back-glance) with a "pinch-turn" between them. It also gets a **pose library** (fist-pump jump, victory jump, flex, shrug, bow, think-with-chin-hand, dance, sit, float…), all driven by data tables. A small **choreography layer** in `zorp-motion.js` chains poses, expressions and effects with anticipation, squash-and-stretch and follow-through. Every existing clip, face name, API call and smoke keeps working. Every new clip has a reduced-motion variant and a `data-motion="off"` variant. A safeguarding table decides which expressions may appear at which app moments, and a smoke enforces it, so no sad face is ever used to pressure a pupil. Each phase ends with a `/styleguide#zorp-gallery` update and a screenshot contact sheet David can check on his phone. No libraries, no Lottie, no CDN, no new personal data.

---

## 1. Where Zorp is today, and the gaps

### 1.1 What exists (verified)

| Thing | Where | State |
|---|---|---|
| Live rig, one inline 64×64 SVG | `templates/partials/buddy.html:25-174` | The `<svg>` opens at `:27`. It contains `buddy-root` (`:28`), `buddy-shadow` (`:29-31`), `buddy-arm--l/--r` single-stroke paths behind the body (`:33-38`), and `buddy-head` (`:39`) holding the antennae (`:41-48`), body plus highlight (`:50-53`), face plate (`:55`), **7 hand-drawn face groups** (`:57-163`) and the hat overlay (`:163`). Feet are outside the head (`:166-171`). |
| Faces | same file | `nudge` (`:57-73`, with the `data-mouth` smile/grin/cat swap at `:70-72`), `milestone` (`:74-90`, gold stars), `celebrate` (`:91-101`, closed "^^" eyes plus cheeks at `:99-100`), `qotd-nudge` (`:102-117`, one brow at `:103`, "o" mouth), `streak-risk` (`:118-134`, **a frown** at `:131` plus a flame), `weak-topic` (`:135-151`, brows at `:136-137`, flat mouth), `friend-challenge` (`:152-162`, one closed eye). Brows already exist informally in two faces. |
| Face switching | `static/css/chrome.css:767-777` | `.buddy-face{display:none}` plus eight `.study-buddy-face[data-face=…]` show-rules. All seven faces are in the DOM of every instance. |
| Look / cosmetics | `buddy.html:27`, `motion.css:59-70`, `models/zorp_kit.py:60-90`, `partials/zorp_overlays.html` | `data-zorp-colour/antenna/feet`, `data-mouth` (resting face only), hats and shoes anchored at (32, 14.5) and (24/40, 56.5). |
| Runtime `window.pbZorp` | `static/js/zorp-motion.js` (26,602 B, 735 lines) | `CLIP_NAMES` (`:7`), `FACES` allowlist (`:8`), E6 `GESTURES` (`:9`), react tables (`:13-26`, with `wrong → weak_topic` face at `:23`), JS-created thought bubble (`:28-33`, `:171-208`), `motionLevel()` reading `data-motion` (`:41-49`), `visiblePupils` keyed by face class (`:106-109`), `setFace`/`tempFace` (`:111-135`), clips table (`:259-536`), and `play()` with a reduced branch that does face swap plus colour pulse only (`:538-599`, `:573-587`). `react()` bails when motion is `off` (`:643`) and has cooldowns and a rare-protect window (`:641-681`). Idle blink (`:695-718`). Export (`:726-734`). |
| `sleep` face | `zorp-motion.js:512-535` | A hack. `data-face="sleep"` matches no show-rule, so **no face is drawn at all** (a blank plate). `templates/offline.html` sets it in markup. |
| CSS | `static/css/motion.css` (4,844 B; cap 8,000 at `test_zorp_motion_smoke.py:33`) | Pivots (`:4-18`), CSS idle (`:19-31`), reduced and `data-motion` mirrors (`:36-53`), cosmetics (`:59-70`). E6 gestures and `.buddy-head/.buddy-eye` pivots live in `chrome.css:761-766` and `:1338-1380`. The `.buddy-mascot` has `filter: drop-shadow` (`chrome.css:759`). |
| Consumers | `celebrate.js:19-30` (`reactMascot`), `:170`, `:177`; `study-buddy.js:44-61` (its own `FACE_OK` plus emoji map), `:71-83`, `:339-341`; `guide.js:35-36` (`LEGACY_GESTURES`/`ZORP_GESTURES`), `:310-323` (its own face allowlist), `:366-374`; `guide-catalog.js` (`face:`/`gesture:` per step); `welcome.js:39-55`, `:77`; `zorp-triggers.js:34-47` (`data-zorp-autoplay`) | Face names are allowlisted in **three** separate places (`zorp-motion.js:8`, `study-buddy.js:44-52`, `guide.js:311-319`). |
| Instances per page | `base.html:257` (PWA banner, every page including anonymous), `:242` via `partials/guide.html:6` (authenticated), `:289` (corner buddy) | Plus empty states, the streak-ring peek, `/welcome` hero, `/offline`, `/styleguide`, `/guide-preview`. |
| Static pose kit | `models/zorp_kit.py:15-32` (viewBox 80×80, 11 tokens), `partials/zorp_kit.html:15-31` (same art offset by +8,+8) | Separate drawing. `test_zorp_kit_smoke.py` pins the tokens, the markup and the headwear byte-for-byte (`:57-117`, `:182-264`). |
| Dev preview | `/styleguide` (`app.py:5485-5494`), `/guide-preview`; gate `_guide_preview_enabled()` (`app.py:5474-5483`) | `PB_STYLEGUIDE=1` or `PB_TESTING=1`; else localhost; else any host when `SITE_URL` is not `https://`. Styleguide sections: faces grid (`styleguide.html:115-126`), gestures, pose kit, Motion (`:157-199`). `styleguide.js?v=4` (`:562`). |
| CSP | `app.py:1128-1131` | `script-src 'self' 'nonce-…'` (no `'unsafe-inline'`); `style-src 'self' 'unsafe-inline'`, so inline `style=""` attributes are allowed. JSON data islands are allowed and pinned by `test_csp_smoke.py`. |

### 1.2 Measured baseline (record these; the budgets below compare to them)

Measured by rendering `buddy_mascot()` through Jinja in memory, the same way as `test_default_render_has_no_look`:

| Measure | Today |
|---|---|
| One default instance | **7,249 B** (1,277 B gzip), **98 elements** |
| One instance with the fullest look (violet + short antenna + mortarboard + big feet + grin + sneakers) | 8,344 B (1,551 B gzip), 111 elements |
| Of which the 7 face groups | 5,463 B (75%) |
| 3 instances on an authenticated page | 21,747 B (1,425 B gzip; repeats compress well) |
| `motion.css` | 4,844 B / 8,000 cap | `9,170 B` (cap 12,000; dark-mode glow colour, side-view sweat rule) |
| `zorp-motion.js` | 26,602 B (no cap) | `53,081 B`; cap **raised 48,000 to 56,000 on 2026-10-01** (David: "raise the cap by however much you need"). Idle life (blink, glance, antenna twitch, the `look-around` clip, IntersectionObserver, typing and input pauses) added about 5.1 KB; review fixes and dead-code removal netted about 200 B. Headroom 2,919 B (5%). `zorp-poses.js` `25,662 B`, cap 26,000 unchanged (no raise needed) |
| CSS tree (`test_u8_a11y_smoke.py:61`, `:87`) | 232,501 / 240,000 total; **207,509 / 210,000 core (about 2.5 KB of headroom)** |
| Cache pins | `chrome.css?v=44`, `motion.css?v=3`, `zorp-motion.js?v=4`, `zorp-triggers.js?v=1`, `study-buddy.js?v=25`, `guide-catalog.js?v=10`, `guide.js?v=14`, `celebrate.js?v=10` (`base.html:30-69`), `welcome.js?v=2` (`welcome.html:115`), `styleguide.js?v=4`, `guide-preview.js?v=7`, `sw.js` `pb-v93` (`sw.js:2`) |

### 1.3 Gaps against David's wish list

| Wish | Gap today |
|---|---|
| "More expressive face": embarrassed cheeks, goo-goo eyes, rouge cheeks, closed-eyes smile, many smile types | 7 fixed faces. Only one closed-eye smile ("^^" in `celebrate`) and one cheek style. No blush, sweat, tears, sparkle or love eyes, wow, dizzy or laugh. A new face costs about 800 B in every instance on every page. The `sleep` face is blank. |
| Faces that combine | No channels. Mouth swaps work on `nudge` only (`motion.css:67-70`). |
| "From the side, turning 90 degrees" | Front view only. Nothing can mirror. Arms are always behind the body. No face-slide. |
| "Striking poses", "jumping with one fist in the air" | Arms are one curved stroke with no hand or elbow. Poses exist only inside clips as keyframes; there is no pose vocabulary, no hold, and no way to chain pose A → pose B. `cheer` raises both arms. There is no one-arm fist pump. |
| Dynamic feel | Clips are single keyframe lists. No shared anticipation or follow-through helpers. The arm pivots are bbox-relative (`motion.css:13-14`), so a new arm shape would move its own pivot. |
| One vocabulary everywhere | Face names are duplicated in three JS files. The static pose kit is a separate drawing and will drift from the live rig. |

---

## 2. Design decisions (confirmed 2026-09-29; frozen like E7 §2)

1. **Same character, more acting.** Silhouette, colours, face plate, antennae, feet and overlays stay as they are. E6 §2 #1 ("one mascot"), E7 §2 #1 and E7 §2 #13 (no second character) all stand. *2026-11-08: the "automatic-only, no pupil-facing picker" half of E7 §2 #13 was relaxed by David's answer 8 (E10 phase 6b): badges unlock cosmetics and the pupil chooses in the profile wardrobe; see `docs/ZORP_ARRIVAL_AND_CELEBRATIONS_PLAN.md` section 11.10.*
2. **Hand-built SVG + WAAPI/CSS only** (rule 17, `AI_HANDOFF.md:88`). Also banned for performance: animating path `d` (morphing), SMIL `<animate>`, animating `filter`, canvas. Only `transform` and `opacity` are animated. Expressions change by **swapping parts**, the way 2D cartoons do, with a tiny squeeze across the swap so it doesn't look like a hard cut.
3. **Faces are made from channels.** The channels are `eyeL`, `eyeR` (set together as `eyes`), `brows`, `mouth`, `cheeks`, `fx`. A **preset** is a named combination. The 7 legacy face names plus `sleep` stay valid forever as presets. `setFace(name)` keeps its signature and behaviour. The API emoji field (`models/buddy.py:32-40`) does not change.
4. **One source of truth for data and one for art.**
   - Data: `models/zorp_rig.py` holds the channel variants, presets, views, poses, the context map and valence classes. It ships to JS as a JSON data island `#pb-zorp-rig`.
   - Art: `templates/partials/zorp_parts.html` holds Jinja macros, one per part variant. The live rig, the client-side parts library and (Phase 6) the pose-kit faces all draw from it.
   - Choreography (clip timing) stays in `zorp-motion.js` and refers to poses and presets by name. A smoke checks that every name it references exists in `zorp_rig.py`.
5. **Motion-level matrix** (extends E7 §2 #3):

   | | `full` | `reduced` (OS or setting) | `off` |
   |---|---|---|---|
   | Expression set by content (Guide line, buddy prompt, server render) | animated swap (80 ms squeeze) | instant swap | instant swap. A face is content, not motion. |
   | FX (sparkles, sweat, tear shine, zzz, !, ?) | animated, ≤3 Hz twinkle | shown **static** for the clip's duration | not shown on reactions (react is already off); static in server stills |
   | View turns | pinch-turn (≈300 ms) | instant view swap **only** if the clip's meaning needs it (e.g. side-point); otherwise stays front | stays front |
   | Poses and clips | full | face swap + E7 colour pulse; no translation, no limb snaps | `react()` returns `false` (unchanged, `zorp-motion.js:643`); explicit `play()` does face swap only |
   | Idle life (blinks, glances, antenna twitch) | yes | none | none |

6. **Valence rules (safeguarding; §4 gives the full checklist).** Every preset is labelled `positive`, `neutral` or `negative`:
   - `negative` presets (`sad`, `aww-teary`, `worried`, `embarrassed`, `dizzy`) are **never** used for streak risk, dismissals ("Not now", Skip, close), idle or absence, leaving a page, notifications, or next to a call to action.
   - A clip may pass through a `negative`/`neutral` beat but must **end on a positive or neutral preset** within ≤1.2 s.
   - **Blush is only for Zorp's own bashfulness** (being thanked, his own slapstick). It is never shown in reaction to the pupil's wrong answer.
   - A smoke enforces all of this from `zorp_rig.CONTEXT_MAP`.
7. **Budgets are recorded, not guessed.** New caps live as named constants in the new `scripts/test_zorp_expression_smoke.py`. Each phase measures and records the real bytes in that constant's comment and in the §2.1 ledger. CSS budgets are raised **once**, in Phase 1, with a dated entry (the E7 §2 #11 discipline).
8. **Each phase is reviewable from a phone.** Each phase updates `/styleguide#zorp-gallery` and produces a contact sheet with `scripts/zorp_gallery_snapshot.py` (Playwright, dev-only, not a smoke). The implementer attaches the PNGs to the phase report.
9. **Back-compat is additive.**
   - These keep working: the existing clip names (`zorp-motion.js:7`), API names (`test_zorp_motion_smoke.py:40`), `data-face` values, E6 gesture keyframe names and `playGesture`/`LEGACY_GESTURES` (`test_guide_smoke.py:145-155`), `data-zorp-autoplay`, and `react()` kinds.
   - Tests change only deliberately, in the same commit, with the reason in the commit message.
10. **No new data, no new processors, nothing more visible to others.** Expressions and poses are presentation only. *2026-11-08: there is now a pupil-facing cosmetics picker (the profile wardrobe, E10 phase 6b), with one new stored preference and its DPIA row; expressions and poses themselves still have no picker.*
11. **viewBox stays `0 0 64 64`** with `overflow: visible` (`motion.css:4`). All pivots, overlay anchors (`zorp_overlays.html` header) and sizes are in this frame. Raised fists and effects may go past the frame and are allowed to overflow. See D5.

### 2.1 Budget ledger (the implementer fills in "actual" per phase)

| Budget | Baseline | Cap from Phase 1 | Where it is pinned | Measured (Phase 0, 2026-09-29) | Measured (Phase 1, 2026-09-29) | Measured (Phase 2, 2026-09-29) | Measured (Phase 3, 2026-09-29) | Measured (Phase 4, 2026-09-30) | Measured (Phase 5, 2026-09-30) | Measured (Phase 7, 2026-10-01) |
|---|---|---|---|---|---|---|---|---|---|---|
| Default instance render | 7,249 B / 98 el. | **≤ 4,500 B, ≤ 70 elements** | `test_zorp_expression_smoke.py` `INSTANCE_DEFAULT_MAX_BYTES`, `INSTANCE_MAX_ELEMENTS` | `7,249 B / 98 el. (1,277 gzip)` | `2,454 B / 39 el. (671 gzip)`; heaviest preset (joy) 3,134 B | `2,493 B / 40 el. (676 gzip)`; heaviest preset (aww-teary) 3,494 B | `3,036 B / 50 el. (723 gzip)` (every preset stays within 4,500 B / 70 el.) | `3,036 B / 50 el. (723 gzip)` (byte-identical to Phase 3: the default render carries no pose markup) | `3,036 B / 50 el.` | `3,036 B / 50 el. (723 gzip)` (unchanged) |
| Fullest-look instance | 8,344 B | ≤ 5,800 B | `INSTANCE_LOOK_MAX_BYTES` | `8,344 B / 111 el. (1,551 gzip)` | `3,624 B / 52 el. (960 gzip)` | `3,663 B / 53 el. (966 gzip)` | `4,206 B / 63 el. (1,010 gzip)` | `4,206 B / 63 el. (1,010 gzip)` | `4,206 B / 63 el.` (unchanged) | `4,206 B / 63 el.` (unchanged) |
| Parts library `<template>` (once per JS page) | n/a | ≤ 16,000 B | `PARTS_LIBRARY_MAX_BYTES` | `n/a` | `6,959 B` (49 parts) | `12,169 B` (70 parts) | `13,432 B` (side variants added) | `14,614 B` (arm shapes rest/straight/fist/bent/bent-fist per side; cap 16,000 unchanged); `15,519 B` after the side-view redesign (2026-09-30, profile eye, mouth and arm parts; cap unchanged); `15,807 B` after its review (paddle arm, `side-bent`) | `15,807 B` (unchanged) | `15,920 B` (cap 16,000; 80 B headroom: the sparkle eye star and the `--zorp-glow` cheek fill added 113 B) |
| Rig JSON island (once per JS page) | n/a | ≤ 6,000 B | `RIG_JSON_MAX_BYTES` | `n/a` | `1,359 B` with tags (19 presets) | `2,802 B` with tags (30 presets) | `4,503 B` with tags (adds sparse `w` view rows and `m` variant maps) | `4,503 B` (unchanged; the pose table ships in `zorp-poses.js`) | `5,355 B` (the `c` map now ships every `react.*` context, `guide`, `guide.lore`, `guide.reward.big`) | `5,355 B` (unchanged) |
| Mascot bytes on an authenticated page (3 instances + library + island) | 21,747 B | ≤ 36,000 B uncompressed, ≤ 6,000 B gzip | `PAGE_MASCOT_MAX_BYTES`, `PAGE_MASCOT_MAX_GZIP` (render `/` as a logged-in test user) | `21,747 B / 1,425 gzip (3 instances: PWA banner, Guide overlay, corner)` | `15,680 B / 2,525 gzip` | `22,450 B / 3,824 gzip` | `27,043 B / 4,481 gzip` | `28,225 B / 4,623 gzip`; `29,622 B / 4,779 gzip` after the side-view redesign (2026-09-30); `29,909 B / 4,833 gzip` after its review | `30,375 B / 4,974 gzip` | `30,488 B / 4,977 gzip` |
| `zorp-motion.js` | 26,602 B | ≤ 48,000 B | `RUNTIME_JS_MAX_BYTES` (new) | `26,602 B` | `32,353 B` | `35,308 B` | `47,868 B` (cap 48,000; comments trimmed to fit; 47,691 before the second review fix) | `47,692 B` after the side-view review 2026-09-30 (`sideRot`, `sideTracks`; the side-point special case removed); `46,664 B` after the side-view redesign 2026-09-30 (`sideArms`, side-point angle); `45,803 B` at Phase 4 review (45,370 B as built, then +139 B review fix, +294 B shadow counter-translate in `cheer`/`hop`; net 2,065 B below Phase 3 after a behaviour-preserving trim of at least 4 KB plus the `register` hook and stubs); new `zorp-poses.js` `22,884 B` after the side-view review (profile arm angles and art, no overshoot in profile), `21,676 B` at Phase 4 (20,006 B as built; the review follow-up added layered arms, delayed shape swaps and the shadow counter-translate), cap 24,000 B (`POSES_JS_MAX_BYTES` in `test_zorp_expression_smoke.py`, ledger entry 2026-09-30) | `47,962 B` (cap 48,000; the `react` hook, the hidden-page stop, `turn` `instant` and plan hand-off, comments trimmed to fit); `zorp-poses.js` `25,415 B`, cap **raised 24,000 to 26,000** on 2026-09-30 (react planner and `REACT` table; `POSES_JS_MAX_BYTES` note) | `53,081 B`; cap **raised 48,000 to 56,000 on 2026-10-01** (David: "raise the cap by however much you need"). Idle life (blink, glance, antenna twitch, the `look-around` clip, IntersectionObserver, typing and input pauses) added about 5.1 KB; review fixes and dead-code removal netted about 200 B. Headroom 2,919 B (5%). `zorp-poses.js` `25,662 B`, cap 26,000 unchanged (no raise needed) |
| `motion.css` | 4,844 B | 8,000 → **12,000** | `test_zorp_motion_smoke.py:33` | `4,844 B` | `6,445 B` | `7,466 B` | `7,895 B` | `8,192 B`; `8,768 B` after the side-view review (2026-09-30) | `8,768 B` (unchanged) | `9,170 B` (cap 12,000; dark-mode glow colour, side-view sweat rule) |
| CSS total / core | 232,501 / 207,509 | 240,000 → **246,000** / 210,000 → **216,000** | `test_u8_a11y_smoke.py:61`, `:87` (dated comment, same format as the E7 entries at `:26-60`) | `232,501 / 207,509` | `233,523 / 208,531` | `234,544 / 209,552` | `234,973 / 209,981` | `235,846 / 210,854` (after the side-view review; 235,270 / 210,278 as first built) | `236,037 / 211,045` (`pages.css` +about 200 B, hero margin; caps unchanged) | `236,439 / 211,447` (caps 246,000 / 216,000 unchanged) |

Clip readability pass (2026-10-02): `zorp-poses.js` cap 26,000 raised to 30,400 (measured 27,637 B), then to **33,200** after the wave and side-point rebuild (measured 30,185 B) and the parts library cap 16,000 raised to 18,200 (measured 16,562 B), each need plus about 10 percent, David authorised raising caps when needed; `zorp-motion.js` 53,406 B of 56,000 and `motion.css` 9,170 B of 12,000 unchanged in cap.

Phase 1 partly offsets its CSS: deleting the 8 face show-rules at `chrome.css:767-777` saves about 600 B.

---

## 3. Art direction

### 3.1 Style rules (so new art matches the old)

- **Strokes:** ink `var(--ink-800)`, stroke width 1.6–2.1 in the 64 frame (the existing faces use 1.6–2.1), round caps and joins.
- **Highlights:** white `#fff`, top-right. One highlight on the default eyes; two ("double catch-light") on the goo-goo and aww eyes.
- **Colours:** new mascot-scoped custom properties in `motion.css`, each falling back to existing tokens, following the `--zorp-body` pattern at `motion.css:59`.
  - `--zorp-rouge: var(--streak-300)` for happy cheeks. This is the existing celebrate cheek colour (`buddy.html:99`).
  - `--zorp-blush: var(--streak-400)` for embarrassed hatching.
  - `--zorp-drop: var(--brand-400)` for sweat and tear drops.
  - **Never use `--wrong-*` or `--correct-*` in the face.** Red reads as "you were wrong", and those tokens carry grading meaning.
  - Never redefine `--brand-*` (pinned at `test_zorp_motion_smoke.py:217-232`).
- **Readability at 56 px.** Every expression must read in the corner (56 px, `chrome.css:755-760`) and the 72 px guide tour size (`chrome.css:1303-1306`). The gallery shows both sizes and the 128/160 px hero sizes.
- **Dark mode.** The gallery renders every expression in light and dark themes. The face plate is `--brand-50`, so check contrast against the dark page.
- **Effects are small.** No single effect may cover more than about 15% of the mascot's box. No full-mascot flashes.

### 3.2 Eyes, the main channel

Each eye is a separate part, drawn centred at its own (0,0) and placed by a positioning group at L (26.2, 35.2) and R (37.8, 35.2). That allows winks, asymmetric looks and side-view single eyes. The pupil group keeps the class `buddy-pupil`, so blink, the think glance and the point glance keep working. The eye group keeps `buddy-eye--l/--r`, so the E6 wink keyframe still works (`chrome.css:1339-1341`).

| Variant id | Look | Notes |
|---|---|---|
| `open` | current dark ellipse (rx 2.6, ry 3.2) + one highlight | default, matches `nudge` |
| `open-big` | rx 3.1, ry 3.6 + one highlight | today's `streak_risk` eyes |
| `goo` | rx 3.3, ry 3.8, two highlights (big top-right, small bottom-left) | the "goo-goo / puppy" eye |
| `goo-shine` | `goo` + a curved lower-lid tear-shine line in `--zorp-drop` | aww/teary; **not** a falling tear |
| `happy-arc` | "^" arc (today's celebrate eye) | closed-eye happy "^^" |
| `smile-arc` | "‿" downward arc | content, closed-eye smile |
| `laugh` | ">" / "<" squeezed chevrons (the right eye is mirrored) | laughing |
| `wink-line` | short flat line with a slight curve | one side of a wink |
| `half` | ellipse with its top third cut by a lid line | sleepy, smug |
| `closed` | gentle "‿" with lashes | sleep |
| `wide` | rx 2.2, ry 2.8 dark + a white ring stroke around it | surprise, wow (smaller pupil = startled) |
| `squint` | flattened ellipse (ry 1.6) under a straight lid line | thinking, determined |
| `sparkle` | `open-big` with a 4-point star highlight | proud, excited |
| `heart` | small heart shape in ink with a highlight | loves learning (lesson complete) |
| `spiral` | small spiral stroke | dizzy "oops" (Zorp's own slapstick only) |
| `look-up` / `look-side` | `open` with pupil offset (−1.2 y / ±1.2 x) | thinking or glancing; could also be done at runtime with the `buddy-pupil` translate |
| `side` | narrower ellipse rx 2.2 for profile | side view only |

### 3.3 Brows (decision D2: recommended yes)

These are small floating strokes 5 px above each eye, with no forehead. The resting face has **no brows**, so default Zorp looks the same as today. Brows add most of the emotional range: the same eyes read as happy, worried or determined depending on the brow. They already exist informally in `qotd_nudge` (`buddy.html:103`) and `weak_topic` (`:136-137`).

| Variant | Shape | Used by |
|---|---|---|
| `none` | n/a | default |
| `soft` | gentle arcs | calm, content |
| `raised` | high arcs | surprise, curious, heads-up |
| `worried` | inner ends up, the "puppy" tilt | aww, sympathy, embarrassed |
| `determined` | inner ends slightly down, **never steep** | you-got-this, fist pump. Must not read as angry. |
| `skeptical` | one raised, one flat | today's `weak_topic`, confused |
| `knit` | both slightly lowered and close together | thinking hard |

### 3.4 Mouths

The anchor is (32, 44). The existing smile, grin and cat paths become variants `smile`, `grin` and `cat`, so `data-mouth` keeps working.

| Variant | Look | Mood |
|---|---|---|
| `smile` | current soft arc | default |
| `smile-wide` | wider, deeper arc (milestone mouth `:87`) | pleased |
| `grin` | big open D, filled ink (existing `:71`) | big happy |
| `grin-tongue` | open D with a small tongue in `--zorp-rouge` | excited, laughing |
| `laugh` | wide open D, tongue, tilted up | laughing |
| `cat` | ":3" (existing `:72`) | playful, cheeky |
| `smirk` | lopsided arc, one corner up | smug-friendly, side smile |
| `tiny` | short small arc | shy, bashful |
| `o` | small circle (existing qotd `:116`) | curious, "ooh" |
| `wow` | larger oval, filled | surprised |
| `flat` | straight line (existing weak-topic `:150`) | thinking, neutral |
| `wavy` | small zigzag "~" | oops, awkward, embarrassed |
| `wobble-smile` | smile with a small wobble | touched, aww (goo-goo pairing) |
| `frown-soft` | shallow downturn (today's streak-risk mouth `:131`) | **negative**; only for the `sad` preset (see §3.7) |
| `sleepy` | small open "o", drooping | sleep |
| `blep` | closed smile + a tongue tip | playful |
| `side-smile` / `side-o` | profile variants | side view |

### 3.5 Cheeks

| Variant | Look | Mood |
|---|---|---|
| `none` | n/a | default |
| `rosy` | soft circles r 2.1 at (21.5, 41) and (42.5, 41), `--zorp-rouge` (today's celebrate) | happy rouge |
| `glow` | larger faint ellipses, opacity 0.45 | proud, love |
| `blush` | three short diagonal hatch strokes "///" per cheek in `--zorp-blush` | embarrassed or bashful (Zorp's own) |

### 3.6 Effects layer (`fx`)

There are two layers:
- **Face-attached effects** move with the face across views: `sweat` (drop at the upper-right temple), `tear-shine` (glint under the eye), `blush-steam` (three tiny puffs, bashful).
- **Ambient effects** sit on a top layer that is **never mirrored**, so "?", "!" and "z" never flip: `sparkles` (2–3 four-point stars), `stars` (today's gold milestone stars `buddy.html:88-89`), `hearts` (2 tiny hearts, love-learning), `exclaim` ("!"), `question` ("?"), `zzz`, `dizzy-orbit` (3 small stars circling the head), `notes` (music notes for dance), `bulb` (idea lightbulb for "got it"), `flame` (today's streak flame `:132-133`, kept for the heads-up preset), `thought` (today's JS-created dots `zorp-motion.js:28-33`, moved here as a normal fx part).

Full motion animates these (twinkle ≤3 Hz, drop slide, zzz float). Reduced motion shows them static. Every fx keyframe gets a reduced mirror (pinned by `test_zorp_motion_smoke.py:86-104`).

### 3.7 Expression presets (vocabulary, valence, where each is used)

Legacy names are kept exactly. Valence: **+** positive, **0** neutral, **−** negative (restricted; see §2 #6 and §4).

| Preset | eyes / brows / mouth / cheeks / fx | Val. | App moment (and forbidden uses) |
|---|---|---|---|
| `nudge` (legacy) | open / none / smile / none / none | 0 | resting default everywhere |
| `milestone` (legacy) | open(-35) / none / smile-wide / none / stars | + | milestone reward |
| `celebrate` (legacy) | happy-arc / none / smile-wide / rosy / none | + | buddy `celebrate` prompt, cheer |
| `qotd_nudge` (legacy) | open / raised(L) / o / none / none | 0 | question of the day, curious |
| `streak_risk` (legacy name) | **changes to** open-big / raised / smile / none / flame (see D4) | + | streak reminder as upbeat "heads-up". **Never a frown or sad eyes.** |
| `weak_topic` (legacy) | open / skeptical / flat / none / none | 0 | buddy weak-topic prompt, think clip |
| `friend_challenge` (legacy) | wink-line(L)+open(R) / none / smirk / none / none | + | friend challenge |
| `sleep` (legacy, now drawn) | closed / none / sleepy / none / zzz | 0 | `/offline`, sleep clip |
| `soft-smile` | open / soft / smile / none | + | calm acknowledgement, "Not now" (if any reaction) |
| `grin` | open-big / none / grin / none | + | correct answer |
| `happy` (closed-eyes smile) | smile-arc / soft / smile-wide / rosy | + | lesson complete, welcome done |
| `joy` ("^^") | happy-arc / raised / grin-tongue / rosy / sparkles | + | streak, first correct |
| `laugh` | laugh / raised / laugh / rosy | + | dance clip, rare correct variant |
| `smug` (side smile) | half / skeptical / smirk / none | + | "nailed it" variant, friend challenge |
| `proud` | sparkle / soft / smile-wide / glow / sparkles | + | milestone, badge |
| `love` | heart / soft / smile-wide / glow / hearts | + | lesson complete (loves learning). No romantic contexts. |
| `wow` | wide / raised / wow / none / exclaim | + | big milestone reveal, first correct |
| `curious` | open / raised / o / none / question | 0 | tours, "what's this?" |
| `thinking` | look-up / knit / flat / none / thought | 0 | empty states, think-chin |
| `determined` | squint / determined / smile / none | + | "you've got this" (after a wrong answer), fist-pump windup |
| `confused` | look-side / skeptical / wavy / none / question | 0 | Zorp's own confusion (lore, "hmm, where did my hat go"). **Not** in reaction to pupil answers. |
| `oops` | wide / worried / wavy / none / none | 0 | the **first beat** of the wrong-answer clip (≤300 ms), then `determined` or `soft-smile` |
| `bashful` | smile-arc / worried / tiny / blush / blush-steam | + | Zorp being thanked or praised (Guide lines), end of dance trip |
| `embarrassed` | half / worried / wavy / blush / sweat | − | Zorp's **own** slapstick only (trips in dance, caught peeking). Never for a pupil's mistake. |
| `aww` (goo-goo) | goo / worried / wobble-smile / glow | + | touched or grateful: welcome finished, milestone "aww, look at you!" It has a smile, so it is not sad. |
| `aww-teary` | goo-shine / worried / wobble-smile / rosy | − | happy tears on rare big moments (100-day milestone). Restricted list. |
| `sad` (sad goo-goo eyes) | goo-shine / worried / frown-soft / none | − | **Guide lore only** (e.g. "I miss Novara sometimes…"), and the same step must resolve to a positive preset. Never in reactions, prompts, streaks or dismissals. |
| `dizzy` | spiral / none / wavy / none / dizzy-orbit | − | Zorp's own slapstick (a spin that goes too far), resolves to `laugh` |
| `sleepy` | half / none / sleepy / none | 0 | late idle (optional §6). Never used as "come back". |
| `wink` | open(L)+wink-line(R) / soft / smirk | + | Guide wink gesture, playful tips |
| `heads-up` | = new `streak_risk` art | + | reminder surfaces |

Why "sad goo-goo eyes" is split into `aww` and `sad`: David asked for "sad cute goo-goo eyes". The **cute goo-goo eyes** (`goo`, double highlights, worried brows) are the appealing part. Paired with a wobbly **smile** they read as "aww / touched", which is safe to use widely. Paired with a **frown** they are the classic "please don't leave" guilt trigger (Children's Code std 13, nudge techniques; `SECURITY_AND_GDPR.md:235`). So `sad` exists and appears in the gallery and in lore, but the context map cannot place it anywhere a pupil is making a choice.

### 3.8 Views and the 90° turn

**Views:** `front`, `three-quarter`, `side`, `back`, `back-glance`. **Facing:** `r` or `l`.

**How it works** (no 3D, no morphing):
1. **A mirror wrapper, `g.zorp-flip`,** sits inside `buddy-root`. Its transform is `scaleX(±1)` around x = 32. It handles facing left or right, so there is only one set of side art. Ambient "?", "!" and "z" live outside it and never mirror.
2. **The face slides.** Each view is a row in `VIEWS`: a per-part transform plus visibility for face plate, eyeL, eyeR, brows, mouth, cheeks, face-fx, antennae, body highlight, feet and arms. Values for facing right:
   - **¾:** plate `translate(3.5px,0) scaleX(.85)`; far eye (L) `translate(4.5px,0) scale(.82,1)`; near eye `translate(3px,0)`; mouth `translate(3.5px,0) scaleX(.85)`; far antenna `translate(4px,0)`; highlight `translate(-2px,0)`; far foot `translate(3px,-.5px)`.
   - **side:** plate `translate(8px,0) scaleX(.5)`; far eye hidden; near eye `translate(6.5px,0)` using the `side` variant; mouth swaps to `side-smile`/`side-o` at `translate(9px,0)`; both antennae shift +3/+6 px; feet overlap (+4/−2 px); far arm hidden; near arm moves to the front layer.
   - **back:** plate and face parts at opacity 0; highlight mirrored to the other side; both antennae visible.
   - **back-glance:** back plus plate `translate(-12px,0) scaleX(.35)` with one near-edge eye (an over-the-shoulder look).
   Parts are **moved and swapped, not squashed.** Scaling the whole face would pinch the eyes to slivers.
3. **Layer pairs.** SVG has no z-index; paint order is DOM order. Each arm therefore exists twice: `buddy-arm--r` behind the body (current position) and `buddy-arm--r-front` painted after the feet. The view table sets which of the pair is visible. Clips animate both members of a pair with the same keyframes, so switching layers mid-turn does not pop. The antennae stay behind the body in every view (already true: `buddy.html:41-48` comes before the body at `:50`).
4. **The pinch-turn clip (`turn`).**
   - 0–15%: anticipation dip (`root` scale 1.04,0.96).
   - 15–45%: `zorp-flip` `scaleX(1 → 0.15)` with the face parts easing toward the new side.
   - 50%: the runtime commits the new `VIEWS` row and, if facing changes, flips the sign.
   - 55–100%: `scaleX(0.15 → 1.04 → 1)` (overshoot).
   - Antennae lag by about 60 ms and overshoot 6°. The face-fx layer follows the face. Total about 300 ms.
   - Reduced motion: instant commit, and only if needed. Off: stays front.
5. **Resting state vs clips.**
   - The current view and pose are the **resting state**, written to inline `style.transform` on each part through `Animation.commitStyles()`. CSP allows inline style (`app.py:1131`).
   - One-shot clips run with WAAPI `composite: 'add'`, on top of the resting state, so a wave in side view waves from the side.
   - Feature-detect `composite`. Without it, clips replace the resting state as they do today, and the only cost is a snap back to front view.

### 3.9 Pose vocabulary

Poses are rows in `POSES`: a transform per part (root, head, armL/R with an arm-shape variant, footL/R, flip), plus an optional default view and preset.

| Pose | Key shape | Arm shape |
|---|---|---|
| `stand` | today's resting silhouette | `rest` |
| `wave` | R arm up, forearm oscillates (clip) | `straight` |
| `point` (left/right/down) | arm extended toward the target; head follows | `straight` |
| `fist-up` | R arm straight up (−165°), L arm tucked, body leans 4° toward the raised side | R `fist`, L `rest` |
| `victory` | both arms up in a V (±140°) | `fist` ×2 |
| `flex` | R arm bent, fist above shoulder, chest out (root scaleY 1.03) | R `bent-fist` |
| `think-chin` | R forearm to the chin, head tilt −6°, eyes `look-up` | R `bent` |
| `shrug` | both arms out low (±60°), head tilt, root scaleY 0.96 | `straight` |
| `bow` | side view, root rotate 18° forward about the feet, arms down | `rest` |
| `peek` | today's clip, now also a held pose (root offset) | `rest` |
| `crouch` | anticipation: root scale(1.08,0.9), arms back | `rest` |
| `dance-a` / `dance-b` | alternating: one foot lifted −3 px, body tilt ±6°, opposite arm up | `straight` |
| `sit` | root translateY 3, feet forward (side view looks best), body squash 0.95 | `rest` |
| `float` | feet dangle (rotate ±8°), shadow 0.7, root −6 px | `rest` |
| `sleep` | head droop 12° (today's clip), body low | `rest` |

**Arm shapes** are new parts, each drawn from the shoulder at (0,0), so a shape swap never moves the pivot:
- `rest`: today's curve (`buddy.html:34`).
- `straight`: a 9 px line plus a hand nub (r 1.9).
- `fist`: `straight` with a nub of r 2.4.
- `bent`: an elbow polyline with a nub.
- `bent-fist`: `bent` with the bigger nub.

The nubs use `--zorp-limb`. They are the "fist" in "fist in the air".

**Pivot fix.** Today the arm pivot comes from the bbox (`motion.css:13-14`, `transform-box: fill-box`). New structure: `<g transform="translate(15.6 40)"><g class="buddy-arm buddy-arm--l">[part]</g></g>` with `transform-box: view-box; transform-origin: 0 0`. That is the SVG-native pivot at the translated local origin. The shoulder point is exactly where the current `fill-box 100% 0%` puts it, so all existing arm clip angles look the same.

### 3.10 Animation principles adopted (and written into the runtime as helpers)

- **Anticipation.** Every jump starts from `crouch` (80–120 ms). Every turn starts with a dip.
- **Squash and stretch, keeping volume.** sx × sy ≈ 1. Maximum 12% deformation at 56 px and 16% at hero sizes (`STRETCH_MAX` in the rig table). Stretch on take-off (0.94, 1.08), squash on landing (1.1, 0.9), settle with overshoot.
- **Slow in, slow out.** A named easing table replaces ad-hoc strings:
  - `EASE.out = cubic-bezier(.2,.8,.2,1)`
  - `EASE.in = cubic-bezier(.6,0,.9,.4)`
  - `EASE.overshoot = cubic-bezier(.34,1.56,.64,1)`
  - `EASE.anticipate = cubic-bezier(.36,0,.66,-.56)`
- **Follow-through and overlap.** Antennae lag the root by 60–100 ms and overshoot. The head lags the body by about 40 ms. Arms settle one beat after landing.
- **Holds.** A key pose holds for at least 250 ms so it reads at 56 px. The fist-pump apex holds for 180 ms.
- **Arcs.** Jumps pair translateY with a tiny translateX (±1 px) and rotation so they don't move in a straight line.
- **Silhouette test.** Every pose must read as a filled black silhouette at 56 px. The gallery has a "silhouette" toggle: `filter: brightness(0)` on the demo only.
- **Less is more.** At most one fx family per beat and at most one clip at a time. Idle micro-actions no more than once every 6 s.

### 3.11 Signature clips (new)

| Clip | Beats (pose + preset) | Duration | Reduced |
|---|---|---|---|
| `fist-pump` | crouch+determined (100) → fist-up jump −10 px + joy + sparkles (260, hold 180) → land squash (120) → stand+grin (200) | ≈860 ms | preset `joy` + static sparkles + colour pulse |
| `victory` | crouch → victory jump −12 + wow→joy + stars → land → stand+happy | ≈950 ms | `joy` + pulse |
| `flex` | both bent arms rise + proud + sparkles → double bicep pump with a chest puff (root scale) + grin → stand + happy | ≈1,120 ms (was ≈800) | `proud` |
| `shrug` | both palms lift out and up + curious (brows up, question mark) → drop → lift again, head tilted → stand + soft-smile | ≈1,050 ms (was ≈700) | `soft-smile` |
| `bow` | turn side → bow + bashful → stand, turn front | ≈1,100 ms | `bashful` |
| `think-chin` | think-chin + thinking (+thought fx) hold → stand | ≈1,000 ms | `thinking` |
| `dance` | alternating steps with a bounce (dance-a/b ×2), a two-arm hop (dance-up), two more steps, laugh + notes → stand + happy; optional "trip" variant: embarrassed → laugh → stand | ≈1,820 ms (was ≈1,400) | `laugh` |
| `turn` | see §3.8 | ≈300 ms | instant or none |
| `side-point` | turn side → point + curious → turn front | ≈1,100 ms | `curious` (view swap allowed) |
| `float` | float bob loop ×2 + happy | ≈1,200 ms | `happy` |
| `oops-encourage` (wrong) | oops (250) → small hop back + determined (350) → soft-smile, plus thought fx | ≈900 ms | `determined`, no thought bubble (as today, `zorp-motion.js:574`) |

All existing clips (`cheer`, `wobble`, `think`, `wave`, `point`, `hop`, `peek`, `sleep`, `blink`, `idle`, `nod/wink/tap/shake`) keep their names. Phase 4 may re-author `cheer` and `hop` onto the beat engine, but their names, durations (±100 ms) and reduced behaviour stay.

---

## 4. Architecture

### 4.1 Rig v2 (`templates/partials/buddy.html`)

```
svg.buddy-mascot  viewBox 0 0 64 64  (open tag byte-identical for the default render, test_zorp_motion_smoke.py:268-290)
└ g.buddy-root                          squash/stretch/jump; CSS idle breathe (unchanged)
  ├ g.buddy-shadow
  ├ g.zorp-flip                          NEW facing mirror + turn pinch (origin x=32)
  │  ├ g[translate(15.6 40)] > g.buddy-arm--l      back-layer arm (pivot group) > [arm part]
  │  ├ g[translate(48.4 40)] > g.buddy-arm--r
  │  ├ g.buddy-head                      nod/shake/tilt (unchanged)
  │  │  ├ g.buddy-antenna--l/--r
  │  │  ├ g.buddy-body (+ g.zorp-highlight)
  │  │  ├ g.zorp-face                    NEW (replaces the 7 .buddy-face groups)
  │  │  │  ├ ellipse.zorp-plate
  │  │  │  ├ g.zorp-slot--cheeks
  │  │  │  ├ g[translate(26.2 35.2)] > g.buddy-eye.buddy-eye--l > g.buddy-pupil > [eye part]
  │  │  │  ├ g[translate(37.8 35.2)] > g.buddy-eye.buddy-eye--r > g.buddy-pupil > [eye part]
  │  │  │  ├ g.zorp-slot--brows  (l, r)
  │  │  │  ├ g.zorp-slot--mouth > [mouth part]
  │  │  │  └ g.zorp-slot--fx-face
  │  │  └ hat overlay (unchanged position: last in head)
  │  ├ g.buddy-foot--l / --r (+ shoes)
  │  └ g.buddy-arm--l-front / --r-front  NEW front layer, hidden in front view
  └ g.zorp-slot--fx                      NEW ambient fx, outside flip (never mirrored)
```

Order invariants that `test_rig_markup` (`test_zorp_motion_smoke.py:119-133`) relies on still hold: root < arm < head < foot, body inside head, feet after the head closes. Its `buddy-pupil` count (`:122`, currently 11) becomes 2 in the default render and is updated deliberately. The hat stays the last thing in the head, so `test_overlay_rig_wiring` (`:293-300`) holds. `test_live_overlay_matches_kit` (`test_zorp_kit_smoke.py:230-264`) anchors on `buddy-face--friend-challenge` and is re-anchored to `zorp-face`.

**Macro signature:** `buddy_mascot(look=none, face='nudge', pose=none, view=none)`.
- `face` is a preset name (legacy names included). Unknown values fall back to `nudge`, the same fail-closed style as `resolve_pose` (`zorp_kit.py:50-55`).
- `pose` and `view` render the resting state as inline `style="transform:…"` from the same tables JS uses.
- The macro also writes `data-expr="<preset>"` on the `<svg>` for debugging and CSS fx hooks. The host's `data-face` stays where templates put it, because `test_svg_kit_smoke.py:212-218` pins `data-face="sleep"` on `/offline`.

**Call sites** that must pass `face=`, because the server now draws only one face: `base.html:289` (from `buddy_prompt.type` through `zorp_rig.face_for_prompt`), `offline.html:16` (`sleep`), `styleguide.html:122` (the faces grid), and `welcome.html:25`. Sites that use the default `nudge` need no change.

### 4.2 How parts are swapped (decision D1: recommended option A)

**A. Parts library plus clone-into-slot (recommended).**
- The server draws only the current parts in each instance. That drops about 5.4 KB of hidden faces per instance.
- `templates/partials/zorp_library.html` renders every part variant once per page inside an inert HTML `<template id="pb-zorp-parts">` (`<svg><g data-part="eyes:goo">…</g>…</svg>`), next to `<script type="application/json" id="pb-zorp-rig">`. Both are included under the **same guard as `zorp-motion.js`** (`base.html:57`: `current_user.is_authenticated or guide_preview_mode or zorp_motion_demo`). Anonymous pages have no runtime, so they get server-rendered faces only.
- `setExpression` diffs channels and, for each changed slot, calls `replaceChildren(template.content.querySelector('[data-part="…"]').cloneNode(true))`. A `<template>` is not a script, so there is no CSP issue.
- Cloned nodes are real DOM, so WAAPI and CSS fx animations work on them. They would not work inside `<use>` shadow trees.

**B. `<use href>` sprite.** Smallest markup. But parts inside the shadow tree can't be animated individually, and styling cloned content varies by browser.

**C. Everything inline per instance.** Simplest, but about 20–25 KB per instance and ×3 per page. It breaks the budget and the node count on Chromebooks.

**If the per-page library ever becomes a problem:** move it to a cached, versioned route (e.g. `/zorp/parts.svg?v=N`, rendered from the same macros and fetched lazily by the runtime on the first swap). That is recorded as an §6 option, not built now.

### 4.3 Data (`models/zorp_rig.py`) and the JSON island

```python
CHANNELS = {'eyes': (...), 'brows': (...), 'mouth': (...), 'cheeks': (...), 'fx': (...), 'arm': (...)}
PRESETS  = {'nudge': {'eyes': 'open', 'brows': 'none', 'mouth': 'smile', 'cheeks': 'none', 'fx': 'none'}, ...}
LEGACY_FACES = ('nudge','milestone','celebrate','qotd_nudge','streak_risk','weak_topic','friend_challenge','sleep')
VALENCE  = {'sad': 'negative', 'aww': 'positive', ...}          # every preset classified
VIEWS    = {'front': {...}, 'three-quarter': {...}, 'side': {...}, 'back': {...}, 'back-glance': {...}}
POSES    = {'stand': {...}, 'fist-up': {...}, ...}
CONTEXT_MAP = {'react.correct': ('grin','joy','happy','smug'), 'react.wrong': ('oops','determined','soft-smile'),
               'prompt.streak_risk': ('heads-up',), 'guide.lore': (... 'sad' allowed ...), ...}
NEGATIVE_ALLOWED = {'guide.lore', 'clip.dance.trip', 'clip.dizzy', 'styleguide'}
BANNED_CONTEXTS_FOR_NEGATIVE = {'prompt.*', 'react.*', 'dismiss', 'idle', 'autoplay.*', 'notification'}
def resolve_preset(name) -> str        # unknown → 'nudge'
def face_for_prompt(buddy_type) -> str # models/buddy.py types → preset
def rig_json() -> str                  # compact json.dumps(separators=(',',':')) for the island
def validate()                         # used by the smoke: every preset part exists in zorp_parts.html, etc.
```

JS reads the island once, lazily on the first `bind()`. If the island is missing (e.g. a page that loaded the runtime without the include), the runtime falls back to a built-in table of the 8 legacy presets, so faces never break.

### 4.4 Runtime additions (`static/js/zorp-motion.js`; additive)

```js
pbZorp.setExpression(nameOrChannels, opts)   // preset name or {eyes, brows, mouth, cheeks, fx}; returns bool
pbZorp.setFace(name, opts)                   // unchanged signature → setExpression(legacy preset); FACES check widened to PRESETS
pbZorp.hasExpression(name)                   // lets study-buddy.js / guide.js drop their private allowlists
pbZorp.pose(name, opts)                      // animate to a resting pose (commitStyles); reduced/off: no-op or instant per §2 #5
pbZorp.turn(view, facing, opts)              // pinch-turn; reduced: instant only if opts.required
pbZorp.play(name, opts)                      // unchanged; new clip names; opts.speed (dev slow-mo, default 1)
pbZorp.expressions / .poses / .clips         // name lists for the gallery
```

- **Beat engine.** A clip is either a legacy `tracks()` function or a `beats` array: `[{pose, expr, fx, view, ms, ease, hold}]`. `compileBeats()` turns pose-to-pose into **one keyframe list per part** with computed offsets, so each part still gets exactly one `el.animate()` and `stop()`/`cancel()` work as today (`zorp-motion.js:137-156`). Expression, fx and view changes at beat boundaries are `setTimeout`s guarded by `inst.seq`, the same pattern as `tempFace` (`:120-135`), and are restored by `stop()`.
- **Blink and pupils.** `visiblePupils` (`:106-109`) becomes `svg.querySelectorAll('.zorp-face .buddy-pupil')`. Parts without pupils (arcs, closed) just don't blink.
- **Idle life (Phase 7, built).** Occasional glance (pupil translate), antenna twitch, and a rare ¾ look-around. Only when idle, visible (`rendered()`) and at `full` motion. Pause on `visibilitychange` and when off-screen (IntersectionObserver). See the Phase 7 build notes for the exact rules.
- **Thought bubble.** It becomes the `thought` fx part. `showThought` (`:171-208`) keeps its name and behaviour, and the `buddy-thought` class stays out of `motion.css` (pinned at `test_zorp_motion_smoke.py:390-398`).

### 4.5 CSS vs JS responsibilities

- **CSS (`motion.css`):** pivots (`transform-box`/`transform-origin`) for new groups, the colour custom properties (`--zorp-rouge/--zorp-blush/--zorp-drop`), fx keyframes (twinkle, drop slide, zzz float, heart pop) with reduced and `data-motion` mirrors (`motion.css:36-53` pattern), and the gallery-only silhouette toggle. No per-preset or per-pose selectors (these would grow CSS with every expression).
- **JS:** everything that chooses: expressions, poses, views, clips, timing.
- **`chrome.css`:** loses the 8 face show-rules (`:767-777`). Keeps the E6 gesture keyframes (`:1338-1380`, pinned by the guide smoke) and the sizes.

### 4.6 One vocabulary for every consumer

| Consumer | Change |
|---|---|
| Corner buddy (`study-buddy.js:44-76`) | `resolveFace` → `pbZorp.hasExpression`. Keeps `FACE_OK` only as the no-runtime fallback. Server passes `face=` so first paint is right. |
| Guide (`guide.js:310-323`, `guide-catalog.js`) | Allowlist → `pbZorp.hasExpression`. The catalog may use any preset in `CONTEXT_MAP['guide.*']`. `ZORP_GESTURES` (`:36`) gains the new clip names (additive; `test_guide_smoke.py:151-155` only requires a superset). |
| Answers (`celebrate.js:19-30`) | **No change.** It keeps calling `react(kind)`. The mapping lives in the runtime's react tables (`zorp-motion.js:13-23`), which read `CONTEXT_MAP`. |
| Welcome (`welcome.js:39-55`) | hello: turn-in from side + wave; level: side-point down; topic: think-chin; card tap: `fist-pump` instead of `cheer` (`:77`). |
| Empty states / peek (`zorp-triggers.js`) | `data-zorp-autoplay` values may use new clips (think-chin, shrug). Decorative exclusion unchanged (`zorp-motion.js:622-624`). |
| Offline / PWA banner | Server-rendered presets (`sleep`, `nudge` → `wave` pose still). No runtime. |
| Static kit (`zorp_kit.html`) | Phase 6: faces drawn from `zorp_parts.html` macros inside `translate(8 8)`. Tokens and pixels unchanged. New `zorp_rig.still(pose, preset, size)` helper for future stills. |

### 4.7 Files touched overall (so cache bumps are predictable)

- **New:** `models/zorp_rig.py`, `templates/partials/zorp_parts.html`, `templates/partials/zorp_library.html`, `scripts/test_zorp_expression_smoke.py`, `scripts/zorp_gallery_snapshot.py` (dev tool).
- **Changed:** `templates/partials/buddy.html`, `templates/base.html`, `templates/offline.html`, `templates/welcome.html`, `templates/styleguide.html`, `templates/guide_preview.html`, `templates/partials/zorp_kit.html` (Phase 6), `static/js/zorp-motion.js`, `study-buddy.js`, `guide.js`, `guide-catalog.js`, `welcome.js`, `styleguide.js`, `guide-preview.js`, `static/css/motion.css`, `static/css/chrome.css`, `static/js/sw.js`, the smokes listed per phase, `docs/AI_HANDOFF.md`, `docs/DPIA.md`, this file, and `.gitignore` (snapshot output folder).

---

## 5. Safeguarding, accessibility and privacy checklist (every phase)

**Children's Code std 13 (nudge techniques).**
- `SECURITY_AND_GDPR.md:235` requires "no streak-loss shaming copy" and documenting buddy nudges against std 13. §6.1 Q4 (`:351`) requires revisiting the DPIA when a feature "profile[s], rank[s], or nudge[s]".
- Expressions reacting to pupil behaviour are nudge-adjacent, so Phase 0 records the gate answers and Phase 5 adds a dated `docs/DPIA.md` review-log row, in the style of the 2026-09-27 entry at `DPIA.md:110` ("fewer, not more, prompts").
- Rule: **an expression never asks for anything.** The mascot's face never changes in response to a pupil hesitating, dismissing, leaving or being away.

**No guilt faces.**
- `negative` presets are banned from `prompt.*`, `react.*`, `dismiss`, `idle`, `autoplay.*` and notifications.
- `streak_risk` moves from frown to upbeat `heads-up` (D4). The streak copy at `models/buddy.py:369` is unchanged by this epic.
- `test_zorp_expression_smoke.py::test_valence_context_rules` enforces this from `CONTEXT_MAP`. It also greps `celebrate.js`, `study-buddy.js`, `zorp-triggers.js` and all templates for negative preset names used as literals.

**Wrong answers are met with sympathy, not disappointment.** E7 §2 #5 stands: no head-shake. The clip is `oops` (≤300 ms, neutral) → `determined` or `soft-smile`, plus the thought bubble. No blush, no sweat, no sad eyes on a pupil's mistake. `test_react_wrong_resolves_positive` checks that the last beat of every react clip is positive or neutral.

**Embarrassment belongs to Zorp.** `embarrassed`, `bashful`, `dizzy` and `confused` appear only in Zorp's own slapstick or lore contexts, and when he is thanked.

**Emotional dependency.**
- No copy or animation implies Zorp is lonely, hurt or waiting for the pupil.
- `sad` appears only in Guide lore steps listed in `NEGATIVE_ALLOWED` and must resolve positively in the same step. The smoke checks each `guide-catalog.js` step with a negative `face` against the allowlist.

**Accessibility.**
- All mascots stay `aria-hidden` (pinned at `test_zorp_motion_smoke.py:131`). An expression never carries meaning that isn't also in text.
- No flashing above 3 Hz; sparkle twinkle ≤ 3 Hz, WCAG 2.3.1.
- No full-mascot flashes. FX stay within about 15% of the mascot box.
- `prefers-reduced-motion` and `data-motion` follow the §2 #5 matrix for every clip, pose, turn and fx.
- The corner face stays click-through (`chrome.css:750-752`).

**Privacy.**
- No new stored fields, no analytics, no processors.
- Nothing becomes more visible to others (S0.3, `SECURITY_AND_GDPR.md:129`).
- `public_profile.html` badges (kit stills) stay decorative.

**Security and CSP.**
- No inline scripts (`test_csp_smoke.py` scans every template). Only the JSON island is used.
- The parts library is a `<template>`. No `innerHTML` built from data; clone only.
- No CDN or animation library (`test_guide_smoke.py` bans lottie/jsdelivr; `test_zorp_motion_smoke.py:53`).

---

## 6. Phases

Every phase:
- is one commit, only when David explicitly asks;
- ends with `python scripts/run_smoke_tests.py` green;
- bumps `?v=` for every changed static file in `base.html` (or its template) and updates the pins that reference it;
- bumps `CACHE_VERSION` in `static/js/sw.js` by one, and updates `test_pwa_smoke.py:47` in the same commit (`test_welcome_smoke.py:151-155` cross-checks it);
- updates the §2.1 ledger with measured bytes;
- adds a line to `docs/AI_HANDOFF.md` §1/§9;
- produces a contact sheet (§6.9).

The `?v=` numbers below assume nothing else lands in between. Always bump from whatever the current number is. Estimates are agent time on the laptop.

### Phase 0: Spec freeze, feature gate, gallery skeleton, baseline shots (≈1 h)

- David confirms §2 and decisions D1–D5 (§7). Run `python scripts/ops_cadence.py feature-gate` and record the answers here. Expected: Q1 no, Q2 no, Q3 no, Q4 yes (reaction expressions), which triggers the std 13 note. Recorded in §7.1.
- `scripts/test_zorp_expression_smoke.py` skeleton:
  - ledger constants (§2.1) at their baseline values;
  - a `test_no_animation_libraries` re-check;
  - `test_instance_bytes_measured`, which prints the current default and full-look instance sizes and element count (non-failing in Phase 0).
- `scripts/zorp_gallery_snapshot.py` (dev tool, not matched by `run_smoke_tests.py`'s `test_*_smoke.py` glob):
  - Starts the app with `PB_TESTING=1` on a random localhost port (a `--serve` subprocess run by `--server-python`; see the script docstring) and opens `/styleguide#zorp-gallery` in headless Chromium.
  - Writes PNG sheets for faces, looks, clips filmstrips, light/dark, and 56/128 px. Filmstrips/looks from Phase 1.
  - Filmstrips pause every animation via `document.getAnimations()` and step `currentTime` through 0/25/50/75/100%.
  - Also captures the reduced-motion variant (`page.emulate_media(reduced_motion='reduce')`).
  - Output goes to `data/zorp_gallery/<label>/`; add `data/zorp_gallery/` to `.gitignore`.
  - Exits 0 with a message if Playwright or Pillow is missing. Neither is in `requirements.txt`, and they must not be added.
- `/styleguide` gets a `#zorp-gallery` section and a pill link next to "Zorp motion" (`styleguide.html:24`). At first it only shows today's 7 faces at 56 and 128 px. No static file changes.
- Run the snapshot tool with `--label baseline`. These are the "before" images for the Phase 1 parity check.
- **Cache/pins:** none (templates and scripts only).
- **Budget:** none.
- **Preview:** David opens `baseline/faces.png` on his phone.
- **Done when:** the gate is recorded, the baseline sheets exist, and the smokes are green.

### Phase 1: Expression engine, parts library, legacy parity, first 10 new faces (≈4–5 h). The biggest visible win.

**Files:**
- `models/zorp_rig.py` (channels, presets for all 8 legacy names plus `soft-smile`, `grin`, `happy`, `joy`, `laugh`, `smug`, `wow`, `aww`, `bashful`, `determined`; `face_for_prompt`; `rig_json`; `validate`).
- `templates/partials/zorp_parts.html` (eyes: open, open-big, goo, happy-arc, smile-arc, laugh, wink-line, wide, closed; brows: none, soft, raised, worried, determined, skeptical; mouths: smile, smile-wide, grin, grin-tongue, laugh, cat, smirk, tiny, o, wow, flat, wavy, wobble-smile, sleepy; cheeks: none, rosy, blush; fx: none, stars, flame, zzz, sparkles).
- `templates/partials/zorp_library.html`.
- `buddy.html`: replace the 7 face groups with the `zorp-face` slots; add `face=`; keep arms, feet and head as they are. Views, flip and front arms come in Phase 3.
- `base.html`: include the library and island under the `:57` guard; pass `face=` at `:289`.
- `offline.html`, `welcome.html`, `styleguide.html` (call sites).
- `zorp-motion.js`: `setExpression`, `hasExpression`, `expressions`; `setFace` → presets; `visiblePupils`; `sleep` clip uses the real preset.
- `study-buddy.js`, `guide.js` (allowlists → `hasExpression`, with local fallback).
- `motion.css` (colour properties; `.zorp-face` pivots; `zzz`/`sparkles` keyframes + reduced mirrors).
- `chrome.css` (delete `:767-777`).
- `styleguide.js` (expression picker: tap a preset, or pick channels from dropdowns; motion-level simulator buttons that set `html[data-motion]` on the dev page only; `speed` 0.25× toggle).

**Legacy parity:** the 7 legacy faces must look the same. Offsets like milestone's y 35 vs 35.2 are allowed dedicated part variants. The snapshot tool's `--compare baseline` does a Pillow pixel diff per face at 128 px, with a tolerance of ≤0.5% of pixels differing (anti-aliasing). `streak_risk` is exempt (D4 accepted, §7.1) and is shown side by side.

**Tests:**
- New in `test_zorp_expression_smoke.py`: `test_presets_complete` (every legacy name exists; every part referenced by a preset exists in `zorp_parts.html`; `validate()` passes), `test_default_render_budget` (≤4,500 B, ≤70 elements), `test_full_look_budget` (≤5,800 B), `test_library_and_island_budget` (≤16,000 / ≤6,000), `test_page_mascot_budget` (logged-in `/`: ≤36,000 B, ≤6,000 B gzip), `test_unknown_face_fails_closed`, `test_offline_sleep_draws_eyes` (the closed-eye part is present), `test_valence_classified` (every preset has a valence), `test_no_negative_in_prompt_faces` (first slice of the §5 rules), `test_runtime_js_budget` (≤48,000).
- Changed: `test_zorp_motion_smoke.py` `API_NAMES` gains `setExpression`/`hasExpression`; the pupil count at `:122` changes 11 → 2 with a comment; `motion.css` cap 8,000 → 12,000 at `:33`.
- Changed: `test_zorp_kit_smoke.py::test_live_mascot_unchanged` (`:92-117`): the face-name regex becomes `zorp_rig.LEGACY_FACES` order, and the separation asserts are kept. `::test_live_overlay_matches_kit` (`:230-264`) re-anchors to `zorp-face`.
- `test_buddy_smoke.py:119-120`, `:388` pins. `test_buddy_gate_smoke.py`: extend `scripts/buddy_gate_harness.js` stubs if `study-buddy.js` now calls `pbZorp.hasExpression`. `test_u8_a11y_smoke.py` budgets.

**Cache/pins:** `zorp-motion.js` v4→5, `motion.css` v3→4, `chrome.css` v44→45, `study-buddy.js` v25→26, `guide.js` v14→15, `styleguide.js` v4→5, `sw.js` pb-v93→pb-v94.

**Budget:** raise CSS to 246,000 / 216,000 with a dated entry that records measured totals. Record motion.css bytes, instance bytes, library bytes and page bytes in the ledger.

**Preview:**
- `data/zorp_gallery/phase1/faces-parity.png` (before/after grid) and `expressions.png` (all presets, 56 + 128 px, light + dark).
- On the laptop: `/styleguide#zorp-gallery`.
- On the phone: the PNGs, or the LAN option in §6.9.

**Done when:** legacy faces match the baseline, 10+ new expressions render at 56 px, `/offline` shows a real sleeping face, and the budget constants are measured and green.

**Phase 1 build notes (2026-09-29): deviations and choices, for the reviewer.**
- **Ambient fx only.** All Phase 1 fx (`stars`, `flame`, `zzz`, `sparkles`) sit in one ambient slot (`g.zorp-slot--fx`, last child of `buddy-root`, after the feet). The face-attached fx slot arrives with the Phase 2 fx that need it. The legacy stars and flame used to sit inside the head group, so they no longer tilt with a nod or shake; they are still moved by the root.
- **`data-expr` only off the default.** The macro writes `data-expr="<preset>"` for every face except `nudge`, because the default `<svg>` open tag must stay byte-identical (`test_default_render_has_no_look`). The runtime reads it as "what the server drew" when it binds and keeps it in step afterwards.
- **Look mouth.** The automatic look's `grin`/`cat` mouth replaces the mouth of the `nudge` face only, chosen server-side (`zorp_rig.parts_for`). The old `data-mouth` CSS rules are deleted; `data-mouth` stays on the `<svg>` and the runtime applies it whenever it draws `nudge`.
- **Extra part variants for exact parity.** Offsets from the seven drawings became dedicated variants: eyes `open-lift`, `open-off`, `curious`/`curious-r`, `low`/`low-r`; mouths `smile-w` (friend challenge) and `smile-big` (celebrate); brows `raised-l` (qotd). The plan's `smile-wide` for celebrate became `smile-big` for parity; `happy` uses `smile-wide`. `half` (eyes) was pulled forward from Phase 2 because `smug` needs it.
- **Presets pulled forward.** `heads-up` exists now, with the same art as `streak_risk` (D4). `wow`, `aww` and `bashful` ship without their Phase 2 fx and cheeks (`exclaim`, `glow`, `blush-steam`); `aww` uses `rosy` cheeks and `determined` uses `open` eyes (the `squint` part is Phase 2).
- **Right-eye siblings.** A variant named `x-r` is the right-eye twin of `x` (for `laugh`, `closed` and the asymmetric legacy eyes). Presets give one eye id and the right eye is derived.
- **Ink classes.** `.zk` (ink stroke, round caps) and `.zf` (ink fill) live in `motion.css` so the library stays small (6.9 KB against a 16 KB cap). The white highlights and the gold/streak fx keep explicit attributes.
- **Instant swaps.** Phase 1 swaps parts instantly; the 80 ms squeeze is Phase 2 (§6). `pivots` for `.zorp-face` are in `motion.css` ready for it.
- **`opts.speed`.** `play()` accepts a dev-only `speed` below 1 (the styleguide 0.25x toggle). Nothing in the app passes it.
- **`channelsOf(name)`.** Small extra API used by the styleguide picker to sync its menus.
- **Parity numbers.** The snapshot tool's `--compare` now searches small pixel shifts, because gallery cells move by a few pixels when the row has more cells. At 128 px all six non-exempt legacy faces differ by 0.00%. At 56 px five are 0.00% and `friend_challenge` is 1.96% (caption wrapping only; the mascot area is identical).
- **Preview files.** `data/zorp_gallery/phase1/`: `faces-parity.png`, `expressions.png`, `faces.png`, `faces-reduced.png`.
- **Review fixes (2026-09-29).** `setExpression({…})` is now all-or-nothing: any given channel whose id has no part (or no channel given at all) returns `false` and changes nothing. The `blush` cheek part no longer carries `.zk`, whose CSS stroke was overriding its blush colour (it painted ink); the smoke now rejects colour attributes on `.zk`/`.zf` elements. The styleguide `#sg-buddy-react` demo passes `face='celebrate'` to match its host. Ledger numbers above re-measured after these fixes.

### Phase 2: Full expression vocabulary, FX layer, eye life (≈3–4 h)

- Remaining parts and presets from §3.2–§3.7: `goo-shine`, `half`, `squint`, `sparkle`, `heart`, `spiral`, `look-up/side`, `knit` brows, `glow` cheeks, mouths `blep`, `frown-soft`; fx `sweat`, `tear-shine`, `blush-steam`, `hearts`, `exclaim`, `question`, `dizzy-orbit`, `notes`, `bulb`, `thought`.
- Presets: `happy`, `proud`, `love`, `curious`, `thinking`, `confused`, `oops`, `embarrassed`, `aww-teary`, `sad`, `dizzy`, `sleepy`, `wink`, `heads-up`.
- **Animated swaps:** eye swaps squeeze through (scaleY 1 → 0.2 → 1, 80 ms total). Mouth swaps pop (scale 0.9 → 1, 90 ms). Blush fades in at opacity (120 ms). Sweat drop slides 2 px. Tear-shine twinkles once. Reduced and off: instant (per §2 #5).
- Thought bubble becomes the `thought` fx (JS-created node retired; `showThought` keeps its name).
- **Files:** `zorp_parts.html`, `zorp_rig.py`, `zorp-motion.js`, `motion.css` (fx keyframes + mirrors), `styleguide.html`/`styleguide.js` (channel matrix view: eyes × mouths grid for quick review).
- **Tests:**
  - `test_fx_keyframes_have_reduced_mirrors` (reuses the `test_zorp_motion_smoke.py:86-104` approach).
  - `test_twinkle_rate` (every fx keyframe with opacity toggles has `duration / toggles ≥ 333 ms`).
  - `test_negative_presets_restricted` (full §5 rules, including the guide-catalog allowlist).
  - `test_blush_never_on_react` (no `blush`/`sweat` in any `react.*` context).
  - Budgets re-measured.
- **Cache/pins:** `zorp-motion.js` v5→6, `motion.css` v4→5, `styleguide.js` v5→6, `sw.js` →pb-v95.
- **Budget:** library likely ~12–14 KB (must be ≤16,000). motion.css ≤12,000. Record both.
- **Preview:** `phase2/expressions.png`, `phase2/matrix.png`, `phase2/fx-filmstrips.png` (full vs reduced side by side).
- **Done when:** every §3.7 preset is in the gallery at 56 px, fx behave per the matrix, and the valence tests pass.

**Phase 2 build notes (2026-09-29): deviations and choices, for the reviewer.**
- **Vocabulary.** Eyes `goo-shine`, `squint`, `sparkle`, `heart`, `spiral`, `look-up`, `look-side`; brows `knit`; cheeks `glow`; mouths `blep`, `frown-soft`; fx `sweat`, `tear-shine`, `blush-steam`, `hearts`, `exclaim`, `question`, `dizzy-orbit`, `notes`, `bulb`, `thought`. New presets `proud`, `love`, `curious`, `thinking`, `confused`, `oops`, `embarrassed`, `aww-teary`, `sad`, `dizzy`, `sleepy`, `wink` (30 presets in all, valence classified per §3.7: negative are `embarrassed`, `aww-teary`, `sad`, `dizzy`). `wow`, `aww`, `bashful`, `determined` gained their planned fx, cheeks and squint eyes. `notes` and `bulb` have art but no preset uses them yet (Phase 4 clips). `look-side`/`look-up` are parts, not runtime pupil offsets; the 90-degree side views stay Phase 3.
- **`sad` is cute, and boxed in.** Sad goo-goo eyes with a lower-lid line, worried brows, `frown-soft` mouth and two small tear-shine drops. It appears only in `CONTEXT_MAP['guide.lore']` (and the styleguide list). `aww-teary` only in `guide.reward.big`, `embarrassed` in `clip.dance.trip`, `dizzy` in `clip.dizzy`. `GUIDE_LORE_STEPS` is empty until Phase 5 writes lore copy. The plan's table gave `sad` no fx; it has `tear-shine` (David's "sad cute goo-goo eyes").
- **Face-attached fx.** `zorp-slot--fx-face` is inside `g.zorp-face` (so inside the head); `zorp_rig.FX_FACE` (`sweat`, `tear-shine`, `blush-steam`) picks it and is shipped in the island as `ff`. The runtime keeps one `fx` channel and routes it to one slot, clearing the other. Ambient fx stay outside the head.
- **Animated swaps.** Eye squeeze 80 ms, mouth pop 90 ms, blush and any cheek fade 120 ms, all WAAPI on the slot, only at `full` motion and only when the mascot is rendered; instant otherwise. Deviation: the squeeze runs on the new part (scaleY 0.2 to 1) instead of 1 to 0.2 to 1, because the DOM swap is synchronous (clips and `restoreFace` depend on that) and the plan's shape would show one full-size frame of the new eye first. Sweat slides 2 px and `?`/`!` pop once by CSS (keyframes `zorp-drop`, `zorp-pop`); tear-shine twinkles once (`zorp-twinkle` x1); hearts and blush steam and notes drift on `zorp-zzz`; dizzy stars circle on `zorp-orbit` (transform only).
- **Reduced mirrors by wildcard.** Every fx keyframe runs only under `prefers-reduced-motion: no-preference` and is switched off for `.buddy-mascot [class*="zorp-slot--fx"] *` in the reduced media block and in both `html[data-motion="reduced"]` and `"off"` mirrors. That replaced the per-class `.zorp-sp`/`.zorp-z` mirror lines.
- **`thought` is an fx part.** `showThought(inst)` draws the part into the ambient slot, animates it with WAAPI (as before, full motion only) and `clearThought` puts the current expression's fx back. The `buddy-thought` class no longer exists anywhere; `motion.css` has no thought rules; `THOUGHT_DOTS`/`createElementNS` are gone.
- **Review fixes from Phase 1.** (a) `pbZorp.valenceOf` and `allowedIn`; `study-buddy.js` refuses negative presets (island valence; its fallback table now maps names to valence); `guide.js` accepts a preset only through `allowedIn('guide' | 'guide.lore')`, and a lore step (`step.lore`) shows `step.resolve` on its last line. `CONTEXT_MAP`, `NEGATIVE_ALLOWED`, `BANNED_CONTEXTS_FOR_NEGATIVE`, `GUIDE_LORE_STEPS` are in `zorp_rig.py`; `validate()` and `test_negative_presets_restricted` enforce them (including every `guide-catalog.js` step). (b) `data-expr` is recomputed after every draw: the asked preset name when the channels match it, else the first matching preset, else `custom`. (c) `--compare` diffs only the mascot box and prints changed/total pixels per cell (below). (d) the keyframe-pairing test strips CSS comments and checks real rules. (e) `rig_json()` escapes `<`. (f) `determined` brows are a soft arch (peak 1.9 above the ends, inner end 0.5 lower) with wider `squint` eyes; `knit` is a softer arch too.
- **Contexts.** Blush and sweat never appear in `react.*` (`bashful` is not in any react context, even though §6 Phase 5 lists it for milestones; Phase 5 should use `aww` or `proud` there).
- **Matrix and gallery.** `/styleguide#zorp-gallery` (`data-gallery-phase="2"`) shows all 30 presets at 56 and 128 px plus an eyes x mouths matrix (17 x 16) built in the browser from the parts library (`MATRIX_EYES`, `MATRIX_MOUTHS` in `zorp_rig.py`). Review tool only: pairings such as `frown-soft` with any eye are not app faces.
- **Snapshot tool.** Adds `matrix.png`, `matrix-dark.png`, `fx-filmstrips.png` (0/25/50/75/100% frames beside the reduced still) and mascot boxes in `manifest.json`. `--compare baseline` (the pre-E8 look, kept) aligns both cells on the drawn mascot's own bounding box, allows a 3 px shift, and reports per-cell changed pixels; the OVER limit is 0.15% of the mascot area (was 0.5% of the whole cell). Result: all 64 legacy cells within the limit; `streak_risk` (D4) and `sleep` are the exempt ones. The baseline folder holds whole cells only, so mascot boxes come from the new snapshot's manifest and are applied to both images.
- **Runtime smoke.** New `scripts/test_zorp_runtime_smoke.py` runs `scripts/zorp_runtime_harness.js` (a hand-rolled fake DOM, no jsdom) against the real runtime and island: valence and allowlists, fx slot routing, `data-expr` sync (presets, `custom`, during and after clips), 80/90/120 ms swaps at full and none at reduced or off, and the thought part. Skips without node. `scripts/buddy_gate_harness.js` gained the valence-filter scenarios.
- **Measured (2026-09-29).** Default instance 2,493 B / 40 el. (676 gzip); heaviest preset (`aww-teary`) 3,494 B; fullest look 3,663 B; library 12,169 B; island 2,802 B; logged-in `/` 22,450 B (3,824 gzip); `zorp-motion.js` 35,308 B; `motion.css` 7,466 B; CSS tree 234,544 / core 209,552 (caps 246,000 / 216,000 unchanged). Cache pins: `zorp-motion.js` v6, `motion.css` v5, `styleguide.js` v6, `study-buddy.js` v27, `guide.js` v16, `sw.js` `pb-v95`.
- **Review fixes (2026-09-29).** (a) `guide.js` checks the last line of a lore step against the plain `guide` list, so a lore step with a missing or negative `step.resolve` ends on `nudge`, never on `sad`. (b) The `wide` eye's white fill is now `--brand-50`, so the pupil stays visible in dark mode (`wow`, `oops`). (c) `test_twinkle_rate` expands grouped keyframe stops (`0%, 100%`), so a 1 → 0.4 → 1 twinkle counts two changes, not one. (d) `--compare` crops the larger of the two mascot boxes, so a part lost at the right or bottom edge still counts.
- **Preview files.** `data/zorp_gallery/phase2/`: `expressions.png`, `matrix.png`, `matrix-dark.png`, `fx-filmstrips.png`, `faces.png`, `faces-reduced.png`, `faces-parity.png`, `compare-baseline.txt`.

### Phase 3: Views and the 90° turn (≈3–4 h)

- `buddy.html`: `zorp-flip` wrapper, arm pivot groups, `buddy-arm--*-front` pairs, `zorp-slot--fx` outside flip, `zorp-highlight` group. `motion.css`: arm pivot switch to `view-box` / `0 0` (§3.9), flip origin.
- `zorp_rig.VIEWS` (front, three-quarter, side, back, back-glance) and side-variant parts (`eyes:side`, `mouth:side-smile`, `mouth:side-o`).
- Runtime: `turn()`, resting state via `commitStyles()`, clips layered with `composite:'add'` (feature-detected), `side-point` clip, `point` gains an optional `view:'side'`.
- The macro gains a `view=` parameter for static renders (inline style from `VIEWS`).
- **Tests:**
  - `test_rig_markup` stays green (order invariants).
  - New `test_views_complete` (every view defines every part key; transforms parse).
  - `test_ambient_fx_outside_flip` (the `?`/`!`/`zzz` slot is not a descendant of `zorp-flip`).
  - `test_arm_pivot_groups` (arm parts start at `M0 0`; the pivot group carries the old shoulder coordinates 15.6,40 / 48.4,40).
  - `test_existing_arm_clips_unchanged` (Playwright is optional, so this is a structural check: the clip angle literals are unchanged).
  - Node harness smoke (`scripts/zorp_rig_harness.js`, skips without node like `test_buddy_gate_smoke.py`): `turn()` under reduced/off makes no animation calls.
- **Cache/pins:** `zorp-motion.js` →v7, `motion.css` →v6, `styleguide.js` →v7, `sw.js` →pb-v96.
- **Preview:** `phase3/views.png` (5 views × 2 facings × light/dark) and `phase3/turn-filmstrip.png` (10 frames of front → side → front). On the laptop, Chrome DevTools "Animations" panel at 10% speed, or the gallery 0.25× toggle.
- **Done when:** Zorp turns to a clean side profile and back at both 56 and 160 px, existing clips still look the same in front view, and ambient glyphs never mirror.

**Phase 3 build notes (2026-09-29).**

- **Markup.** `buddy_mascot(look, face, view='front', facing='r')`. Everything except the shadow and the ambient fx sits in `g.zorp-flip` (origin x = 32). Each arm is `<g transform="translate(15.6 40)"><g class="buddy-arm ...">` with an `M0 0` path, twice: a back layer (behind the body) and a front layer (`buddy-arm--l-front`/`--r-front`, painted after the feet, `display:none` in the front view). `g.zorp-highlight` wraps the body highlight. The default render is 3,036 B and its `<svg>` open tag is byte-identical; non-front views add `data-view` (and `data-facing="l"`) and inline `translate`/`scale` styles only. An unknown view or facing falls back to front/right.
- **Data.** `zorp_rig.VIEWS` (rows of `(dx, dy, sx, sy)` or `None` = hidden) for front, three-quarter, side, back, back-glance; views describe a Zorp facing right and facing left is the flip. `VIEW_VARIANTS` maps channels to side art: eyes `side`; brows `side`, `side-up`, `side-w`; mouths `side-smile`, `side-grin`, `side-o`; cheeks `side-rosy`, `side-glow`, `side-blush` (deviation: more than the three the plan named, so every preset still reads in profile). The island ships sparse `w` and `m`. The side eye shows one eye only, the far antenna base is shifted onto the body edge, and the front-layer arm is tucked at the rear so it never crosses the mouth. `back` shows the mirrored highlight and antennae only; `back-glance` adds one eye at the edge.
- **Runtime.** Resting view state uses the individual `translate`/`scale` properties, so it composes with `transform` clips; `commitStyles()` records it after a turn, with `applyRest()` as the fallback. `pbZorp.turn(view, facing, opts)` (about 300 ms: root anticipation dip, flip `scaleX` 1 to 0.15, commit at 50% from a half-length clock animation so it follows a paused timeline, overshoot, antennae lag 60 ms). Clips off the front view pass `composite:'add'` when `KeyframeEffect` supports it (feature-detected); without it the clip replaces the resting transform for its duration (documented fallback, the rest returns via `applyRest`). `side-point` is a new clip; `point` accepts `view:'side'`. Reduced motion: `turn()` commits instantly only with `opts.required`, `side-point` then holds the side view for `reducedMs` (1,100 ms); off never leaves the front. `html[data-motion]` is honoured. `pbZorp.views` lists the names and `pbZorp.viewOf(el)` returns the current view. `stop()`, cancel and re-bind restore the resting view (`inst.home`) and leave no animations.
- **Deviation.** `pbZorp.turn` resolves `false` (no-op) rather than throwing for an unknown view or when the runtime lacks CSS individual transform properties.
- **Phase 2 review items.** `thinking` brows lifted (`knit` y 30.4 to 28.8) so they no longer touch the look-up eyes. `CONTEXT_MAP['react.wrong']` no longer includes `oops`; `oops` is `react.wrong.first` (a separate first beat). `confused` and `bashful` moved out of `guide` into `guide.lore` and a new `guide.thanks` (`SLAPSTICK_LORE_ONLY`, tested). `sleepy` dropped from `autoplay.empty`.
- **Tests.** `test_views_complete`, `test_guide_slapstick_lore_only`, `test_react_wrong_and_autoplay_empty_contexts` (expression smoke); `test_arm_pivot_groups`, `test_ambient_fx_outside_flip`, `test_existing_arm_clips_unchanged` (motion smoke; the last compares each rotate() literal count against the 06e72f1 runtime); `scripts/test_zorp_rig_smoke.py` runs `scripts/zorp_rig_harness.js` (15 scenarios; reduced/off make no animation calls, commitStyles rest, composite fallback, stop restoration). Updated deliberately: the fill-box list in `test_motion_css_rig_pivots` (arms left it on purpose), the `buddy_mascot` signature assertion, `API_NAMES` (adds `turn`), and the cache pins.
- **Measured.** See the ledger. Cache pins: `zorp-motion.js` v7, `motion.css` v6, `styleguide.js` v7, `sw.js` `pb-v96`.
- **Visual and pixel checks.** Arm clips old vs new in front view: the independent review re-ran 15 clips x 11 frames at 128 and 56 px (2x device pixels) against 06e72f1; at most 175 of 66,048 pixels differ by more than 16 levels (hop and cheer body and arm edges) and none by more than 48, so anti-aliasing only. `--compare baseline`: 64 legacy cells, 0 over the limit (at most 2 changed pixels); `streak_risk` and `sleep` stay exempt. Chromium sweep (all views and facings, `turn()` between every pair, every clip and expression in side view, motion system/reduced/off): zero console errors, no leaked animations (zero-length CSS transitions from the global reduced-motion clamp are not ours).
- **Review fixes (2026-09-29).** `side-point` cut short during the point itself (after the first turn had settled) left Zorp in the side view, because `turnRun` clears `inst.dirty` on arrival; `viewClip` now sets it again for the point, so `stop()` restores `inst.home` (harness scenario extended). The off-level `side-point` check now asserts front synchronously, before the hold resolves. `turn-filmstrip.png` gained the reduced-motion row (§6.9).
- **Second review fixes (2026-09-29).** `turn()` returned `true` at once when asked for the view a turn in flight was still leaving (for example `turn('side')` then `turn('front')` before the 50% commit), so the first turn carried on and Zorp ended in the side view. It now stops an in-flight turn first (harness scenario added). `zorp-motion.js` is 47,868 B against the 48,000 B cap; Phase 4 must raise the cap deliberately or shrink the runtime first.
- **Preview files.** `data/zorp_gallery/phase3/views.png` (5 views x 2 facings x light/dark at 56 and 160 px), `turn-filmstrip.png`, plus the Phase 2 sheets. `/styleguide#zorp-views` has the live demo, turn buttons, facing toggle, 0.25x and the motion-level simulator.

**Phase 4 build notes (2026-09-30).**

- **Size.** `zorp-motion.js` was 47,868 B against a 48,000 B cap. A behaviour-preserving reduction (no logic change, tests green) freed at least 4 KB; the new hooks (`pbZorp.register`, `after`, `custom`/`pre`/`start` clip hooks, stubs for `pose`/`hasClip`/`hasPose`) brought it to 45,370 B (45,509 B after the review fixes). The beat engine, easing table, POSES data and new clips live in `static/js/zorp-poses.js` (20,045 B after the review fixes, own `?v=1`, own `sw.js` precache entry, loaded after `zorp-motion.js` under the same guard, cap `RUNTIME_POSES_MAX_BYTES` = 24,000 B, ledger entry 2026-09-30). If the file fails to load, the new names report `hasClip`/`hasPose` false and the legacy clips are untouched.
- **Data.** `zorp_rig.POSES` (18 poses, two with a default view: bow, sit) is the source; the JS copy sits between markers in `zorp-poses.js` and a test pins them equal (regenerate with `python -c "from models import zorp_rig; print(zorp_rig.poses_json())"`). Arm shapes `rest/straight/fist/bent/bent-fist` are drawn from the shoulder (0 0); nubs use `--zorp-limb`. `buddy_mascot(pose=, view=)` draws a pose statically; the default render is byte-identical.
- **Runtime.** `pbZorp.pose(name, opts)`, `.poses`, `.clips`, `.hasPose`, `.hasClip`, `.clipInfo`, `.compileBeats`. One keyframe list per part, one `el.animate()` per part; expression, fx and view changes are seq-guarded timers restored by `stop()`. Head lags 40 ms, arms 30 ms, antennae follow through 80 ms; stretch is capped at 0.12. `opts.speed` and `opts.view` are honoured.
- **Clips.** `fist-pump` (flagship), `victory`, `flex`, `shrug`, `bow`, `think-chin`, `dance`, `turn`, `float`, `oops-encourage` (plus `side-point` from Phase 3). Every clip ends positive; no clip passes through a negative face except `dance` with `opts.trip === true` (never random, never used by a reaction), which shows `embarrassed` for 250 ms.
- **Deviations from the plan.** (1) Runtime split into `zorp-poses.js` with a core hook. (2) Pose tweens write the end state inline before animating, so `commitStyles` is not needed. (3) `bent` is the inward elbow (chin), `bent-fist` the outward one (flex). (4) `fist-pump` runs about 1.2 s including the hold and a head-tilt beat (plan: about 860 ms); each clip has its own duration bounds in the test. (5) `shrug` uses `soft-smile`, not `confused`. (6) `think-chin` ends on `soft-smile` with the bulb; the reduced variant keeps `thinking`. (7) `turn` leaves the view turned. (8) `sw.js` precaches both scripts. (9) `cheer` and `hop` were not re-authored.
- **Tests.** Expression smoke: `test_poses_complete`, `test_poses_js_budget`, `test_beats_reference_known_names`, `test_stretch_within_limits`, `test_every_new_clip_has_reduced_and_names_are_kept`, `test_clips_end_non_negative`, `test_pose_gallery_markup`. New `scripts/test_zorp_poses_smoke.py` with `scripts/zorp_poses_harness.js` (17 node scenarios after review: beats compile, fist-pump structure, reduced, off, graceful degradation, stop restore). Full suite 97 of 97.
- **Cache pins.** `zorp-motion.js` v8, `motion.css` v7, `styleguide.js` v8, `zorp-poses.js` v1, `sw.js` `pb-v97`.
- **Review fixes (2026-09-30).** (a) A beat clip on a Zorp already turned to face left leaned and drifted the wrong way, because the root sits outside the flip and `compileBeats` read the facing from the caller's options (default right); `play()` now passes the instance's facing to beat clips, and `pbZorp.pose()` uses the current facing unless `opts.facing` is given (harness scenario added). (b) `test_clips_end_non_negative` now checks every expression of the dance and its trip against `VALENCE` (the trip's only negative face must be `embarrassed`), instead of intersecting with a hard-coded name; the unused easing regex in `test_beats_reference_known_names` became a check that `EASE` carries the 3.10 curves. (c) Not done, for David: `EASE.anticipate` (3.10) is not in the table (anticipation uses the `crouch` beat with `out`); the gallery silhouette toggle and the silhouette sheet (3.10, Phase 4 preview) are not built.
- **Visual checks.** `data/zorp_gallery/phase4/poses.png` (all poses, light and dark, 56 and 160 px) and `clip-filmstrips.png` (ten frames per clip at 0.1x, full vs reduced). Legacy parity vs baseline: 64 cells compared, 0 over the threshold. Chromium sweep (every pose x six views, every clip, react kinds, at system, reduced and off): zero console errors, node count stable at 49, no running animations left.
- **Review follow-up (2026-09-30, art and motion).** (1) Raised arms read at 56 px: the pose table's `front` flag is now 1 for `fist-up`, `victory`, `flex` and `think-chin`, so their arm is drawn in the front-layer twin over the body; the `fist` shape is longer (26.6 px shaft, r 4.6 fist) at -165 deg (`fist-up`) and +-160 deg (`victory`), which puts the fist beside and above the head. `bent-fist` (flex) is longer with a larger fist, and `bent` (think-chin) now puts the hand under the chin with the elbow out (the hand no longer crosses the mouth line). `crouch` is 1.11 x 0.89 (dy 3), `float` lifts 8 px. Beat clips switch the layer with the shape. (2) Arm-shape swaps in beat clips wait for the arm: a long shape appears at 30% of the beat (plus the 30 ms arm lag), and the short arm returns at 12% while the arm is still up, so a long fist never dangles at foot level. (3) The shadow stays on the ground: the shadow track (and the static `pose=` style) counter-translates the root's dy and, in beats, narrows and fades a little with the beat's own lift. `cheer` and `hop` shadow tracks gained the same counter-translate (keyframes at the root's offsets; root, arm and face tracks untouched, so front-view art of every legacy clip is unchanged apart from the shadow staying put). (4) `data-pose` follows `pose()` at runtime like `data-view` (removed at `stand`). (5) Gallery silhouette toggle (`data-zorp-silhouette` in `#zorp-poselib`, `styleguide.js`: one CSS `filter`, ink on light and white on dark, no per-pose CSS); `poses-silhouette.png` evidences it. `poses.png` is now built from per-cell shots (the row-composite glitch is gone) and the filmstrips show the 160 px mascot with the 56 px one under each frame. Caps: library 14,614 of 16,000 B, `zorp-poses.js` 21,676 of 24,000 B, `zorp-motion.js` 45,803 of 48,000 B, `motion.css` unchanged at 8,192 B.

**Side view redesign (2026-09-30).** David's review: the side looked odd, the face was off and the arm sat wrong for a left look. Causes and changes, for the reviewer.

- **Sliver face.** The side plate was the front plate scaled to 0.5 wide and pushed 8 px right, so it sat on the silhouette edge as a 15 px sliver with the eye and mouth crammed on it. It is now a 0.66-wide profile plate (`plate` = 7.6 px, 0.66 x 1: about two thirds of the front plate, its outer edge 2 px inside the body outline), the near eye and brows 6.5 px forward, the mouth 11 px forward and below the eye, the cheeks 4 px back of the mouth (behind it, where a profile cheek is).
- **Arm (second revision, review 2026-09-30).** The first cut (a scaled `rest` stroke) read as a thin hook and the stroke-and-nub `side-rest` that replaced it still read as a stick laid over the plate edge. `side-rest` is now a filled paddle (`zorp_parts.html` arm): a rounded shoulder widening to a mitten hand, in the limb colour, about the weight of the front arms, with a thin body-colour rim (`.zsa` in `motion.css`) so it stays distinct where it overlaps the plate. It hangs from (29, 42) (`armRf` = -19.4, 2), lower and further forward than before, angled gently forward with the hand resting on the plate's lower back edge. The server draws it (`pose_arms(pose, view)`) and the runtime swaps it (`sideArms` in `zorp-motion.js`, run by `applyRest`; `setShape` in `zorp-poses.js`). The far arm stays hidden (exactly one arm in either facing).
- **Raised arms in profile (the open item, fixed in review).** The near arm hangs from behind the plate, so a front-view raise (out to the side) swept across the face. `zorp_rig.side_rot()` and its twin `sideRot` in `zorp-motion.js` (same numbers; the node harness compares all 361 angles for every shape) remap every arm angle in the side view: up to 40 deg is kept (point-down, crouch), 40 to 70 deg is held at 40 (shrug: down and forward, under the mouth), and a raise of 70 deg or more becomes an arm lifted over the top, 135 to 179 deg forward of hanging, written as the backward angle (for example wave -100 draws at 213, point-r -82 at 220.2) so a tween from the hanging arm swings back and over the head, never through the face. A long fist (fist-up, victory, and flex, whose bent fist the side view draws as a fist) is held within 10 deg of vertical: the raised fist in profile. `think-chin` draws `side-bent` (elbow back, hand forward to the chin) and is not turned. Where it applies: the static render (`pose_transform(..., view)`), `pose()` (`stateOf(..., view)`), the resting pose after every turn (the `post` hook repaints the pose for the new view and facing), beat clips (`compileBeats` with `view`), and every legacy clip played in the side view (`sideTracks`: `wave`, `cheer`, `point` with `view: 'side'` and `side-point`, whose -140 special case is gone). Arm overshoot is dropped in the side view (a raise overshooting past vertical would tip into the face). The front view keeps every angle (`--compare baseline`: 0 over; only the side-view cells changed against the previous snapshot). `test_side_arms_clear_the_face` checks, for every front angle and shape, that the drawn arm stays clear of the profile eye, brow and mouth.
- **Back-glance.** The sliver is gone: a rounded partial plate (`plate` = -9.8, 0.56 x 1, inset 3.5 px from the outline) holds the mirrored profile eye and, new, the profile mouth (`VIEW_VARIANTS['back-glance']` maps the mouth too), a hint of smile.
- **Feet and antennae.** The feet overlap with the near foot forward (footL +6, footR -1); the antennae draw together and back (antL +3.5, antR -4), which is what a profile suggests.
- **Missing mouth.** Not reproducible in the side view: server render, live turns (repeated both ways), setExpression over all 31 presets, clips mid-flight and the styleguide's view buttons and facing toggle all draw a mouth on the plate in both facings, light and dark. Review verdict: David's "facing left" screenshot (sliver plate, no mouth, arm stubs on both sides) matches the Phase 3 `back-glance` view, the over-the-shoulder look towards the left: its row hid the mouth (`mouth=_HIDE`) and showed both back arms, as a back view does. The redesign gave `back-glance` the profile mouth and a wider plate, which fixes it. The structural guard stays: every mouth has profile art (`side-flat`, `side-wavy`, `side-frown` added), `zorp_rig.validate()` rejects an unmapped mouth, and the smoke checks, for every preset and both facings, that a mouth is drawn on the plate and that facing left is the same markup as facing right plus the mirror.
- **Eyes and fx.** `look-up` and `look-side` no longer collapse to the plain side eye (`side-up`, `side-fwd` keep their direction). Face fx sit on the profile: in the side view `motion.css` moves the sweat drop and the blush steam onto the plate's forehead, the near tear under the eye, and hides the far tear (`.zorp-far`); the `fxFace` view row is now the identity.
- **Mirror.** Facing left is the flipped markup of facing right (`zorp-flip`), ambient fx are outside it and never mirror. Front view, every front pose and every legacy clip are untouched (`--compare baseline`).
- **Measured (after review).** Library 15,807 B (cap 16,000), island 4,994 B (cap 6,000), `motion.css` 8,768 B (cap 12,000), `zorp-motion.js` 47,692 B (cap 48,000), `zorp-poses.js` 22,884 B (cap 24,000), page mascot 29,909 B / 4,833 gzip (caps 36,000 / 6,000), CSS tree 235,846 B (core 210,854). No cap raised and no cache pin changed (Phase 4 pins still unpublished). Evidence: `data/zorp_gallery/side4/`.

### Phase 4: Pose library, arm shapes, beat engine and the fist-pump jump (≈4–5 h)

- Arm-shape parts (`rest/straight/fist/bent/bent-fist`) with hand nubs. `zorp_rig.POSES` (§3.9). Runtime `pose()`, `compileBeats()`, the easing table, `STRETCH_MAX`, and follow-through helpers (antenna lag, head lag).
- New clips from §3.11: `fist-pump`, `victory`, `flex`, `shrug`, `bow`, `think-chin`, `dance`, `float`, `oops-encourage`. Optionally re-author `cheer`/`hop` onto beats (same names, same reduced behaviour, duration ±100 ms).
- The macro's `pose=` parameter renders static poses (used by the gallery and later by kit stills).
- **Tests:**
  - `test_clip_names_superset` (every old `CLIP_NAMES` entry is still present; `PHASE4_CLIPS` at `test_zorp_motion_smoke.py:43` is untouched).
  - `test_every_new_clip_has_reduced` (each clip defines `reducedExpr` or is explicitly `reducedSkip`, as `peek` is, `:488-511`).
  - `test_beats_reference_known_names` (regex-extract `pose:`/`expr:`/`fx:`/`view:` literals from `zorp-motion.js` and compare to `zorp_rig`).
  - `test_stretch_within_limits` (parse beat scale pairs: |sx·sy − 1| ≤ 0.12).
  - `test_clips_end_non_negative`.
  - Node harness: `compileBeats()` produces one animation per part; `stop()` cancels all of them.
- **Cache/pins:** `zorp-motion.js` →v8, `motion.css` →v7 (arm-shape pivots only, if any), `styleguide.js` →v8, `sw.js` →pb-v97.
- **Budget:** `zorp-motion.js` expected ~40–45 KB (≤48,000). Record it.
- **Preview:** `phase4/poses.png` (static grid plus a silhouette version) and `phase4/clip-<name>.png` filmstrips. Optional `phase4/clips.webm` from Playwright `record_video_dir` (a short video that opens on a phone).
- **Done when:** the fist-pump jump reads clearly at 56 px, poses pass the silhouette check, and reduced motion shows only the preset.

### Phase 5: Wiring into app moments (≈2–3 h)

- Runtime react tables read `CONTEXT_MAP`:
  - `correct` rotates `grin`/`joy`/`happy`/`smug` with clips `cheer`/`hop`/`wave`/`fist-pump`, never repeating the last one (the same rule as `CORRECT_VARIANTS`, `zorp-motion.js:14`).
  - `streak` → `fist-pump` + sparkles.
  - `first_correct` → `victory` + wow→joy.
  - `milestone` → `flex` or `bow` + proud/bashful.
  - `lesson_complete` → `dance` (no trip in reactions) + love/happy.
  - `wrong` → `oops-encourage` (replaces `wobble` + `weak_topic`, `:16`, `:23`). `wobble` is kept as a clip.
  - Cooldowns and rare-protect are unchanged (`:13`, `:22`, `:660-674`).
- Corner buddy: `face_for_prompt` maps `streak_risk` → `heads-up` (D4 accepted, §7.1), `celebrate` → `happy`, `weak_topic` → `thinking`, `friend_challenge` → `wink`. `reactBuddy` stays `nod` (`study-buddy.js:78-83`).
- Guide: `guide-catalog.js` faces and gestures are refreshed (origin: turn-in + wave; tours: `side-point` toward `highlight`; reward: `victory`/`proud`). Lore lines may use `sad` → `aww`/`happy` only in allowlisted step ids. David reviews that copy.
- Welcome (`welcome.js`): hello turn-in + wave, level `side-point` down, topic `think-chin`, card tap `fist-pump` (keeps the 450 ms timeout race at `:77-80`).
- Empty states: `data-zorp-autoplay="think-chin"` / `"shrug"`. Offline stays a static `sleep`.
- `docs/DPIA.md` review-log row. `docs/SECURITY_AND_GDPR.md` untouched unless the gate says otherwise.
- **Tests:**
  - `test_react_mapping_uses_context_map`.
  - `test_react_wrong_resolves_positive`.
  - `test_guide_negative_faces_allowlisted`.
  - `test_prompt_faces_positive_or_neutral`.
  - `test_guide_smoke.py` stays green (`ZORP_GESTURES` superset; `LEGACY_GESTURES` exact).
  - `test_welcome_smoke.py` pin on `welcome.js?v=`.
- **Cache/pins:** `zorp-motion.js` →v9, `guide-catalog.js` v10→11, `guide.js` →v17, `welcome.js` v2→3, `study-buddy.js` →v28 (if touched), `sw.js` →pb-v98.
- **Preview:** a gallery "Context map" table rendered from `CONTEXT_MAP` (moment → preset/clip → valence), for David's safeguarding review on the phone. `phase5/moments.png` shows each moment's key frame.
- **Done when:** every moment in the map plays its new reaction, `wrong` never ends on negative, and David has approved the context map.

**Phase 5 build notes (2026-09-30).**

- **Moments wired.** Corner prompts use `face_for_prompt` on server and client: `nudge` nudge, `milestone` proud, `celebrate` happy, `qotd_nudge` wink, `streak_risk` heads-up (D4), `weak_topic` determined, `friend_challenge` wink (the last three are my choices, for review; review 2026-09-30 changed `friend_challenge` from `smug` to `wink`, as §6 Phase 5 planned, because the half-lidded skeptical smirk beside "Challenge @friend" can read as taunting a peer). Answers: correct rotates joy, happy, grin, smug with small clips; wrong plays `oops` for at most 300 ms, then determined or soft-smile, and ends on the resting face; streak, milestone and lesson_complete draw from fist-pump, victory, flex and dance. `celebrate.js` still calls `react(kind)`.
- **Runtime split.** `zorp-motion.js` gains a `reactHook` (`register({react})`); `zorp-poses.js` plans the clip, face, thought and map, so a page without the poses file keeps the old reactions. `REACT` in `zorp-poses.js` mirrors `zorp_rig.REACT_CLIPS`, `BIG_CLIPS`, `BIG_GAP_MS`, `REACT_FACES` and a test pins the match.
- **Stacking.** A big clip starts a 7,000 ms gap (`BIG_GAP_MS`); inside it a further big reaction downgrades to `cheer` and a small one is skipped until the clip ends. The rare-protect window also applies to big plans.
- **Dance love.** `start()` accepts `opts.map`, so `lesson_complete` dances with `laugh` remapped to `love`.
- **`react.*` lists widened** in `CONTEXT_MAP` to every preset the clips draw (streak determined, joy, grin, proud; milestone proud, aww, happy, wow; first_correct determined, wow, joy, happy); `react.wrong` is determined and soft-smile, `react.wrong.first` is `oops` only.
- **Guide.** Catalog faces refreshed; gestures added (side-point on the practice and daily steps, nod on tabs, fist-pump on ready). New lore step `origin.home` (face `sad`, resolves to `aww`; copy for David's review). `streak:100` is a big reward: `aww-teary` on line 1, `proud` on line 2, victory, primary "Continue". `guide.js` passes a context (`guide.lore`, `guide.reward.big`, `guide`) to the face check, so the tests still forbid negative faces elsewhere.
- **Welcome.** Hello: the hero is drawn front-facing on the server (no-JS or a failed runtime shows him facing the pupil); at full motion `welcome.js` drops to profile at once (`turn('side', 'r', {instant: true})`, no animation), then after 350 ms turns in and waves; reduced and off stay front; level points down with `side-point` and `target: 'down'`; topic plays `think-chin`; a card tap plays `fist-pump` inside the existing 450 ms race. At reduced and off the front view shows at once. `.welcome-hero` gets `margin-top: var(--space-8)` because the jump apex overlapped "Signed in as" (clears by about 6 px, measured). `viewClip` now honours `opts.target`.
- **Hidden pages.** `zorp-motion.js` stops every instance on `visibilitychange` when the page is hidden, so no clip, reaction timer or transient `oops` is on screen on return (harness scenario added).
- **Empty states and offline.** `zorp-triggers.js` only plays clips in `AUTOPLAY_OK` (same 12 as `zorp_rig.AUTOPLAY_CLIPS`, all positive or neutral). Empty states use `think-chin` (`follow_list` uses `shrug`). The PWA banner mascot and offline page are static presets (`soft-smile`, `sleep`), no clip.
- **Copy.** Streak and freeze messages in `models/buddy.py` are upbeat and non-shaming ("You’re on a {days}-day streak. One quick question counts, if you like." since E9 Phase 3; it was "Keep your N-day streak going with one quick question."); tests updated.
- **Gallery.** `/styleguide` shows a context-map table rendered from `CONTEXT_MAP` (`data-gallery-phase="5"`).
- **Safeguarding.** Q1 to Q3 no, Q4 yes, std 13. No negative preset appears in a prompt, reaction end state, dismissal or autoplay. The std 12 vs 13 disagreement is resolved to 13 (`docs/DPIA.md` table renumbered: nudge 13, geolocation 10, connected toys 14; `SECURITY_AND_GDPR.md` already said 13). A dated review-log row was added.
- **Browser checks.** Headless Chromium as a logged-in user at system, reduced and off: zero console errors, no leaked animations; reduced and off make no animate calls and show no negative face.
- **Measured.** See the ledger. Cache pins: `zorp-motion.js` v9, `zorp-poses.js` v2, `zorp-triggers.js` v2, `study-buddy.js` v28, `guide-catalog.js` v11, `guide.js` v17, `welcome.js` v3, `pages.css` v56, `sw.js` `pb-v98`. Evidence: `/mnt/user-data/outputs/e8_p5_preview/`.

### Phase 6: Pose-kit parity and a static-still helper (≈1–2 h)

- `zorp_kit.html`: replace `_nudge_face` and the other face snippets with `zorp_parts.html` macros inside `<g transform="translate(8 8)">`, so badge stills and the live rig share face art. Tokens (`zorp_kit.py:17-32`), viewBox 80 and headwear (`test_zorp_kit_smoke.py:182-228`) stay. `_standing_body` (`zorp_kit.html:15-23`) is untouched, so `'<ellipse cx="40" cy="46"'` stays.
- `zorp_rig.still(pose, preset, size, view)` renders the live rig statically (inline styles) for any future still. No new kit tokens (the 11-token pin stays).
- **Tests:**
  - `test_zorp_kit_smoke.py` stays green unchanged, or with explicit, reasoned edits.
  - New `test_kit_faces_from_parts` (the kit template imports `zorp_parts.html`).
  - Snapshot `--compare` against a pre-phase capture of the 11 stills (≤0.5% pixel diff).
- **Cache/pins:** templates only, so no static bumps. Bump `sw.js` only if a static file changed.
- **Preview:** `phase6/kit-parity.png`, before/after for all 11 stills.
- **Done when:** the stills look the same and there is one face-art source.

### Phase 7: Polish, idle life, performance, docs (≈2 h). Built 2026-10-01 (build notes below)

- **Idle life:** glance, antenna twitch, rare ¾ look-around (≥45 s apart), IntersectionObserver pause, and no micro-action while busy or thinking.
- **Performance pass** in Playwright with CDP `Emulation.setCPUThrottlingRate(4)`, as a proxy for low-end Chromebooks:
  - Run 30 quick answers on Practice plus each clip.
  - Collect frame times with `requestAnimationFrame` deltas.
  - Target p95 ≤ 20 ms and no long task > 50 ms from `zorp-motion.js`.
  - If `filter: drop-shadow` on `.buddy-mascot` (`chrome.css:759`) shows up as repaint cost during clips, replace it with a static shadow ellipse or apply it only when idle.
  - Record the numbers here. This is not a smoke.
- **Docs:**
  - Extend `AI_HANDOFF.md` rule 17: "Expressions and poses are data in `models/zorp_rig.py` + art in `partials/zorp_parts.html`; negative presets obey `CONTEXT_MAP` valence rules."
  - Point `ANIMATION_ONBOARDING.md` and E7 §6 here.
  - Mark this doc's phases "Built" with dates.
- **Tests:** the idle scheduler respects `motionLevel()` (node harness), and budgets are re-measured.
- **Cache/pins:** `zorp-motion.js` →v10, `chrome.css` →v46 (if the filter changes), `sw.js` →pb-v99.
- **Preview:** a perf summary table in the phase report, plus `phase7/idle.webm`.
- **Done when:** perf targets are met at 4× throttle and the docs are updated.

**Phase 7 build notes (2026-10-01).**

- **Phase 6 dependency.** None. Phase 7 touches no pose-kit or still code. Phase 6 (kit faces from `zorp_parts.html`, `zorp_rig.still()`) stays open and can land before or after.
- **Idle life** (`zorp-motion.js`, section "Idle life"). One timer per stream per Zorp, all WAAPI one-shots, no `requestAnimationFrame` loop and no `setInterval` (a test greps both files).
  - Blink every 3 to 6 s (as before, now per mascot). Every 6 to 14 s one of: a pupil **glance** (about 1 px and back, 0.9 to 1.5 s), an antenna **twitch** (one antenna flicks 9 degrees and settles, `composite: 'add'` over the CSS sway), or, at least 45 s after the previous one and with a 12% chance at each tick, a three-quarter **look-around** (the new clip `look-around`: turn, hold 1 s with the pupils drifting forward, turn back, about 1.6 s, either facing). In practice a look-around comes about every 1 to 2 minutes. Micro-actions are never closer than 6 s (§3.10).
  - Gates, checked at every tick (`lively()`): `idle` switched on for that mascot (`pbZorp.idle(true, el)`; the corner buddy and the `/welcome` hero do, the Guide mascot and decorative autoplay mascots do not), motion level `full` (never under `reduced`, `off` or `html[data-motion]`; a runtime change of `data-motion` is observed with a `MutationObserver`), tab visible, the mascot on screen (`IntersectionObserver`; off-screen also removes the CSS breathing class), `rendered()`, nothing running (`busy`, `dirty`, a thought, a temporary face, any tracked animation), front view and standing pose, **not typing** (focus in `input`, `textarea`, `select` or a contenteditable) and **not within 2.5 s of a key press or tap** (capture-phase `keydown` and `pointerdown`), and the Guide closed (`body.guide-open`). The corner buddy is not rendered at all in quiz-runner mode (`base.html`), so quiz pages never see it; on Practice, answer entry is an input or a tap, both of which pause idle life.
  - Hidden tab or off-screen: every timer is cleared (`refreshIdle`), not just skipped; they restart on `visibilitychange`, the observer callback, the reduced-motion query or a `data-motion` change. `idle(false)` unobserves and clears. In-flight idle animations are in `inst.anims`, so `stop()` (any clip, or a hidden tab) cancels them; a look-around is a `viewClip`, so a clip cutting it short settles on the front view (`inst.home`).
  - It never changes the expression and has no negative face to choose (a test compares the whole face before and after 15 virtual minutes). There is no inactivity timeout: the plan did not ask for one, the CPU cost of a sleeping timer is nil, and §5 forbids the face reacting to absence.
  - Two mascots never move in step: each stream draws its own random delay every cycle.
- **Leftover items fixed.** (1) `commitStyles()` residue: after a turn, identity `translate`/`scale` values are cleared (`tidy`), so a Zorp turned back to front carries no inline `translate: 0px; scale: 1`. (2) `setFace`/`setExpression` returned `true` when the parts library was missing; `drawChannels` now reports a missing part and `data-face` is not changed. (3) Part-swap squeezes were not tracked by `stop()`; they now go through the same tracked helper as idle animations. (4) A thought bubble now hides the face-attached fx slot (sweat, tear) while it shows and gives it back. (5) `pbZorp.reactPlan` is read-only by default (a third argument `true` keeps the plan's effect on the gap guard, for tests): calling it from a page can no longer delay a real reaction. (6) `glow` cheeks were olive in dark mode (gold at half opacity on the navy plate): they now use `--zorp-glow`, rose in dark themes (`motion.css`, both dark selectors). (7) The `sparkle` eye's star was unreadable at 56 px: it is now about 5 units across with a second catch-light. (8) `thinking` (`knit` brows) read stern: soft arcs with level inner ends, the right one slightly raised. (9) `embarrassed` in side view: the sweat drop sat on the brow and eye; it now sits on the temple behind the eye. (10) The tab badge's screen-reader label said "Study streak at risk"; it now says "A quick question keeps your streak going" (D4 spirit). (11) `sw.js`: the offline fallback for versioned JS and CSS also matches without `?v=`, so the unversioned precache entries are actually used offline (precache stays unversioned on purpose; `cache.addAll` of versioned URLs would break on every bump). (12) Dead code removed: `shapeOf` and a duplicate branch in `elsOf` (`zorp-poses.js`), four unused entries in the `register` hand-over (`api`, `kf`, `F`, `canAnimate`), the global blink timer. (13) Stale E7 pins in `docs/MASCOT_MOTION_AND_ONBOARDING.md` and a pointer in `docs/ANIMATION_ONBOARDING.md`.
- **Not done.** `EASE.anticipate` (§3.10) is still not in the easing table (the crouch beat does the anticipating); the `data-expr`/`data-pose` attributes were re-checked in the browser and follow `setExpression`, `pose()` and clips; no further sync gap found. The decorative drop shadow (`filter: drop-shadow` on `.buddy-mascot`) was **not** replaced: the measurement below showed no cost.
- **Caps.** `RUNTIME_JS_MAX_BYTES` 48,000 to **56,000** (ledger above, `test_zorp_expression_smoke.py` comment). `zorp-poses.js` stays at 26,000 (25,662 B). The parts library is at 15,920 of 16,000 B: **the next art addition must raise `PARTS_LIBRARY_MAX_BYTES` deliberately.**
- **Performance** (Chromium headless, logged-in test user on `/`, 412 px wide, CDP `Emulation.setCPUThrottlingRate` 4; a tool run, not a smoke). `bind()` of a cloned mascot: mean 0.5 ms (p95 1.8 ms). `setExpression()` across all 31 presets, twice: mean 2.7 ms, p95 3.5 ms, worst 6.2 ms when run on its own (one cold 48 ms call appeared once in the first run and did not repeat). Frame deltas from `requestAnimationFrame` while each of 18 clips played (`cheer`, `hop`, `wave`, `wobble`, `think`, `point`, `fist-pump`, `victory`, `flex`, `shrug`, `bow`, `think-chin`, `dance`, `float`, `oops-encourage`, `turn`, `side-point`, `look-around`; 1,161 frames): p50 16.7 ms, p95 16.7 ms, max 16.8 ms, so no dropped frame at 4x. Thirty reactions through `react()` (correct, wrong, streak, first correct, lesson complete, spaced as in play; 2,078 frames): p95 16.8 ms. **Long tasks over 50 ms: none** in any of these. Targets (p95 at most 20 ms, no long task over 50 ms) met. The `filter: drop-shadow` experiment (cheer, hop, fist-pump, dance with and without the filter): p95 16.8 ms against 16.7 ms, so it stays. Caveat: a headless frame loop is paced to the display, so the frame figures cannot show headroom above 60 Hz; the long-task and micro-timing figures are the informative ones. A real Chromebook check is still the better judge.
- **Page weight** (same page): 635 DOM nodes, of which 152 are in the three mascots (51, 51, 50 elements); mascot markup 9,781 B, library 15,920 B, island 5,355 B, together 30,488 B (4,977 B gzip). Idle life adds no nodes and no markup.
- **Tests.** New `scripts/test_zorp_idle_smoke.py` with `scripts/zorp_idle_harness.js` (14 node scenarios on a virtual clock and a seeded `Math.random`: all idle actions occur over 15 virtual minutes with micro-actions at least 6 s apart and look-arounds at least 45 s apart; never at reduced or off; a runtime `data-motion` change; hidden tab; off-screen observer; typing, key and tap quiet window; busy, turned view and open Guide; `stop()` cancels in-flight idle animations and a cut-short look-around returns to front; offset timers per mascot; face untouched; library missing; tracked swaps; thought hides sweat). `test_zorp_expression_smoke.py` gained `test_idle_life_rules` (no frame loop, the gates are present, no `setExpression` in the idle block, `look-around` has no face), `test_phase7_polish` and `test_phase7_runtime_fixes_static`. Rig harness: no `translate`/`scale` residue after turning back. Poses harness: `reactPlan` is read-only unless asked. Full suite 98 of 98.
- **Cache pins.** `zorp-motion.js` v10, `zorp-poses.js` v3, `motion.css` v8, `sw.js` `pb-v99` (`base.html` also changed: the badge label). `chrome.css` was not touched (the filter stays).
- **Browser checks** (headless Chromium, logged-in test user, one 150 s run at full motion): blinks, glances, twitches and look-arounds all fired (counts in the report); none at `prefers-reduced-motion` or `data-motion="off"`; none while an input had focus or keys were being pressed; none with the tab hidden or the mascot scrolled off-screen; resumed afterwards; zero console errors. `--compare baseline`: see the report. Evidence: `/mnt/user-data/outputs/e8_p7_preview/` (`idle-filmstrip.png`, `polish-art.png`, `side-embarrassed-sweat.png`).


### Clip readability pass (2026-10-02)

**Report.** David clicked `dance` on `/styleguide` and Zorp "just smiled"; `flex` and `shrug` looked the same, and other clips were suspected.

**Root cause (two layers).**
1. *Reduced motion.* In Chromium on Windows, `prefers-reduced-motion: reduce` is true whenever Settings, Accessibility, Visual effects, Animation effects is off. `motionLevel()` then returns `reduced` and, by spec (E7 section 2 #3, E8 section 5), a clip only swaps its preset face: `dance` shows `laugh` standing still, `flex` shows `proud`, `shrug` shows `soft-smile`, and `turn`, `nod`, `wink`, `tap` and `shake` do nothing at all. That is exactly the screenshot (laughing face, no movement). The styleguide never said so: only a small `motionLevel(): reduced` label sat inside a long paragraph.
2. *Weak art at full motion.* Reproduced in headless Chromium by stepping every clip: the movement was real but too small to read. `dance` swayed 6 degrees on a stub arm ('straight', 12 units long, drawn behind the body so only the tip showed) and never left the ground; `flex` was one 10-unit arm and a 3 percent chest scale; `shrug` lifted two stubs to 62 degrees from hanging, below the shoulders, with no face change. The other beat clips (`fist-pump`, `victory`, `bow`, `think-chin`) read well; `float` and `oops-encourage` were subtle.
Ruled out: no exceptions, `hasClip` true for every name, the buttons call the right names, `composite:'add'` was not involved (front view), pivots (`transform-box: view-box` at the shoulder) were right, and nothing ended early.

**Fixes.**
- Styleguide: every clip demo section (`#zorp-motion`, `#zorp-views`, `#zorp-poselib`) has a banner above the demos that states the effective motion level and why (OS setting, app setting or simulator), names the last clip pressed when it only changed the face, and carries a **Preview at full motion** switch. The switch sets `html[data-motion-preview="full"]`, which `motionLevel()` honours only for the exact value `full`; only `static/js/styleguide.js` ever sets it (a test scans every other script and template), and `/styleguide` is a dev route. The Motion simulator buttons clear it. CSS-only effects (twinkling sparkles, the notes) still follow the OS media query.
- New arm shapes: `reach` (17.5-unit arm, 3.1 hand, for raised arms), `palm` (elbow out, open hand with fingers, for the shrug; profile fallback `straight`), and a bigger `bent-fist` (13 + 9 units, 4.4 fist). Every raised arm of these clips is in the front layer (flag 1), so it shows over the body.
- `dance` (about 1.8 s): six alternating steps (four, the hop, two more), each an up-and-down bounce (5 px) with a 9 degree sway, the opposite foot lifted and one arm raised to 148 degrees; a two-arm hop of 15 px in the middle (new pose `dance-up`); laugh and notes throughout, `happy` at the end. The reaction map turns `laugh` into `love` for `lesson_complete`, unchanged.
- `flex`: both bent arms rise with overshoot, then two bicep pumps (new pose `flex-pump`, arms 90 to 112 degrees) with a chest puff (root scale up to 1.05 x 1.06, inside the 12 percent and volume rules), `proud` then `grin`, ending `happy`. `grin` was added to `react.milestone`.
- `shrug`: both palms lift out and up (14 to 30 degrees from the shoulder, new pose `shrug-hi`), the head sinks and tilts, a drop and a second lift, `curious` (raised brows, question mark) settling to `soft-smile`.
- `wave` (follow-up, same day): the legacy wave was a 10-unit stub at -95 degrees, so it did not read at 160 or 56 px. It is now a beat clip in `zorp-poses.js` (poses `wave-lo` and `wave-hi`; the legacy clip stays in `zorp-motion.js` as the fallback when the poses file is missing and for tests that need a plain legacy clip): the `reach` arm rises in the front layer beside the head, swings between -120 and -176 degrees three times, with a 3 degree lean, a 4 degree head tilt and a `happy` face, about 1.1 s, back to stand. In profile (the /welcome hello) the arm swings between 190 and 182.6 degrees. The static `wave` pose is unchanged.
- `side-point` (follow-up): the legacy clip held the short profile paddle up for about 275 ms. It now lasts 800 ms (the point holds about 440 ms) and the near arm becomes the long `reach` arm, held straight up beside the head (190 degrees, clear of the eye and brow); a point down uses `straight` at the old low angle. In profile the arm still passes over the plate's rim, which is the cost of a profile arm. Same turns, face and reduced rule.
- Shape-swap fix (follow-up): the swap back to the short arm ran 12 percent into a lowering beat, by which time an eased arm was already sideways, so `fist-pump` showed a long fist sticking out horizontally near its end. The short arm now returns at the start of the lowering beat (the same rule serves victory, flex, wave, dance and shrug), and `side-point` shortens it when the arm starts down. Harness scenario `no long arm ... sideways while it lowers` samples every 5 ms and fails on the old timing.
- `float`: arms drift out 26 degrees, rise 10 px, bob 4 px with a head tilt. `oops-encourage`: a clearer flinch (5 degrees, squash) then a lift, same faces and timing rules. `fist-pump`, `victory`, `bow`, `think-chin`, `side-point` and the older clips were reviewed and left as they were.
- Durations: `MAX_MS` in `zorp_poses_harness.js` moved to flex 1,200 (was 950), shrug 1,200 (was 850), dance 2,000 (was 1,500); the react duration window is 700 to 1,500 ms, 2,000 ms for the `lesson_complete` dance. `dance` is still gated by the 7 s big-moment gap.

**Tests.** New harness scenarios `readability` and `side-point reads` (the wave floor is a swing of at least three cycles, a lean, a head tilt, the front layer and 1.0 to 1.2 s). `readability` (floors in the 64-unit viewBox, where 1 unit is 2.5 px at 160 px and 0.875 px at 56 px): dance sway at least 8 degrees with at least 5 side changes, hop at least 14 px, both arms at least 140 degrees, each foot lifted 3 px; flex arm at least 88 degrees and two chest pulses; shrug arms at least 28 degrees, head tilt at least 6 degrees, two lifts; victory and fist-pump arm at least 150 degrees and jump at least 12 px; every arm lifted 20 degrees or more is in the front layer and one track drives its back and front twins. Scenario `styleguide full-motion preview` (reduced and off both animate with the preview, anything but `full` changes nothing). `test_styleguide_motion_banner_and_preview_switch` (banner in all three sections, before the clip buttons; the switch is touched only by the styleguide script and the runtime).

**Budgets (2026-10-02).** `zorp-motion.js` 53,406 B of 56,000 (no raise). `zorp-poses.js` 30,185 B: cap raised 26,000 to 30,400, then to **33,200** (need plus about 10 percent; David authorised raising caps). Parts library 16,562 B: cap raised 16,000 to **18,200** (same rule). `motion.css` unchanged at 9,170 of 12,000. Page mascot bytes 31,137 of 36,000. Cache pins: `zorp-motion.js` v11, `zorp-poses.js` v4, `pages.css` v57, `styleguide.js` v9, `sw.js` `pb-v100` (`motion.css` untouched).

**Where to see the dance.** `lesson_complete` is the only reaction that dances. It fires once per lesson, when every subsection's Quick Check has been answered correctly on a lesson page (`lesson-progress.js` then calls `pbCelebrate.lessonComplete()`, remembered per lesson in `localStorage` under `lesson-progress:<level>:<subject>:<topic>:celebrated`). The first time ever, the Guide's "Lesson complete" reward panel opens and its Zorp plays `dance` (gesture in `guide-catalog.js`; the corner Zorp stays still because `react()` yields while the Guide is open). On later lessons the corner Zorp dances with the `love` face. Big clips keep a 7 s gap. For a quick look any time: `/styleguide`, section "Zorp poses and clips", buttons `dance` and `dance (trip)` (use the full-motion preview if the banner says reduced), or the Lesson_complete button of the answer-reaction row in "Zorp motion"; `/guide-preview` also has a lesson-complete reward.

### 6.9 How David previews each phase

1. **Primary (phone-friendly): the implementer attaches the snapshot sheets to every phase report.** `python scripts/zorp_gallery_snapshot.py --label phaseN [--compare baseline]` produces static PNG contact sheets with labels, light/dark and 56/128 px, plus filmstrips of clips at full and reduced motion. Optionally it also records a short `.webm` (Playwright `record_video_dir`). No server is needed to view any of it.
2. **Laptop:** run the app as usual (`Open Problem Bank.bat`, `http://127.0.0.1:5001`) and open `/styleguide#zorp-gallery`.
   - The styleguide is dev-only and always available on localhost (`app.py:5474-5483`). No login is needed, because the page sets `zorp_motion_demo`, which loads the runtime (`base.html:57`).
   - The gallery has buttons for every preset, pose, view and clip; a 0.25× slow-motion toggle; a silhouette toggle; and a motion-level simulator (system/reduced/off).
   - DevTools → Rendering → "Emulate prefers-reduced-motion" double-checks the OS path.
3. **Phone against the laptop (optional, home network only).**
   - Start with `FLASK_RUN_HOST=0.0.0.0` (read at `app.py:11700`) and **debug off**, then open `http://<laptop-LAN-IP>:5001/styleguide#zorp-gallery`.
   - The gate allows non-localhost hosts only when `SITE_URL` is unset or not `https://` (`app.py:5482-5483`). Check `.env` first.
   - Windows may ask for a firewall exception. Never do this on a school network.

---

## 7. Open decisions for David

| # | Decision | Options | Recommendation |
|---|---|---|---|
| D1 | How expressions are swapped | A: parts library `<template>` + clone into slots. B: `<use>` sprite. C: every variant inline in every instance. | **A.** Smallest page weight that still lets every part be animated. The Phase 1 budget smoke proves it. C would roughly triple the mascot bytes per page. |
| D2 | Does Zorp get eyebrows? | Yes, floating strokes, none on the resting face. No. | **Yes.** They provide most of the emotional range, and two current faces already use them (`buddy.html:103`, `:136-137`). Resting Zorp looks unchanged. |
| D3 | Where may "sad goo-goo eyes" appear? | A: gallery only. B: goo-goo eyes with a smile (`aww`) at positive moments, and frowning `sad` only in allowlisted Guide lore that resolves positively in the same step. C: anywhere. | **B.** You get the cute eyes widely without ever using sadness as pressure (std 13). |
| D4 | `streak_risk` face | Keep today's frown + flame (`buddy.html:131-133`). Change it to the upbeat `heads-up` (raised brows, soft smile, flame). | **Change it.** A frowning mascot next to "your streak is at risk" is exactly the streak-shaming the DPIA rules out (`DPIA.md:48`). |
| D5 | Canvas size | Keep viewBox 64×64 with overflow. Move to 80×80 like the kit. | **Keep 64.** Every pivot, overlay anchor, size rule and several smokes assume it. Raised fists and effects can overflow safely (`motion.css:4`). |

### 7.1 Decisions confirmed 2026-09-29

David chose every recommendation on 2026-09-29. Frozen like §2; a change needs David's explicit say-so and a dated note here.
- **D1: A.** Parts-library `<template>` cloned into per-instance slots (§4.2).
- **D2: Yes.** Floating-stroke brows; none on the resting face.
- **D3: B.** `aww` (goo-goo eyes + smile) at positive moments; frowning `sad` only in `NEGATIVE_ALLOWED` Guide lore that resolves positively in the same step.
- **D4: Change.** `streak_risk` swaps its frown for the upbeat `heads-up` look (raised brows, soft smile, flame): the art changes in Phase 1 (exempt from legacy pixel parity, shown side by side), the named `heads-up` preset lands in Phase 2, and the prompt mapping in Phase 5.
- **D5: Keep 64.** viewBox `0 0 64 64`, `overflow: visible`.

**Feature gate** (`python scripts/ops_cadence.py feature-gate`, 2026-09-29; `SECURITY_AND_GDPR.md` §6.1):
- Q1 new personal data: **no**. Presentation only; no stored field, no analytics.
- Q2 child more visible to others: **no**. Mascot is per-viewer; public-profile badges stay decorative kit stills.
- Q3 new third party: **no**. Hand-built SVG + WAAPI/CSS; no library/CDN.
- Q4 profile/rank/nudge: **yes**. Expressions react to pupil actions and sit beside buddy prompts (nudge-adjacent). Children's Code std 13: the §5 rules bind every phase (an expression never asks for anything; no negative preset in prompt/react/dismiss/idle/autoplay/notification contexts; D4 removes the streak-risk frown). Dated `docs/DPIA.md` review-log row in Phase 5 when expressions are wired into app moments. Phase 0 changes nothing pupil-visible.

---

## 8. Optional later (not in E8)

- Library as a cached route (`/zorp/parts.svg?v=N`), if page weight ever matters (§4.2).
- ~~Eyes follow the focused answer option or the hint panel (`lookAt(el)`). Only at full motion, never "watching" text entry.~~ Built 2026-11-08 (E10 phase 7, `static/js/zorp-around.js`, practice page only). The corner Zorp's pupils shift 2.2 by 1.6 units at most (CSS `translate` on `.buddy-pupil`, 220 ms) toward the option or input that takes focus, glance at the hint card when it appears (2.6 s, then back to the focused element), and return on blur. It moves on focus changes only: nothing follows the mouse or the typing. Full motion only (reduced and off keep the eyes still); re-applied after a face swap replaces the eye nodes.
- Zorp points at the hint after two wrong answers on one question (carried over from E7 §6).
- Seasonal idle variants (e.g. `float` in space week). Automatic only.
- New pose-kit tokens built with `zorp_rig.still()` (would change the 11-token pin deliberately).
- A pupil-facing expression or pose picker. Still deferred. (A cosmetics picker, the wardrobe, was built on 2026-11-08, E10 phase 6b; an expression or pose picker would need its own stored preference, a fresh gate and a DPIA touch.)

---

## 9. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Inline SVG bloat on every page | Per-instance cap (≤4,500 B, ≤70 elements) and per-page mascot cap (≤36,000 B / ≤6,000 B gzip) in `test_zorp_expression_smoke.py`. The library is only on pages that load the runtime. The fallback plan is a cached route (§8). |
| Busy, uncanny or over-animated Zorp | §3.10 limits: one fx family per beat, idle micro-actions no more than once per 6 s, holds ≥250 ms, stretch ≤12% at 56 px. Every phase gets a silhouette and 56 px review. David approves the contact sheets before the next phase. |
| Jank on low-end Chromebooks and phones | Only transform and opacity are animated. No path morphing, SMIL or animated filters. One `animate()` per part per clip. Pause when hidden or off-screen. The Phase 7 4× CPU-throttle pass has numeric targets. The drop-shadow filter is a known suspect (`chrome.css:759`). |
| `composite:'add'` or `commitStyles()` missing on an old browser | Feature-detect. The fallback is today's replace behaviour (snap to front), which still works. |
| Arm pivot drift when shapes swap | Pivot groups with parts drawn from (0,0) (§3.9). `test_arm_pivot_groups` checks this. |
| Test churn and stale pins (these have caused real CI failures before) | Each phase lists every pin it bumps. Changed assertions are edited in the same commit with the reason. Existing names are superset-only. Run the full smoke suite before asking David to commit. |
| Style drift between the live rig and the pose kit | Phase 6 moves kit faces onto the shared parts macros, with a pixel-diff guard. The body drawing stays pinned by the existing smoke. |
| Safeguarding regressions from later copy edits | Valence and `CONTEXT_MAP` checks run in the smoke suite on every future change, not just in E8. The rules also go into AI_HANDOFF rule 17. |
| Face allowlists drifting across three JS files | All consumers ask `pbZorp.hasExpression`. Local lists remain only as the no-runtime fallback. |
| Two mascots on screen with conflicting acting (corner plus decorative) | The existing decorative exclusion (`zorp-motion.js:622-624`) and PWA-banner hide rule (`chrome.css:739`) stay. Only one react target at a time. |
| Dark-mode contrast of new marks (blush, drops) | The gallery and snapshots render both themes every phase. Mascot-scoped colour properties can be tuned without touching `--brand-*`. |


---

## 10. How to use Zorp (for future developers)

Everything below is `window.pbZorp`, defined by `static/js/zorp-motion.js` and extended by `zorp-poses.js` (both load after the parts library and rig island on every page that has the runtime: `base.html`, authenticated pages, the Guide preview and the styleguide). Anonymous pages get a server-drawn Zorp only. Every call takes `{ el }` (the mascot or its host, bound on first use); without `el` it uses the first bound mascot.

**Data and art.** Faces, views and poses are data in `models/zorp_rig.py` (`CHANNELS`, `PRESETS`, `VIEWS`, `POSES`, `CONTEXT_MAP`, `VALENCE`) and art in `templates/partials/zorp_parts.html`; `zorp_rig.validate()` and the smokes check that they agree. The server draws one face with `buddy_mascot(look, face, view, facing, pose)`; the runtime clones parts from the inert `#pb-zorp-parts` template into the face slots.

| Call | What it does |
|---|---|
| `setExpression(nameOrChannels, opts)` | A preset name (`'happy'`) or channel ids (`{ eyes, brows, mouth, cheeks, fx }`, all-or-nothing). Returns `true` only if every part was drawn; `false` for an unknown name or a missing part. Animated swap at full motion, instant otherwise. |
| `setFace(name, opts)` | The legacy name for `setExpression(name)`; the 8 legacy faces stay valid forever. |
| `hasExpression(name)`, `expressions` | Is it a preset; the list of all 41 (31, plus the ten antics faces of section 11). |
| `valenceOf(name)`, `allowedIn(context, name)` | `'positive'`, `'neutral'` or `'negative'`; is the preset allowed in a `CONTEXT_MAP` context (`'guide'`, `'guide.lore'`, `'react.correct'`...). Prompt-like consumers must refuse negative presets. |
| `pose(name, opts)`, `poses`, `hasPose(name)` | Animate to a resting pose (18). Reduced and off: no limb moves, only `opts.expr`. |
| `turn(view, facing, opts)`, `views`, `viewOf(el)` | The pinch-turn between `front`, `three-quarter`, `side`, `back`, `back-glance`, facing `'r'` or `'l'`. Reduced: only with `opts.required`; off: stays front. |
| `play(name, opts)`, `clips`, `hasClip(name)` | One clip (`cheer`, `hop`, `wave`, `wobble`, `think`, `point`, `peek`, `sleep`, `fist-pump`, `victory`, `flex`, `shrug`, `bow`, `think-chin`, `dance`, `float`, `oops-encourage`, `turn`, `side-point`, `look-around`, and the CSS gestures `nod`, `wink`, `tap`, `shake`). Options: `face`, `thought`, `target`, `view`, `facing`, `speed` (below 1, dev only), `ifIdle`, `trip` (dance only, never from a reaction). Resolves `true` when it played. |
| `react(kind, opts)` | An app moment: `correct`, `wrong`, `streak`, `first_correct`, `milestone`, `lesson_complete`. Picks the clip and a positive face from the context map, with cooldowns and no stacking of big clips. Off when motion is off. Call this from product code rather than `play()`. |
| `idle(on, el)` | Switches idle life (breathing, blinks, glances, twitches, rare look-around) on or off for a mascot. Only does anything at full motion, on screen, with nothing else running. |
| `register(fn)`, `compileBeats`, `clipInfo`, `channelsOf`, `motionLevel()` | Extension and inspection hooks. |
| `say(target, text, { el, max, talk })`, `talk({ el, text, max })`, `hush(el)`, `isTalking(el)`, `talkPlan(text, { max })` | E9 Phase 1, from `static/js/zorp-talk.js` (loaded after `zorp-poses.js`; absent means plain text). `say` writes `target.textContent` synchronously, then the mouth flaps loosely along with the text for at most `max` ms (full motion only; `talk` resolves `false` at reduced and off, in a hidden tab, off screen, in the back view or in the quiz runner). Use it only at the moments in `docs/ZORP_CHARM.md` section 3.0 (Guide lines, the corner bubble, the welcome line), never for idle life or answer reactions. Always `hush` on close or dismiss. `talkPlan` is pure and returns `{ ms, frames, words }`. |
| `play(name, { cue: true })`, `react` plan, `pbSound.zorp(cue)` | E9 Phase 4. A beat may carry a `cue` (`jump`, `land`, `tada`). Only when the caller passes `cue: true` does the beat engine's `start()` schedule `pbSound.zorp(cue)` for that beat, so cues exist only at full motion. `pbSound.zorp` then applies the gate of `docs/ZORP_CHARM.md` 3.4.3: the pupil's `zorp_sound` is `celebrations`, a tap in the last 5 s, a visible page, not the quiz runner, 400 ms since any sound, one sequence per 7 s. Pass `cue: true` only for rewards and the Guide story (Guide reward and story panels, the welcome card tap, `first_correct`, `milestone`, `lesson_complete`), never for idle life, answer tones or autoplay. `{ force: true }` is for `styleguide.js` only. |

**Contexts and valence.** Every preset has a valence. `negative` presets (`sad`, `aww-teary`, `embarrassed`, `dizzy`) may appear only in the contexts that `NEGATIVE_ALLOWED` lists (Guide lore that resolves positively, Zorp's own slapstick, the styleguide), never in prompts, reactions, dismissals, idle life, autoplay or notifications. A clip may pass through a negative or neutral beat but ends positive or neutral. Blush and sweat are Zorp's own bashfulness, never a reaction to a wrong answer. Clips started from markup (`data-zorp-autoplay`) must be in `zorp_rig.AUTOPLAY_CLIPS`. The smokes enforce all of this; add a preset or a context by editing `zorp_rig.py`, then the parts, then the tests.

**Motion levels.** `full`: everything. `reduced` (OS setting or `data-motion="reduced"`): face swaps and colour pulse, no limb motion, no idle life. `off` (`data-motion="off"`): faces only. Every new clip needs a reduced variant (`reducedFace`) or is skipped there.

**Soft body (E9 Phase 2, 2026-10-04).** Every beat clip also drives a body scale at 40 percent of its squash and stretch, anchored at the feet, with the face, antennae and hat translating to stay seated (`g.zorp-ride`, `g.zorp-hatride`); real landings add a damped jelly, cheek bounce and antenna whip. `cheer` and `hop` are now beat clips (the legacy ones stay in `zorp-motion.js` as the fallback when `zorp-poses.js` is absent). Durations are unchanged, reduced and off do none of it, and `html[data-zorp-soft="off"]` is a dev A/B switch. `POSES_JS_MAX_BYTES` is 36,500 (dated entry in `docs/ZORP_CHARM.md` 2.1). See the Phase 2 build notes there.

**Talk, say, hush and cues (E9 Phases 1, 4 and 5).** `say(target, text, { el, max, talk })` writes the text first and synchronously, then the mouth flaps loosely along (at most 9 flaps a second, the plan from `talkPlan(text, { max })`, at most `max` ms, 2,000 ms ceiling); `talk({ el, text, max })` does the flapping alone and resolves `true` only when the plan ran to its end. Both are full motion only: reduced and off, a hidden tab, off screen, the back view and the quiz runner give `false` and leave the text as it is. `hush(el)` stops a talk at once and is idempotent; call it on every exit (close, advance, dismiss, a turn). Only one mouth talks at a time, a clip's `stop()` never ends a talk unless it puts the view back (a cut-short side-view clip), and any change of view does. A talk also ends when the motion level drops below full, whether from the OS setting or the `data-motion` / `data-motion-preview` attributes. The rule for callers: talk and cues only at the E9 moments of `docs/ZORP_CHARM.md` section 3.0 (Guide story, reward and tour lines, the corner bubble, the welcome line), text first, never for idle life or answer reactions, sound off by default and tap-gated. Dev preview: `/styleguide#zorp-charm` has the talk demo, the soft A/B, the cue preview and, since Phase 5, a six-button showreel in the order used by the class session of `docs/ZORP_EVALUATION.md`.

**Soft body, in short (E9 Phase 2).** The soft layer is on by default for every beat clip and needs nothing from callers. Do not animate the body, face or antennae yourself with `transform` while a clip may run (the clip owns them). New clips get it by being beat clips; `html[data-zorp-soft="off"]` (set only by `styleguide.js`) is the A/B switch. Tuning constants (`SOFT`, `JELLY`, `CHEEK`, `WHIP`) live at the top of `zorp-poses.js` and are listed, with ranges, in `docs/ZORP_EVALUATION.md` section 10.3.

**Costs and caps.** Only `transform` and `opacity` animate; one `animate()` per part per clip; no frame loops. Byte caps are named constants: the E8 ones in `scripts/test_zorp_expression_smoke.py`, the E9 ones in `scripts/test_zorp_charm_smoke.py`. The ledgers are `ZORP_EXPRESSIVENESS` §2.1 and `ZORP_CHARM` §2.1.

## 11. Antics: sillier faces, moves and where they play (2026-12-11)

**What and why.** David found Zorp "a bit overweight on sweetness and cuteness" and asked for a little wackiness. The plan is the Claude Doc "Zorp: more expressions and movements" (phases 0 to 4, all built on 2026-12-11, nothing committed); the Phase 0 sketch sheet is `docs/zorp_antics_sketches.html` (drawn by `scripts/zorp_antics_sketches.py`). David picked every face and move and option (a) for decisions Z1 to Z7: medium wackiness, the sugar diet, tap reactions, bot humour, generic physics gags, only two new sounds, and a small copy pass.

**Faces (Phase 1).** Ten presets in `models/zorp_rig.py`: jaw-drop, double-take, mischief (round eyes on purpose, never narrowed or slanted), side-eye, hyped, buffering, deadpan, googly, cross-eyed, startled, drawn from 21 new parts in `zorp_parts.html` (eye whites use `.zw`, the loading-ring eyes `.zorp-rg` turn only at full motion). `GAG_ONLY` (deadpan, googly, cross-eyed, startled) may appear only in `antic.*` contexts and the styleguide: never as a reaction to a pupil, a prompt, a reminder, a guide step or a stage. The sugar diet: joy has no rosy cheeks, happy left `react.correct`, love left the lesson-complete moment (grin), milestones use jaw-drop instead of aww, thanks gets a wink; hearts, goo-goo eyes and tears stay for the 100-day streak, lore and story.

**Moves (Phase 2).** `static/js/zorp-antics.js` adds double-take, drumroll, robot-dance, moonwalk, spring-boing, zoom-by, zero-g, sneeze, static-zap, bonk, hat-flip, the tap clips giggle, googly-shake and deadpan-stare, and the AI helper's `buffer` loop with `buffer-done`. Each is a beat clip of zorp-poses.js (`pbZorp.beatClip`) plus optional tracks of its own: antennae (`a`), root and shadow opacity (`o`, `sh`) and a flipping hat (`h`; only the mortarboard, toque, beanie and crown, `FLIP_HATS`; `pbZorp.canFlipHat(el)`). The table `ANTIC_CLIPS` gives each move its face context and reduced-motion face. Every move ends standing on a positive face and lasts under 2 s (`ANTIC_MAX_MS`); hat-flip is skipped with reduced motion; `buffer` stops on `stop()` or after 30 s. zero-g turns about the body's centre by offsetting the root (it pivots near the feet) and replaces the shadow's own track (its counter-lift would stretch the root's box and move the pivot). Cues: the robot dance beeps and the spring boings (`sound.js`), only when the caller passes `cue`.

**Wiring (Phase 3).** `zorp-antics.js` loads from `base.html` with the other Zorp files. Limits and lists: `ANTIC_LIMITS` (gag wait 40 s, gag gap 10 minutes in sessionStorage, tap cooldown 1.5 s, tap run 4 s), `QUIET_PAGES` (profile, topic list; the home page holds practice), `GAG_CLIPS`, `TAP_SMALL`, `DANCES`, `ANSWER_RUN`.

| Moment | What plays |
|---|---|
| Correct answers in a row (`celebrate.js` `answerRun`, passed to `react()` as `opts.run`) | spring-boing at the 3rd, zoom-by at the 5th; otherwise as before |
| Milestone reaction | double-take where it was flex (wave as before) |
| Lesson complete (corner dance) | dance, robot-dance, moonwalk in turn (`pb-zorp-dance` in sessionStorage) |
| Quiz and Quick Test results (`zorp-around.js`) | drumroll while the ring waits, then double-take at 90 % or more |
| Badge stage | topic_master and subject open with a double-take |
| AI helper waiting (`zorp-around.js`) | buffer, then buffer-done |
| Tours | compete.challenges: mischief; sp.aiexplain: side-eye |
| Tapping the corner Zorp's body | one reaction every 1.5 s; a run builds to bonk (5th; googly-shake away from quiet pages) and deadpan-stare with the line "I’m a bot, but that tickles." (10th) |
| Quiet pages | one gag after 40 s without input; one a page view, one every 10 minutes; full motion only; never under a bubble, dialog, tour, coach or menu; never a sound |

The react hook in `zorp-antics.js` wraps `pbZorp.reactPlan(kind, now, true)`; `zorp-motion.js` hands it the caller's options. Only the corner Zorp's `.buddy-body` takes a tap (pointer-events set inline); the face box stays click-through.

**Accessibility pass (Phase 4).** Reduced motion: every move shows its still face (hat-flip nothing), gags never play, the buffer shows its face without the jitter and the rings stand still (CSS, also for `data-motion="reduced"` and `"off"`); off: taps do nothing. No flashing: the only opacity changes are zoom-by's fade out and in and zero-g's hidden shadow, two changes each, under three a second; the ring turn is rotation only; nothing blinks. Screen readers hear nothing new: every mascot is `aria-hidden`, the tap line is an `aria-hidden` toast, no live region, role or focusable element is added, and taps are a pointer-only extra with no function behind them.

**Copy (Z7).** Eight new lines, all through the voice lint: the tap line, two streak rewards (7 and 30 days), the lesson-complete reward, two moments (another lesson done, welcome back), the top results band and the wardrobe's "Until you save" note.

**Tests.** `scripts/test_zorp_antics_smoke.py` (the file, its cap, the table, the limits, the safety and accessibility rules, these docs), the "antics" and "antics wiring" scenarios in `scripts/zorp_poses_harness.js` (run by `test_zorp_poses_smoke.py`), `test_antics_phase1` in `scripts/test_zorp_expression_smoke.py`, and the voice lint (`extract_antics_copy`). Budgets: ledger entries in `docs/ZORP_CHARM.md` 2.1.

**Adding a move.** Add the clip to `zorp-antics.js` with `clip({ reduced, beats, a, o, sh, h })`, ending on a standing beat with a positive face; add its row to `ANTIC_CLIPS` (context and reduced face) and its faces to that context; the harness scenarios then check it.
