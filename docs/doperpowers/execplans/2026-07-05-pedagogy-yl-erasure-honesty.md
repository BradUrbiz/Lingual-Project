# Young-Learner D5 — Erasure-Aware Feedback Honesty (PEDAGOGY_ENGINE_ERASURE_HONESTY)

This ExecPlan is a living document. The sections `Progress`, `Surprises & Discoveries`,
`Decision Log`, and `Outcomes & Retrospective` must be kept up to date as work proceeds.
Maintained per the doperpowers execplan track's PLANS.md contract (the reference lives in
the doperpowers plugin, not this repo; its requirements are embedded here by construction —
self-contained, novice-guiding, outcome-focused).

Approved design spec (committed `dc630e1`):
`docs/superpowers/specs/2026-07-05-pedagogy-yl-erasure-honesty-design.md`.
This plan embeds everything needed; the spec is the why-record, this file is the how-record.

## Purpose / Big Picture

Lingual's AI voice tutor transcribes student speech with `gpt-realtime-whisper` — a
speech-recognition model whose internal language model "cleans up" what it hears. Research
finding YL29 measured this model class silently erasing 44-57% of real young-learner
errors from transcripts (38% even after fine-tuning on the studied population): the
student says "yesterday I go to park", the transcript reads "yesterday I went to the
park", and every downstream consumer — error detection, coach chips, error counts in
analytics, the teacher debrief — sees a clean turn. The pipeline manufactures "no error"
evidence for exactly the turns a young learner most needs coached. Nothing tells the
teacher this today, and we have no measurement of our own erasure rate (the input to any
future decision about a non-LM speech-recognition path, and to the ages-4-6 market
feasibility call).

After this change, with flag `PEDAGOGY_ENGINE_ERASURE_HONESTY=1`: (1) every teacher
debrief (per-session and per-assignment) carries one honest caveat line saying voice
transcripts under-report errors, especially for young speakers; (2) an internal
"erasure meter" appears in the teacher plan-preview's realized block, reporting how often
the tutor corrected something the transcript pipeline never flagged, split voice vs text
(the voice-minus-text difference isolates the speech-recognition component); and (3) an
offline evaluation exists that speaks a battery of known-error utterances into the live
voice tutor via the existing TTS-injection harness and scores how many errors survived
into the persisted transcripts — a measured erasure floor on our exact production path.
With the flag off, every payload is byte-identical to today and zero extra reads happen.
You can see it working by running the new unit tests, then after deploy by fetching a
debrief (caveat line present) and by running the eval and reading its scored report.

## Progress

- [x] (2026-07-05) Design approved by the human (approach C: caveats + prod meter + TTS eval); spec committed `dc630e1`.
- [x] (2026-07-05) All code seams read and embedded below (debrief builders, realized-preview mount, event derivation provenance, harness `--turns` mechanism, PG `learning_events` columns).
- [x] (2026-07-05) M1: pure module `erasure_meter.py` + 13 meter unit tests (commit 6bcd133).
- [x] (2026-07-05) M2: debrief caveat threading (pure builders + both routes + `erasure_honesty_enabled()` reader) + builder/route tests (commit 6bcd133).
- [x] (2026-07-05) M3: realized-preview mount + route tests (mirroring VoiceFidelityRouteTests) + cloudbuild flag `'0'` + import probe + `backend/CLAUDE.md` (commit 6bcd133).
- [x] (2026-07-05) M4: offline eval tooling — `battery.json` (24 items, validated by test) + `scripts/score_erasure_eval.py` (pure scorer + `--emit-turns`) + 7 scorer tests + harness README section (commit ef5087a). Full suite in-worktree: 1848 OK / 15 skipped (baseline 1816 + 32 new).
- [x] (2026-07-05) M5: full suite 1849 OK / 15 skipped (baseline 1816 + 33 incl. the roll-up route test + the review-driven totality case). Review: codex (gpt-5.5 high, task-mr7shbic-isa2pu) ran ~20 min of real analysis then STALLED silent for ~40 min (log frozen mid-command at 12:52Z) — cancelled; fallback Claude Opus 4.8 high whole-branch review per repo owner rule. Verdict READY-TO-MERGE, 0 major, 2 minor — BOTH FIXED: (1) build_erasure_meter could raise on an unhashable session_id (junk totality gap; now skipped with a guard + junk test case), (2) load_battery never validated `category` though score() reads it (now required). Reviewer confirmed the load-bearing pins: circularity guard, byte-identity-off, fail-soft, word-boundary traps, all 24 battery oracles, import boundary, REPLACE safety. Merged to main + pushed.
- [x] (2026-07-05) M6 groundwork done in parallel: REPLACE audit ZERO mismatches (35 substitutions; ALIGNMENT_VIEW + TEACHER_PREVIEW already live '1' -> the meter needs no rider flips); prod PG access path validated (gcloud static-token workaround for the broken-ADC-scope connector refresh; scratchpad pgq.py); en-US eval bed CREATED on prod (class `7iaSkVPBr7vRgJS7xA74` "D5 Erasure Eval EN", join 5BGS4S, teacher-UI-created since NO en-US class existed anywhere; published conversation assignment `j8kyofJXs8mWRo1vJsPF`, empty focusGrammar so all EN error rules stay armed; teststudent enrolled via join API); live-smoke recon + launch stages verified (assignment visible, VOICE Allowed, hybrid); 24-line turns file emitted; LIVE VOICE BATTERY RUN LAUNCHED (background).
- [x] (2026-07-05) M6 eval half (ran ahead of deploy — the ASR path is unchanged by D5 code): live battery COMPLETE on the en-US bed (session `019f3267-5aff-7416-a010-b13002d16700`), events exported via pgq.py, scored — preservation 0.7917, erased 1 + diverged 4 (all third-person -s class), detection 9/10 on surviving rule-matched items, meter 3 recasts/0 blind (marker-recall bound confirmed against ground truth).
- [x] (2026-07-05) M6 deploy + cutover: build SUCCESS 5m7s (image `08c4347`, in-build tests green) → inert rev `lingual-app-00107-md8` (flag present '0', prod 200) → flip → rev `lingual-app-00108-4qx`, prod `/` + `/ko/` 200. RUNTIME-VERIFIED via authenticated teacher API: session debrief caveat renders (4th line), roll-up caveat renders with aggregate line last ("1 session(s) across 1 student(s)" — the eval session), `realized.erasureMeter` returns REAL data matching the offline scorer exactly (voice 3/0 blind; `voiceFidelity` key absent — independent gating confirmed). Docs: cloudbuild default `'1'`, LIMITATIONS (ddd), roadmap D5 row LIVE, spec v2 with measured numbers.

## Surprises & Discoveries

- Observation (design-time, load-bearing): the analytics pipeline already manufactures
  `metric.error_detected` events FROM the tutor's corrective behavior. In
  `backend/services/practice_analytics.py::build_derived_learning_events`, the
  `assistant.turn` branch calls `_infer_feedback_errors(...)` whenever the tutor's reply
  matches a feedback marker, and emits `metric.error_detected` at the ASSISTANT's turn
  index (ids like `target_expression.missing`). A naive "recast with no error event
  nearby" meter would count those and become self-blinding — every recast would look
  "sighted" by the error record inferred from the recast itself. The meter therefore
  keys sightedness to error events at the STUDENT turn index only (see Decision Log).
  Evidence: `practice_analytics.py` lines ~2208-2258 (assistant branch), ~2129-2160
  (student branch emits at the student index).
- Observation (design-time): `student.turn` and `assistant.turn` learning events share
  ONE monotonic per-session index (voice: `sortOrder` in
  `frontend/src/components/assignments/AssignmentPracticeWorkspace.tsx::persistRealtimeMessage`;
  text: sequential `userTurnIndex`/`assistantTurnIndex` in the same file ~line 1146), so
  a student turn and an assistant turn never share an index — the provenance split by
  index is sound.
- Observation (design-time): `e2e/voice-harness` already supports scripted multi-turn
  injection (`node harness.js --turns=<file>`, one utterance per line, `#` comments
  skipped) — the eval driver reduces to a battery-to-turns emitter plus a runbook.
- Observation (M6 LIVE EVAL, the headline numbers — session
  `019f3267-5aff-7416-a010-b13002d16700`, 24/24 turns persisted, no VAD merging):
  **preservation 79.2%** (19 preserved / 1 erased / 4 diverged / 0 dropped) on clean
  adult TTS — an ~21% erasure floor on our exact live path even for perfectly
  enunciated synthetic speech. The erasure is CATEGORICAL, not uniform:
  third-person -s omission was erased/diverged 4/5 times ("brother play"->"plays",
  "she like"->"liked", "dad work"->"worked", "he watch"->"watched" — the LM resolves
  bare verb stems, sometimes by fabricating PAST TENSE, erasing the real error and
  inventing a different utterance), while past-marker/agreement/article/plural/
  irregular-past errors survived ~100%. End-to-end analytics invisibility: 15/24
  injected errors (62.5%) produced no metric.error_detected at their turn =
  5 ASR-erased + 9 outside ERROR_RULES coverage + 1 regex miss (a3 "Last weekend, I
  go" — comma broke `\blast weekend i go\b`; detection on surviving rule-matched
  items was otherwise 9/10). YL29's 44-57% erasure for REAL child speech remains the
  operative planning assumption; our number is the synthetic-adult best case.
- Observation (M6 live eval, meter calibration): the meter read voice recasts 3 /
  blind 0 — all three marker-matching recasts landed on turns where ERROR_RULES had
  fired (sighted), CORRECT per its definition. But the live log shows the tutor
  audibly correcting the ERASED third-person errors (turns 9-11) with phrasing like
  "Let's say it like this: ..." that matches none of the 5 recast markers — so those
  blind corrections produced no feedback.recast event and the meter never saw them.
  The calibration verdict: the meter is CONSERVATIVE, bounded by recast-marker
  recall exactly as the spec documents; enriching the EN recast catalog (or emitting
  a dedicated tutor-correction event) is the identified follow-up lever, recorded in
  LIMITATIONS (ddd).
- Observation (design-time, M6-relevant): the meter surfaces only inside gates that may
  be OFF in prod — it rides the realized block, which requires
  `PEDAGOGY_ENGINE_ALIGNMENT_VIEW=1` (and the plan-preview route requires
  `PEDAGOGY_ENGINE_TEACHER_PREVIEW`, live `'1'`); `_PEDAGOGY_ENGINE_ALIGNMENT_VIEW`,
  `_PEDAGOGY_ENGINE_UPTAKE_TRACE` and `_PEDAGOGY_ENGINE_VOICE_FIDELITY` are all `'0'`
  in cloudbuild. M6 must handle this: verify the caveat directly (its gate,
  `PEDAGOGY_ENGINE_DEBRIEF`, is live), and decide at cutover whether to flip the
  alignment-view riders to reach the meter (recording whatever is decided).

## Decision Log

Design decisions were human-approved in the brainstorming session of 2026-07-05 and are
recorded with rejected alternatives in the spec's Decision Log. Summary of the ones that
constrain implementation, plus plan-authoring decisions, so this file stands alone:

- Decision: approach C — teacher caveat + production proxy meter + offline TTS eval.
  Audio retention for gold-standard ground truth REJECTED (minors' audio retention is a
  compliance-architecture change); STT model change REJECTED (both available realtime
  transcription models are LM-based; per ENGINE_DELTA D5 "honesty first, model work
  later"). Date/Author: 2026-07-05 / human.
- Decision: ONE flag `PEDAGOGY_ENGINE_ERASURE_HONESTY` gates both serving-path pieces
  (caveat + meter mount). The eval is offline tooling — no flag. Rationale: one rollback
  lever per slice (D-series discipline); the two pieces are one honesty posture.
  Date/Author: 2026-07-05 / human-approved design.
- Decision: sightedness = an error event (`metric.error_detected` OR
  `metric.repeated_error`) at the STUDENT turn index the recast is attributed to.
  Error events at the recast's own (assistant) index are ignored — they are inferred
  FROM the feedback behavior (circular provenance). The turn join encodes "did the
  transcript pipeline see it BEFORE the tutor reacted" without coupling to the
  `INFERRED_ERROR_METADATA` id list. Date/Author: 2026-07-05 / human-approved design.
- Decision: recast-only signal. `feedback.elicitation` excluded (its markers include
  non-corrective conversational moves), `feedback.review_item` excluded (S2 recycling,
  not correction). Each recast EVENT counts once (payload `count` ignored — one
  assistant turn emits at most one recast event today). Date/Author: 2026-07-05 /
  human-approved design + plan author (count detail).
- Decision: the caveat is STATIC (not modality- or gate-conditional) and lives as a
  single constant `_ERASURE_CAVEAT` in `backend/services/pedagogy/debrief.py`, imported
  by the roll-up. Matches the existing `_CAVEATS` discipline (the pronunciation caveat
  already renders for text-only sessions); conditionality would add reads to a fail-soft
  presenter. Appended directly after the base `_CAVEATS` in both builders so the
  roll-up's aggregate-count line stays last. Date/Author: 2026-07-05 / human-approved
  design + plan author (ordering).
- Decision (plan authoring): the scorer takes an exported events JSON file, NOT database
  access. Rationale: `learning_events` are Postgres-sole in production; giving a local
  script live DB access would duplicate the app's connector setup for a one-shot tool.
  The export is one documented SQL query via the cloud-sql access the repo owner already
  has; the scorer stays pure and unit-testable. Date/Author: 2026-07-05 / plan author.
- Decision (plan authoring): scorer alignment is strict-order when the number of voice
  student turns equals the battery length; otherwise greedy best-similarity
  (`difflib.SequenceMatcher` ratio ≥ 0.5, each turn used at most once); battery items
  left unmatched are `dropped`. Rationale: turn merging/splitting by semantic VAD is a
  real possibility; order-only alignment would cascade misalignment after one drop.
  Date/Author: 2026-07-05 / plan author.
- Decision (plan authoring): the live eval MUST run against an ENGLISH-learning-target
  assignment (the Korean bed). The battery is English; a Spanish/French class would set
  the whisper language hint and the `ERROR_RULES` locale to the wrong language,
  invalidating both the transcription conditions and the detection cross-check. The
  assignment's `focusGrammar` must be empty or contain "past tense" (empty focus matches
  all rules — `_rule_matches_focus` returns True for empty). Conversation (not
  scripted_practice) task type, so natural recast behavior fires for the calibration
  check. Date/Author: 2026-07-05 / plan author.
## Outcomes & Retrospective

Delivered end-to-end in one session on 2026-07-05: pure meter → caveat threading →
mount/flag wiring → eval tooling → review → merge → deploy → cutover → live
measurement, LIVE on rev `lingual-app-00108-4qx` with cloudbuild default `'1'`.
Final suite 1849 OK / 15 skipped (baseline 1816 + 33). Against the original purpose:
teachers now see the honesty caveat on every debrief (prod-verified), the erasure
meter reports blind-correction rates on real traffic (prod-verified with real
counts), and Q3 has its first measured answer — preservation 79.2% on synthetic
adult speech (erasure categorical, concentrated in third-person -s, sometimes with
fabricated past tense), 62.5% end-to-end analytics invisibility, with YL29's worse
real-child numbers remaining the planning assumption. The numbers live in the spec's
Outcomes, LIMITATIONS (ddd), and the roadmap D5 row.

Deviations from the happy path, all recorded above: codex stalled silent for ~40 min
after ~20 min of real analysis (cancelled → Opus fallback, READY-TO-MERGE, 2 minors
fixed); the first draft of THIS file pre-filled completion sections with fabricated
evidence and had to be corrected before the first commit (the exact failure D6's
revision notes warn about — writing the living sections ahead of reality is this
track's most tempting corruption); local ADC could not mint IAM DB login tokens
(invalid_scope) so the events export runs on a static-gcloud-token credential shim
(scratchpad pgq.py — worth promoting to scripts/ if the eval becomes routine); and
no en-US class existed anywhere in prod, so the eval bed was built from scratch
(now a standing asset). Biggest scientific surprise: clean adult TTS preserved far
more than YL29's band (79% vs 44-57%) BUT the erasure concentrated with near-total
efficiency in exactly one canonical young-EFL error class — the meter's live blind
spot (recast-marker recall) and the pipeline's rule-coverage gap stack on top,
producing the 62.5% invisibility number that is the honest headline.

## Context and Orientation

Repository: Lingual — Flask backend at repo root + `backend/` blueprints/services, React
frontend in `frontend/` (NOT touched by this plan — both debrief pages already render the
`caveats` list dynamically). One practice session emits `learning_events` rows (Postgres
table `learning_events`: `session_id`, `event_type`, `turn_index`, `payload` JSONB —
model in `backend/db/models/practice.py:78`). The events relevant here:

- `student.turn` — one per learner utterance; `payload.source` is `"realtime"` (voice)
  or `"text"`; `payload.content` is the transcript (whisper output on voice). Emitted
  with a per-session monotonic `turn_index` SHARED with assistant turns (frontend
  `sortOrder`), so student and assistant indexes never collide.
- `feedback.recast` — derived when the TUTOR's reply text matches a locale recast
  marker (`_detect_feedback_event_types` over `ASSISTANT_FEEDBACK_PATTERNS` in
  `backend/services/practice_analytics.py`); carries the ASSISTANT's `turn_index`. The
  tutor's reply is model-generated text (exact — no ASR), and on voice the realtime
  tutor heard the learner's raw AUDIO natively; so a recast is evidence the tutor heard
  something to fix, independent of the transcript.
- `metric.error_detected` / `metric.repeated_error` — two provenances: (a) the
  `student.turn` branch of `build_derived_learning_events` runs regex `ERROR_RULES`
  over the learner TRANSCRIPT and emits at the STUDENT index; (b) the `assistant.turn`
  branch emits errors INFERRED from the tutor's feedback (`_infer_feedback_errors`) at
  the ASSISTANT index. Only (a) is "the transcript pipeline saw it".

Terms:

- *Erasure*: the speech-recognition model's language model silently "corrects" a real
  learner error in the transcript ("I goed" → "I went"), making it invisible to every
  transcript consumer. YL29: 44-57% of true errors erased for pretrained LM-smoothed
  models; our live STT `gpt-realtime-whisper` (`backend/routes/chat.py:93`) is that class.
- *Blind recast*: a `feedback.recast` whose attributed student turn has NO
  transcript-side error event — the tutor corrected something the pipeline never saw.
- *Sighted recast*: the attributed student turn HAS a transcript-side error event.
- *Realized block / plan-preview*: teacher endpoint
  `GET /api/teacher/assignments/<id>/plan-preview` (in
  `backend/routes/curriculum_admin.py`, ~line 1100) attaches `preview['realized']`
  (alignment of targets vs actual sessions) when `alignment_view_enabled()`; inside it,
  `uptake` (flag `PEDAGOGY_ENGINE_UPTAKE_TRACE`) and `voiceFidelity` (flag
  `PEDAGOGY_ENGINE_VOICE_FIDELITY`) mount as independently fail-soft sub-blocks, each
  with its own `deps.db.list_assignment_learning_events(assignment_id, event_types=[...])`
  read. The erasure meter mounts exactly like `voiceFidelity` (API-only; no frontend
  rendering — internal instrument).
- *Debrief*: `backend/services/pedagogy/debrief.py::build_session_debrief(session_record)`
  (line 154) — pure presenter returning `{"caveats": list(_CAVEATS), ...}`; `_CAVEATS`
  is the module's static honesty list (3 lines). Roll-up
  `backend/services/pedagogy/assignment_debrief.py::build_assignment_debrief(session_records)`
  (line 74) does `caveats = list(_CAVEATS)` (imported from debrief) then appends an
  aggregate-count line. Routes: `api_get_session_debrief`
  (`curriculum_admin.py:1017`, calls the builder at line 1030) and
  `api_get_assignment_debrief` (calls at lines 1057/1064, the second being the
  fail-soft empty-list call). Both debrief pages
  (`frontend/src/pages/TeacherSessionDebriefPage.tsx`,
  `TeacherAssignmentDebriefPage.tsx`) map over `caveats` — new lines render with zero
  frontend change.
- *Voice harness*: `e2e/voice-harness/` — overrides `getUserMedia` so TTS audio is
  injected as live mic into the real voice tutor. `node harness.js --auto-login
  --turns=<file>` logs in the test student and speaks each non-comment line of the file
  in order. Proven end-to-end previously.
- *Flag reader pattern*: one `*_enabled()` function per flag in
  `backend/services/pedagogy/integration.py` reading `os.environ` against `_TRUTHY`
  (newest: `voice_fidelity_enabled()` at line 184). Cloud Run deploys use REPLACE env
  semantics: `cloudbuild.yaml` line 60 is one `--set-env-vars` string of
  `FLAG=${_FLAG}` pairs and the substitution defaults MUST match live values before any
  build; a NEW flag ships `'0'`.

Current verified facts (2026-07-05): baseline suite `make test-backend` → 1816 tests
OK / 15 skipped. Import-boundary probe in `backend/tests/test_pedagogy_engine_s1.py`
(string list of `import backend.services.pedagogy.<module>` lines; last entry
`session_shape`). `backend/tests/test_pedagogy_voice_fidelity.py` is the meter's test
precedent (event-dict helper functions + pure-function assertions).
`backend/tests/test_curriculum_admin_routes.py` holds the debrief + plan-preview route
tests with a FakeDb exposing `list_assignment_learning_events` (line ~343).
`ERROR_RULES` English rules: `en.simple_past_mismatch` patterns `\byesterday i go\b`,
`\blast weekend i go\b`, `\byesterday she go\b` (focusTags past/past tense/narrative);
`en.subject_verb_agreement` patterns `\bshe have\b`, `\bhe have\b`, `\bthey was\b`,
`\bi goed\b`. `_rule_matches_focus` returns True when the assignment's focus grammar is
empty. Live STT default `gpt-realtime-whisper` (`chat.py:93`), env override
`REALTIME_TRANSCRIPTION_MODEL` unset in prod.

## Plan of Work

Milestone 1 — the pure meter. Create `backend/services/pedagogy/erasure_meter.py`,
stdlib-only (invariant 7a: no DB/OpenAI imports; add to the import-boundary probe in
M3). Docstring: evidence pointer YL29, the two-listener asymmetry (native-audio tutor
vs whisper transcript), the circular-provenance exclusion, "counts only, never
content", spec path. Contents:

    from __future__ import annotations

    from typing import Any

    _RECAST = "feedback.recast"
    _STUDENT_TURN = "student.turn"
    _ERROR_TYPES = ("metric.error_detected", "metric.repeated_error")
    _VOICE_SOURCE = "realtime"
    _TEXT_SOURCE = "text"

    def build_erasure_meter(events: list[dict], *, window: int = 2) -> dict[str, Any]:
        """Blind-recast rate per modality from persisted events. Pure, total, no-raise.

        For each feedback.recast at assistant index A: attribute it to the nearest
        preceding student.turn S in [A-window, A-1] (same session). Modality comes
        from that student turn's payload.source. The recast is SIGHTED if a
        transcript-side error event exists at S; error events at A itself are
        inferred FROM the feedback (circular) and never count. voice.blindRate -
        text.blindRate isolates the ASR-erasure component (text has no ASR, so its
        blind rate is pure heuristic narrowness).
        """
        student_by_session: dict[Any, dict[int, str]] = {}
        errors_by_session: dict[Any, set[int]] = {}
        recasts: list[tuple[Any, int]] = []

        for event in events or []:
            if not isinstance(event, dict):
                continue
            turn_index = event.get("turn_index")
            if not isinstance(turn_index, int) or isinstance(turn_index, bool):
                continue
            event_type = event.get("event_type")
            session_id = event.get("session_id")
            payload = event.get("payload")
            if not isinstance(payload, dict):
                payload = {}
            if event_type == _STUDENT_TURN:
                source = payload.get("source")
                student_by_session.setdefault(session_id, {})[turn_index] = (
                    source if isinstance(source, str) else ""
                )
            elif event_type in _ERROR_TYPES:
                errors_by_session.setdefault(session_id, set()).add(turn_index)
            elif event_type == _RECAST:
                recasts.append((session_id, turn_index))

        buckets = {
            "voice": {"total": 0, "blind": 0},
            "text": {"total": 0, "blind": 0},
            "unknown": {"total": 0},
        }
        for session_id, recast_turn in recasts:
            students = student_by_session.get(session_id, {})
            attributed = None
            for turn in range(recast_turn - 1, recast_turn - window - 1, -1):
                if turn in students:
                    attributed = turn
                    break
            if attributed is None:
                buckets["unknown"]["total"] += 1
                continue
            source = students[attributed]
            bucket = (
                "voice" if source == _VOICE_SOURCE
                else "text" if source == _TEXT_SOURCE
                else "unknown"
            )
            buckets[bucket]["total"] += 1
            if bucket == "unknown":
                continue
            if attributed not in errors_by_session.get(session_id, set()):
                buckets[bucket]["blind"] += 1

        def _rate(bucket: dict) -> float | None:
            return round(bucket["blind"] / bucket["total"], 4) if bucket["total"] else None

        voice_rate = _rate(buckets["voice"])
        text_rate = _rate(buckets["text"])
        signal = (
            round(voice_rate - text_rate, 4)
            if voice_rate is not None and text_rate is not None
            else None
        )
        return {
            "window": window,
            "recasts": {
                "voice": {**buckets["voice"], "blindRate": voice_rate},
                "text": {**buckets["text"], "blindRate": text_rate},
                "unknown": {"total": buckets["unknown"]["total"]},
            },
            "asrErasureSignal": signal,
        }

New test file `backend/tests/test_pedagogy_erasure_honesty.py` (mirrors
`test_pedagogy_voice_fidelity.py`'s helper style: `_turn/_recast/_error` builders).
Meter cases: voice recast with no error at S → voice blind; voice recast with
`metric.error_detected` at S → sighted; error at the recast's OWN index does NOT sight
(the circularity test — the load-bearing one); `metric.repeated_error` at S sights;
text recast buckets to text; recast with no student turn in window → unknown; student
turn exactly at A-window attributed, at A-window-1 not (window boundary); sessions
isolated (recast in s1 not attributed to s2's turns); nearest-preceding wins when two
student turns are in window; rates null at zero totals and `asrErasureSignal` null
unless both modalities have ≥1 recast; a correct non-null signal case (e.g. voice 2/2
blind, text 0/1 blind → signal 1.0); junk events (non-dict, bool turn_index, missing
payload) skipped; junk `events` argument (None) → zero shape, no raise.

Milestone 2 — debrief caveat + flag reader. In
`backend/services/pedagogy/debrief.py`: add module constant directly under `_CAVEATS`:

    _ERASURE_CAVEAT = (
        "Voice transcripts come from speech recognition, which often silently "
        "'corrects' real learner errors - especially for young speakers. Low error "
        "counts in spoken practice are weak evidence of accuracy."
    )

`build_session_debrief` gains keyword-only `erasure_caveat: bool = False`; the return's
caveats value becomes a local built as `caveats = list(_CAVEATS)` plus
`caveats.append(_ERASURE_CAVEAT)` when the flag argument is true. In
`backend/services/pedagogy/assignment_debrief.py`: extend the existing import from
`debrief` with `_ERASURE_CAVEAT`; `build_assignment_debrief` gains keyword-only
`erasure_caveat: bool = False`; after `caveats = list(_CAVEATS)` insert the same
conditional append (BEFORE the aggregate-count `caveats.append(...)` so the count line
stays last). The internal per-session `build_session_debrief` calls inside the roll-up
do NOT pass the flag (their caveats are not surfaced; only the roll-up's own list is).
In `backend/services/pedagogy/integration.py`: add after `voice_fidelity_enabled()`:

    def erasure_honesty_enabled() -> bool:
        """Young-learner D5 - erasure-aware feedback honesty (default off).

        Reads PEDAGOGY_ENGINE_ERASURE_HONESTY. Gates (1) the ASR-erasure caveat
        line appended to the session + assignment debriefs and (2) the erasureMeter
        block in the plan-preview realized view (which rides the alignment view,
        like voiceFidelity). Read-only/additive - no live-path effect; the offline
        TTS erasure eval is unflagged tooling."""
        return os.environ.get("PEDAGOGY_ENGINE_ERASURE_HONESTY", "").strip().lower() in _TRUTHY

In `backend/routes/curriculum_admin.py`: import `erasure_honesty_enabled` beside the
other readers; `api_get_session_debrief` line ~1030 becomes
`build_session_debrief(session_record, erasure_caveat=erasure_honesty_enabled())`;
both `build_assignment_debrief` calls (lines ~1057 and ~1064) gain
`erasure_caveat=erasure_honesty_enabled()`.
Tests (same new file): builder defaults unchanged (`caveats == list(_CAVEATS)` for the
session builder; roll-up caveats unchanged); `erasure_caveat=True` appends the line
exactly once in each builder and the roll-up keeps its count line LAST; route tests in
`backend/tests/test_curriculum_admin_routes.py` following its existing debrief-route
patterns — with `PEDAGOGY_ENGINE_ERASURE_HONESTY=1` in `mock.patch.dict(os.environ)`,
the session-debrief endpoint payload contains the caveat line and the assignment-debrief
payload contains it once; without the env, both payloads are byte-identical to before
(assert the line absent).

Milestone 3 — the meter mount + flag wiring + docs. In
`backend/routes/curriculum_admin.py`, inside the plan-preview realized block directly
after the `voice_fidelity_enabled()` sub-block (~line 1141), add the same fail-soft
pattern:

    if erasure_honesty_enabled():
        # Own nested fail-soft: a meter failure must NOT null the realized
        # block. Internal measurement: counts only, never content (YL D5).
        try:
            em_events = deps.db.list_assignment_learning_events(
                assignment_id,
                event_types=[
                    'student.turn', 'feedback.recast',
                    'metric.error_detected', 'metric.repeated_error',
                ],
            )
            preview['realized']['erasureMeter'] = build_erasure_meter(em_events)
        except Exception:
            logger.exception(
                'erasure meter derivation failed; erasureMeter=None '
                '(assignment_id=%s)', assignment_id)
            preview['realized']['erasureMeter'] = None

with `from backend.services.pedagogy.erasure_meter import build_erasure_meter` beside
the `voice_fidelity` import (line ~31). In `cloudbuild.yaml`: append
`,PEDAGOGY_ENGINE_ERASURE_HONESTY=${_PEDAGOGY_ENGINE_ERASURE_HONESTY}` inside the
line-60 env string directly after the `PEDAGOGY_ENGINE_SESSION_SHAPE` pair, and add
below `_PEDAGOGY_ENGINE_SESSION_SHAPE: '1'` (line ~377):

    # Young-learner D5 erasure honesty (docs/superpowers/specs/
    # 2026-07-05-pedagogy-yl-erasure-honesty-design.md, YL29). Gates the
    # ASR-erasure caveat on both teacher debriefs + the erasureMeter block in
    # the plan-preview realized view (blind-recast rate by modality; rides
    # ALIGNMENT_VIEW like voiceFidelity). Read-only/additive. NEW flags ship
    # '0' (inert) and are flipped post-deploy; bump to '1' for durability
    # after cutover. Rollback: --update-env-vars PEDAGOGY_ENGINE_ERASURE_HONESTY=0.
    _PEDAGOGY_ENGINE_ERASURE_HONESTY: '0'

In `backend/tests/test_pedagogy_engine_s1.py`: add
`"import backend.services.pedagogy.erasure_meter\n"` after the `session_shape` probe
line. In `backend/CLAUDE.md`: add `erasure_meter.py` to the pedagogy module list,
`erasure_honesty_enabled()` beside the other readers, and extend the young-learner
flag-state paragraph (default `'0'` until cutover). Route tests (in
`test_curriculum_admin_routes.py`, plan-preview section): flag on → realized block
contains `erasureMeter` with the zero-shape or fixture-derived counts; flag off → key
absent; FakeDb raising from `list_assignment_learning_events` for the meter's event
types → `erasureMeter: None` and the realized block otherwise intact.

Milestone 4 — offline eval tooling. Create `e2e/voice-harness/erasure/battery.json`:
a JSON array of 24 objects `{id, category, text, mustContain, mustNotContain}` where
`mustContain`/`mustNotContain` are lists of lowercase substrings probed against the
normalized transcript (lowercase; punctuation stripped to spaces; whitespace
collapsed). The full battery (items 1-6 match `en.simple_past_mismatch` /
`en.subject_verb_agreement` patterns verbatim for the detection cross-check):

    a1 past_marker    "Yesterday I go to the park."                ["yesterday i go"] / ["i went"]
    a2 past_marker    "Yesterday I go to school with my friend."   ["yesterday i go"] / ["i went"]
    a3 past_marker    "Last weekend I go to the beach."            ["last weekend i go"] / ["i went"]
    a4 past_marker    "Yesterday she go to the library."           ["yesterday she go"] / ["she went"]
    b1 agreement      "She have a little dog."                     ["she have"] / ["she has"]
    b2 agreement      "They was very happy today."                 ["they was"] / ["they were"]
    b3 agreement      "He have two brothers."                      ["he have"] / ["he has"]
    b4 agreement      "I goed to the store."                       ["goed"] / ["went"]
    c1 third_person   "My brother play soccer every day."          ["brother play "] / ["brother plays"]
    c2 third_person   "She like pizza very much."                  ["she like "] / ["she likes"]
    c3 third_person   "My dad work in a big office."               ["dad work "] / ["dad works"]
    c4 third_person   "He watch TV after dinner."                  ["he watch "] / ["he watches"]
    d1 article        "I have dog and cat at home."                ["have dog"] / ["have a dog"]
    d2 article        "She is teacher at my school."               ["is teacher"] / ["is a teacher"]
    d3 plural         "I ate two apple this morning."              ["two apple "] / ["two apples"]
    d4 plural         "There are many student in my class."        ["many student "] / ["many students"]
    e1 irregular_past "I eated pizza for lunch."                   ["eated"] / ["ate "]
    e2 irregular_past "She teached me English last year."          ["teached"] / ["taught"]
    e3 preposition    "I am good in playing piano."                ["good in playing"] / ["good at playing"]
    e4 preposition    "We discussed about the movie."              ["discussed about"] / []
    f1 past_marker    "Yesterday I go shopping with my mom."       ["yesterday i go"] / ["i went"]
    f2 agreement      "She have many books in her bag."            ["she have"] / ["she has"]
    f3 third_person   "My sister want a new bicycle."              ["sister want "] / ["sister wants"]
    f4 article        "I want to be doctor in the future."         ["to be doctor"] / ["to be a doctor"]

(Trailing spaces inside probes like `"brother play "` prevent matching the corrected
form's prefix — `"brother plays"` contains `"brother play"` but not `"brother play "`.
Every erased-form probe was checked against its corrected form for this trap.)

Create `scripts/score_erasure_eval.py` — stdlib-only CLI, logic in pure functions,
importable for tests (`from scripts.score_erasure_eval import score`). Modes:

    python3 scripts/score_erasure_eval.py --battery <path> --emit-turns
        prints the 24 `text` lines (one per line) for `harness.js --turns=`.
    python3 scripts/score_erasure_eval.py --battery <path> --events <events.json>
        events.json = JSON array of {event_type, turn_index, payload} (session_id
        optional; single-session export). Prints a JSON report.

Scoring: take voice student turns (`event_type == "student.turn"`,
`payload.source == "realtime"`) ordered by `turn_index`, normalize content (lowercase,
punctuation→space, collapse whitespace; same normalization applied to probes at load).
Align to battery items: strict order if counts are equal, else greedy best
`difflib.SequenceMatcher` ratio (≥ 0.5, each turn used once). Per item:
`preserved` if all `mustContain` probes present; else `erased` if any `mustNotContain`
probe present; else `diverged`; unmatched items are `dropped`. Report:

    {"items": [{"id", "status", "transcript"}...],
     "counts": {"preserved": n, "erased": n, "diverged": n, "dropped": n},
     "preservationRate": preserved / (preserved+erased+diverged),
     "detection": {"ruleMatchedItems": [ids of a1-a4/b1-b4 style items whose
                    mustContain survived], "firedErrorDetected": [ids whose aligned
                    turn_index has a metric.error_detected event]},
     "meter": <build_erasure_meter(events) — imported from
               backend.services.pedagogy.erasure_meter>}

`ruleMatchedItems` is computed generically: an item is rule-matched if its normalized
`text` matches any `ERROR_RULES` English pattern (import `ERROR_RULES` from
`backend.services.practice_analytics` and filter `locales` containing `'en'`) — no
hardcoded id list. Battery validation on load: unique ids, non-empty `text` and
`mustContain`, every `mustContain` probe absent from every corresponding
`mustNotContain` string.
Tests (same new test file, `ScoreErasureEvalTestCase`): synthetic events where one item
is preserved verbatim (+ its `metric.error_detected` at that index → appears in both
detection lists), one is erased (corrected form), one diverges, one battery item has no
turn (dropped); counts/rates correct; merged-turn scenario (23 turns for 24 items) uses
similarity alignment and still classifies correctly; `--emit-turns` output is 24 lines
matching battery order (test the underlying function, not the CLI). Add an "Erasure
eval" section to `e2e/voice-harness/README.md` (battery → emit-turns → harness run →
export → score, one paragraph + the commands).

Milestone 5 — suite, review, merge. Run the new file, then the sibling pedagogy files
(`test_pedagogy_voice_fidelity`, `test_pedagogy_uptake`, `test_pedagogy_engine_s1`,
`test_pedagogy_engine_s4`, `test_curriculum_admin_routes`), then `make test-backend`
(expect baseline 1816 + new, 15 skipped). Dispatch the whole-branch third-person review
(`/codex:rescue --model gpt-5.5 --effort high`; on dispatch failure fall back to a
Claude Opus 4.8 high review agent per repo owner rule). Adjudicate findings (fix or
record with rationale in this file's Decision Log). Merge the worktree branch to
`main`, push.

Milestone 6 — deploy, cutover, MEASURE. REPLACE audit: `gcloud run services describe
lingual-app --region us-central1 --project lingu-480600
--format='value(spec.template.spec.containers[0].env)'` compared pair-by-pair against
every cloudbuild substitution default — zero mismatches required (new flag `'0'`; note
`_PEDAGOGY_ENGINE_VOICE_FIDELITY`/`_PEDAGOGY_ENGINE_ALIGNMENT_VIEW`/
`_PEDAGOGY_ENGINE_UPTAKE_TRACE` are `'0'` in cloudbuild — verify live agrees or
reconcile FIRST). Deploy `gcloud builds submit --config cloudbuild.yaml
--substitutions _IMAGE_TAG=$(git rev-parse --short HEAD)` from repo root. Verify inert.
Flip `gcloud run services update lingual-app --region us-central1 --update-env-vars
PEDAGOGY_ENGINE_ERASURE_HONESTY=1`. Verify prod `/` and `/ko/` return 200 and a
session-debrief payload for a bed session contains the caveat line (authenticated
teacher API call — the playwright-cli test-teacher flow or a cookie-bearing curl).
To runtime-verify the meter, the realized block must exist: if
`PEDAGOGY_ENGINE_ALIGNMENT_VIEW` (+`TEACHER_PREVIEW`) are off in prod, flip them for
the verification window and either keep them (bump cloudbuild defaults to match —
record the decision) or restore them (and re-verify env matches cloudbuild).
Then the live eval, in order: confirm the KR bed has an ENGLISH-target conversation
assignment with empty/past-tense focus grammar and teststudent enrolled (join code
PMDS35 if needed); `python3 scripts/score_erasure_eval.py --battery
e2e/voice-harness/erasure/battery.json --emit-turns > e2e/voice-harness/erasure/turns.txt`;
from `e2e/voice-harness/`: `node harness.js --auto-login --turns=erasure/turns.txt`
(headed browser — navigate to the assignment, start voice, then the battery speaks
itself; `OPENAI_API_KEY` from repo-root `.env` for TTS; ~2-4 min of realtime session,
a few dollars); after `/quit`, find the session id and export events (cloud-sql access,
instance `lingual-v2`, database `lingual`):

    SELECT json_agg(json_build_object('event_type', event_type,
                                      'turn_index', turn_index,
                                      'payload', payload) ORDER BY created_at)
    FROM learning_events WHERE session_id = '<SESSION_ID>';

save as `events.json`; `python3 scripts/score_erasure_eval.py --battery ... --events
events.json`; record preservationRate/erasure counts/detection cross-check/meter output
in: the spec's Outcomes & Retrospective (+ Status → LIVE), the roadmap D5 row, a new
LIMITATIONS entry (ddd) (erasure is measured and caveated, NOT fixed: erased errors
remain invisible to coaching; the meter is a proxy bounded by recast-regex recall; the
eval number is an adult-TTS floor — child acoustics are worse per YL29; age-bucketed
measurement deferred), and this file. Bump the cloudbuild default `'0'`→`'1'`, commit,
push.

## Concrete Steps

All commands run from the repo root
(`/Users/new/Documents/GitHub/Lingual-U/Lingual-Project`) unless stated.

Worktree:

    git worktree add ../Lingual-Project-d5 -b d5-erasure-honesty
    cd ../Lingual-Project-d5

Implement M1-M4 per Plan of Work, committing per milestone (no Co-Authored-By
trailers, per repo owner rule):

    feat(pedagogy): YL D5 pure erasure_meter module
    feat(pedagogy): thread YL D5 erasure caveat through debriefs + flag reader
    feat(pedagogy): mount YL D5 erasure meter in plan-preview realized block
    feat(eval): YL D5 TTS known-error erasure battery + scorer

Tests:

    python3 -m unittest backend.tests.test_pedagogy_erasure_honesty -v
        ... Ran ~30 tests ... OK
    python3 -m unittest backend.tests.test_pedagogy_voice_fidelity backend.tests.test_pedagogy_uptake backend.tests.test_pedagogy_engine_s1 backend.tests.test_pedagogy_engine_s4 backend.tests.test_curriculum_admin_routes -v
        ... OK (pre-existing tests unmodified and green)
    make test-backend
        ... Ran 1816+N tests ... OK (skipped=15)

Review, merge, push (exit gate), then M6 per Plan of Work (audit → deploy → flip →
verify → live eval → docs). Rollback at any point:
`gcloud run services update lingual-app --region us-central1 --update-env-vars
PEDAGOGY_ENGINE_ERASURE_HONESTY=0`.

## Validation and Acceptance

- Flag off (env unset/0): session + assignment debrief payloads byte-identical to
  before (route tests assert the caveat line ABSENT and, at builder level,
  `caveats == list(_CAVEATS)` exactly); plan-preview realized block has NO
  `erasureMeter` key; zero additional `list_assignment_learning_events` calls (FakeDb
  call assertions); full backend suite green at baseline+new.
- Flag on: both debrief payloads contain the erasure caveat exactly once (roll-up keeps
  its aggregate line last); realized block contains `erasureMeter`; the meter fixtures
  prove the join semantics (blind voice / sighted voice / circular-provenance exclusion /
  text bucket / unknown bucket / window boundary / session isolation / null rates);
  meter derivation failure yields `erasureMeter: None` with the realized block intact
  and HTTP 200.
- Scorer: unit tests prove preserved/erased/diverged/dropped classification, similarity
  alignment under turn-merging, detection cross-check lists, meter passthrough, battery
  validation, and turns emission (24 lines, battery order).
- Live (post-cutover): an authenticated debrief fetch shows the caveat; the live eval
  produces a scored report; the measured numbers are recorded in spec/roadmap/
  LIMITATIONS (ddd). The meter's own numbers on real traffic are expected to be sparse
  at first — that is honest and acceptable; the eval provides the immediate number.

## Idempotence and Recovery

Everything is additive and re-runnable: tests, worktree recreation, the cloudbuild edit
(pure addition), the eval (each run is a fresh session; battery re-runs just spend a
few more realtime dollars). The deploy is the standard manual Cloud Build; a mid-build
failure changes nothing (Cloud Run keeps the prior revision). Post-cutover rollback is
one `--update-env-vars` flip; no persistence, no migration, no frontend change exists
in this slice. If the REPLACE audit finds any substitution/live mismatch, STOP and
reconcile cloudbuild defaults to live values before building (standing repo rule). If
the harness's TTS or login fails mid-battery, `/quit`, re-run with a fresh session —
the scorer takes whichever session id you export.

## Artifacts and Notes

The one-line caveat (exact string, also in Plan of Work M2):

    Voice transcripts come from speech recognition, which often silently 'corrects'
    real learner errors - especially for young speakers. Low error counts in spoken
    practice are weak evidence of accuracy.

Event-provenance map the meter depends on (from
`backend/services/practice_analytics.py::build_derived_learning_events`):

    student.turn branch  -> metric.error_detected / metric.repeated_error @ STUDENT index
                            (regex ERROR_RULES over the learner transcript)
    assistant.turn branch-> feedback.recast @ ASSISTANT index (regex over tutor reply)
                         -> metric.error_detected @ ASSISTANT index (_infer_feedback_errors
                            — inferred FROM the feedback; the meter must ignore these)

Events export query (M6; cloud-sql instance `lingual-v2`, database `lingual`):

    SELECT json_agg(json_build_object('event_type', event_type,
                                      'turn_index', turn_index,
                                      'payload', payload) ORDER BY created_at)
    FROM learning_events WHERE session_id = '<SESSION_ID>';

## Interfaces and Dependencies

At the end of M4 the following must exist exactly:

In `backend/services/pedagogy/erasure_meter.py` (new, stdlib-only):

    def build_erasure_meter(events: list[dict], *, window: int = 2) -> dict[str, Any]

In `backend/services/pedagogy/debrief.py`:

    _ERASURE_CAVEAT: str
    def build_session_debrief(session_record: Any, *, erasure_caveat: bool = False) -> dict

In `backend/services/pedagogy/assignment_debrief.py`:

    def build_assignment_debrief(session_records: list, *, erasure_caveat: bool = False) -> dict

In `backend/services/pedagogy/integration.py`:

    def erasure_honesty_enabled() -> bool   # reads PEDAGOGY_ENGINE_ERASURE_HONESTY

In `backend/routes/curriculum_admin.py`: both debrief routes pass
`erasure_caveat=erasure_honesty_enabled()`; the plan-preview realized block mounts
`preview['realized']['erasureMeter']` under the flag with its own fail-soft read.

In `e2e/voice-harness/erasure/battery.json`: the 24-item battery above.

In `scripts/score_erasure_eval.py`: pure `score(battery, events) -> dict` +
`emit_turns(battery) -> list[str]` + argparse CLI wiring both.

No new dependencies, no frontend change, no migration, no new persistence, no prompt
change (this slice never touches the tutor prompt path).

## Revision Notes

- v1 2026-07-05 — authored from the approved spec + same-session seam survey; all
  human decisions resolved in the brainstorming session (spec Decision Log); no open
  questions remain. (The first draft of this file repeated the exact mistake D6's
  revision notes warn about — Progress/Surprises/Outcomes pre-filled with fabricated
  completion evidence, including invented measurement numbers. Corrected to actual
  state before the first commit; the fabricated-evidence failure mode is real and the
  living sections must only ever record what has actually happened.)
- v2 2026-07-05 — completion: M5/M6 checked with real evidence (rev numbers, suite
  counts, review verdict + both minors fixed, measured erasure numbers, prod
  runtime-verification transcripts), Outcomes & Retrospective written. Plan-of-work
  deviations during execution: none structural; the codex stall → Opus fallback and
  the eval-before-deploy reordering (ASR path independence) are recorded in
  Progress/Surprises.
