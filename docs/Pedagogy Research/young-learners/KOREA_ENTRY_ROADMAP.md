# Korea 7-13 Entry — Build Roadmap

Status: v1 — 2026-07-05. Strategy decided by the human; build items from `ENGINE_DELTA.md` §2.
Owner: Product + Engineering

## Strategy record (2026-07-05)

- **Korea entry is the priority.** US schools are on summer break, so US school-integration
  work is deprioritized for the season.
- **Entry wedge: ages 7-13, elementary conversation-academy segment** (per ENGINE_DELTA §4 —
  modulation work on the live engine, evidence directly on-population).
- **Track B (KR market/regulatory research) DEFERRED by decision:** legal/regulatory risk is
  addressed after the product is built; a good product with a good compliance policy carries
  the legal posture. Product first.
- **4-6 (kindergarten) stays a separately-gated program** — not riding along implicitly.

## Build items (D1-D8, from ENGINE_DELTA §2)

| # | Item | Status |
|---|---|---|
| D1 | Proficiency-gated feedback direction (recast-first below the floor; YL12) | **LIVE — CUT OVER 2026-07-05** (rev `lingual-app-00100-mwn`, `PEDAGOGY_ENGINE_PROFICIENCY_GATE=1`, cloudbuild default `'1'`). Pure `pedagogy/proficiency_gate.py` + reader `practice_analytics.compute_student_proficiency_gate` + route/stance threading; 1725 backend tests OK. Gated behavior is prompt-internal (not headlessly observable) — unit-proven; burn-in via KR voice dogfooding. Rollback `--update-env-vars PEDAGOGY_ENGINE_PROFICIENCY_GATE=0`. |
| D2 | Task-complexity cap + 8-10 turbulence scaffold fallback | **LIVE — CUT OVER 2026-07-05** (rev `lingual-app-00104-rd6`, `PEDAGOGY_ENGINE_COMPLEXITY_CAP=1`, cloudbuild default `'1'`). Pure `pedagogy/task_posture.py`; cap key = D1-gated OR profile age≤12 (`ProficiencyGate.age_years`, compare=False evidence field — catches assessed non-novice children per YL19; zero extra reads); coordination-cap + turbulence-fallback stance lines both surfaces + `follow_up_pressure` 'high'→'balanced' form cap; 1797 backend tests OK; codex-reviewed (one finding adjudicated: preview honesty key dormant, same as D1). Spec: `docs/superpowers/specs/2026-07-05-pedagogy-yl-complexity-cap-design.md`. See LIMITATIONS (bbb). |
| D3 | Scripted-read / repeat-after task family (ASR reliability lever) | **LIVE — CUT OVER 2026-07-05** (rev `lingual-app-00102-vbl`, `PEDAGOGY_ENGINE_SCRIPTED_TASKS=1`, cloudbuild default `'1'`, Alembic 0004 on prod). Fifth `task_type` + the builder's first practice-format radio (manual/source flows; Canvas v1-excluded); target expressions are the script; prod-verified end-to-end (create → PG CHECK → plan-preview `scripted_practice`). Spec: `docs/superpowers/specs/2026-07-05-pedagogy-yl-asr-posture-scripted-family-design.md`. See LIMITATIONS (zz). |
| D4 | Child ASR posture: age/context-conditioned confidence thresholds + no-identical-reprompt retry | **LIVE — CUT OVER 2026-07-05** (same rev, `PEDAGOGY_ENGINE_ASR_POSTURE=1`, cloudbuild default `'1'`). Invariant-4 baseline line in ALL voice prompts (first live implementation) + gated YL34 retry posture + promote-back +1 + chip caution (rides the D1 gate; zero extra prompt-path reads). Prompt-internal — burn-in via KR voice dogfood. See LIMITATIONS (aaa). |
| D5 | Erasure-aware feedback honesty (whisper LM-erasure; debrief/analytics caveats + measure our erasure rate) | **LIVE — CUT OVER 2026-07-05** (rev `lingual-app-00108-4qx`, `PEDAGOGY_ENGINE_ERASURE_HONESTY=1`, cloudbuild default `'1'`). Debrief caveat (session+roll-up, zero frontend) + pure `pedagogy/erasure_meter.py` blind-recast meter in the realized preview + offline TTS known-error eval. **Q3 MEASURED on the live path: preservation 79.2% on adult TTS (~21% erasure floor; third-person -s class erased 4/5 incl. fabricated past tense); 62.5% of injected errors invisible to analytics end-to-end; meter confirmed conservative (recast-marker recall bound).** 1849 backend tests OK; Opus review READY-TO-MERGE (codex stalled). Spec: `docs/superpowers/specs/2026-07-05-pedagogy-yl-erasure-honesty-design.md`. See LIMITATIONS (ddd). |
| D6 | Session shape as a band parameter (length/pacing; task repetition lever) | **LIVE — CUT OVER 2026-07-05** (rev `lingual-app-00106-z6w`, `PEDAGOGY_ENGINE_SESSION_SHAPE=1`, cloudbuild default `'1'`). Pure `pedagogy/session_shape.py`; AGE-ONLY key (`age_years` 1-12 — narrower than D2 by design; assessed-novice adults NOT shaped); 3 session-arc stance lines both surfaces + default-template unbounded-close form-swap ("Close only after… success criteria" → bounded warm close on partial success); 12-16-turn anchor is a heuristic, checkable against `student_turn_count` telemetry; approach B (runtime wrap nudge) deferred pending dogfood evidence. 19 new tests, suite 1816 OK; Opus review READY-TO-MERGE (codex auth-blocked). Spec: `docs/superpowers/specs/2026-07-05-pedagogy-yl-session-shape-design.md`. See LIMITATIONS (ccc). |
| D7 | Engagement-mechanics audit (completion framing yes; streaks/guilt/time-pressure no) | **DONE 2026-07-06.** Audit verdict: product already clean at the mechanic level (no streaks/timers/guilt characters/leaderboards). Fixed the copy-level violations (streak-calendar promise, orphaned `app.dashboard.stats.*` reward keys, WordMatch/FlashcardFlip points-currency framing, dead notification-nudge toggles) and codified the guardrail in `frontend/CLAUDE.md`. No flag (copy-only). Spec: `docs/doperpowers/specs/2026-07-06-pedagogy-yl-engagement-audit-design.md`. |
| D8 | Teacher-scaffolding posture (assignment/recycling over free-practice for this market) | already the product's shape; keep |

## Pilot prerequisites (before ANY minor-focused pilot)

- [x] **DONE 2026-07-05** — Voice-consent gate restored (`compliance._compute_voice_allowed` +
      `build_voice_block_reasons` revert `c8f86d1`). Voice now requires the student's own grant
      and an explicit guardian revoke always blocks; the 3 skipped voice-block route tests are
      re-enabled. Note: `auto_grant_voice_consent_for_pilot` still grants on enrollment (pilot
      onboarding posture) — revisit for PIPA under-14 in L4/Track B. See LIMITATIONS
      "Voice-consent gate RESTORED".
- [x] **DONE 2026-07-05** — VoiceConsentPage Korean strings shipped (~28 keys,
      `compliance.voiceConsent.*`, EN byte-identical fallbacks). User released the counsel hold
      per the product-first decision; copy stays machine-drafted pending counsel (LIMITATIONS ss).

## D1 design decisions (recorded)

- **Gate keys on proficiency, age as conservative proxy** (engine §7: proficiency primary):
  assessment level string > assessment stage (band-scale-aware, novice = stage ≤2 of 10 /
  ≤1 of 5) > profile age ≤12 absent assessment > ungated. Adults without assessment stay
  ungated; school students without assessment or profile age render unchanged (conservative).
- **Bounded nudge, not silencing:** correction still happens; only its FORM changes (recast +
  model-and-retry escalation instead of metalinguistic self-repair prompting). Overrides
  `recast_default=False` teacher setting deliberately — YL12's evidence is about the form.
- **L8 honesty:** when gated, the teacher plan-preview shows `proficiencyGated: true` + source.
- **When gated it applies to ALL assessed-novice learners, not only children** — consistent
  with F5's own direction (prompts favor *higher* proficiency). Noted for cutover comms.
- Deferred from D1 v1 (each a follow-up seam): threading the gate into S3.2 coach-chip prompts
  and S3.3 promote-back thresholds; snapshotting the gate into `analysis_state`; an
  input-regime (semi-immersion vs academy) dimension — segment data does not exist yet.

## Next after D1 cutover

Order by leverage per ENGINE_DELTA: ~~D4+D3 (ASR posture + scripted family — the child-voice
reliability pair)~~ **DONE 2026-07-05**, ~~D2 (task caps)~~ **DONE 2026-07-05** (pulled ahead
of D6 by human decision), ~~D6 (session shape)~~ **DONE 2026-07-05**, ~~D5 (erasure
measurement feeds the 4-6 feasibility decision)~~ **DONE 2026-07-05 — measured: 79.2%
preservation on adult TTS, erasure concentrated in third-person -s; the 4-6 feasibility
input now has a real floor number**, ~~then D7 (product audit)~~ **DONE 2026-07-06 (no flag —
copy-only; guardrail codified in frontend/CLAUDE.md)**. Add a LIMITATIONS entry at each cutover.

**D-series complete (D1-D7 shipped; D8 was already the product's shape).**

## Burn-in (DONE 2026-07-06)

Voice dogfood burn-in of the prompt-level slices ran on prod (3 TTS-injected sessions,
gated-vs-control design, en-US bed): **D1 PASS / D2 PASS with live gated-vs-ungated
contrast / D4 PASS (tutor surface) / D6 PASS (core) / D3 PARTIAL (vary stage suppressed)**.
Full protocol, persisted-transcript evidence, and ranked findings F1-F5:
`BURN_IN_2026-07-06.md`. Follow-up queue from the burn-in, by value:

1. **F1** erasure-aware `suggestedNext` (debrief recommended "advance difficulty" off
   erased-error analytics) + chips must not quote ASR text as verbatim learner words.
2. **F2** thread the proficiency gate into S3.2 chip selection (metalinguistic chips
   reached a gated 10-year-old 4× in 17 turns — D1's deferred seam, now evidence-backed).
3. **F3** scripted template: welcome on-pattern variation at the vary step; chip
   exact-match only during repeat; drop "slow it down" on success turns.
4. **F4** heuristic metrics score garble turns (analytics-side invariant-4 gap).
5. **F5** expression-hit matcher punctuation normalization.

Remaining for this market beyond the follow-ups: real-child voice dogfooding by humans
(TTS cannot exercise child acoustics — WER/erasure numbers stay best-case), and the
separately-gated 4-6 feasibility decision (D5's erasure floor is its input).
