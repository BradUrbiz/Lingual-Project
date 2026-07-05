# Young-Learner D5 — Erasure-Aware Feedback Honesty

Status: LIVE — CUT OVER 2026-07-05 (`PEDAGOGY_ENGINE_ERASURE_HONESTY=1`, rev `lingual-app-00108-4qx`, cloudbuild default `'1'`; deployed inert on rev 00107 then flipped)
Evidence: `docs/Pedagogy Research/young-learners/RESEARCH_YL_GROUNDING.md` YL29 (LM erasure 44–57% pretrained / 38% fine-tuned), YL30/YL31 (context conditioning); telemetry open question Q3
Delta analysis: `docs/Pedagogy Research/young-learners/ENGINE_DELTA.md` §2 D5
Roadmap: `docs/Pedagogy Research/young-learners/KOREA_ENTRY_ROADMAP.md`

## Purpose

Our live STT is `gpt-realtime-whisper` (`chat.py:93`) — the LM-smoothed class YL29
measured silently erasing 44–57% of true young-EFL learner errors (38% even after
fine-tuning on the target population). Every transcript consumer — `ERROR_RULES`
detection, chip gating, error counts in analytics, the teacher debrief — is blind
to an erased error: the pipeline manufactures "no error" evidence for coachable
turns. For adults we chose LM smoothing deliberately (it reads better); for young
learners the tradeoff inverts, and D4 already patched the *chip prompt* with a
gated caution. Nothing yet tells the **teacher**, and we have **no measurement**
of our actual erasure rate (Q3 — the input to any future non-LM/CTC decision and
to the 4-6 feasibility call).

D5 ships architectural honesty first (per ENGINE_DELTA: "honesty first, model
work later"): a teacher-facing caveat, a production erasure *proxy* meter, and an
offline controlled measurement — no model change, no new persistence.

## Flag

`PEDAGOGY_ENGINE_ERASURE_HONESTY` (cloudbuild substitution default `'0'`) gates
both serving-path pieces: the debrief caveat and the meter mount. Reader
`erasure_honesty_enabled()` in `integration.py` beside the other `*_enabled()`
helpers. The offline eval is tooling outside the serving path — no flag.
Byte-identical off: debrief/roll-up payloads and the realized preview are
unchanged, zero extra reads.

## Part 1 — teacher honesty caveat (debrief + roll-up)

- `debrief.build_session_debrief(session_record, *, erasure_caveat: bool = False)`
  — pure module stays env-free; when true, ONE line appends after the existing
  `_CAVEATS`:
  > "Voice transcripts come from speech recognition, which often silently
  > 'corrects' real learner errors — especially for young speakers. Low error
  > counts in spoken practice are weak evidence of accuracy."
- `assignment_debrief.build_assignment_debrief(..., erasure_caveat=...)` passes
  through to its per-session calls' shared caveat assembly (the roll-up already
  copies `_CAVEATS`; it appends the same line once).
- Route layer (`curriculum_admin.py`, both debrief endpoints) passes
  `erasure_caveat=erasure_honesty_enabled()`.
- **Zero frontend work**: both debrief pages render the `caveats` list
  dynamically (`CaveatsCard`). Caveats are backend-English today — existing
  posture, not changed here.
- Static, not modality- or gate-conditional: matches the `_CAVEATS` discipline
  (e.g. the pronunciation caveat already renders for text-only sessions). A
  modality-conditional caveat would need an events read inside a presenter that
  deliberately reads only the session record.

## Part 2 — production erasure meter (`pedagogy/erasure_meter.py`)

Pure, stdlib-only, total/no-raise (`voice_fidelity.py` twin — invariant 7a; add
to the ImportBoundary probe). Counts only, never content.
`build_erasure_meter(events: list[dict], *, window: int = 2) -> dict`.

**The signal.** `feedback.recast` events are regex-detected on the TUTOR's reply
— model-generated exact text, and on voice the realtime tutor heard the raw
audio natively. `metric.error_detected` fires on the LEARNER's whisper-mediated
transcript. A recast whose corrected student turn shows no transcript-side error
detection = the pipeline was blind to whatever the tutor corrected. Computing
that blind-recast rate separately for voice and text turns gives a built-in
control: the text side has no ASR, so its blind rate is pure
heuristic-narrowness; **voice-rate minus text-rate isolates the ASR-erasure
component** — no audio retention, no new writes.

**Join semantics** (turn indexes are one shared monotonic counter across roles —
voice `sortOrder`, text sequential; verified in
`AssignmentPracticeWorkspace.tsx`):

- For each `feedback.recast` at assistant index A (per session): nearest
  preceding `student.turn` at S with `A - window <= S < A`. No such turn →
  `unknown` bucket (counted, excluded from rates).
- Modality = that student turn's `payload.source` (`realtime` → voice, `text` →
  text, else unknown).
- **Sighted** = any `metric.error_detected` or `metric.repeated_error` in the
  same session **at turn_index S**. Error events at A itself are deliberately
  NOT sighted: the assistant-turn branch of `build_derived_learning_events`
  emits `_infer_feedback_errors` records at A — errors inferred FROM the
  tutor's feedback behavior, so counting them would make every recast
  self-sighting (circular provenance).
- `feedback.elicitation` / `feedback.review_item` excluded: elicitation markers
  include non-corrective conversational moves; review_item is S2 recycling, not
  correction.

**Output shape** (stable keys, camelCase like siblings):

```json
{
  "window": 2,
  "recasts": {
    "voice": {"total": 0, "blind": 0, "blindRate": null},
    "text":  {"total": 0, "blind": 0, "blindRate": null},
    "unknown": {"total": 0}
  },
  "asrErasureSignal": null
}
```

`blindRate = blind/total` (null at total 0); `asrErasureSignal =
voice.blindRate - text.blindRate` (null unless both sides have ≥1 recast).

**Mount**: assignment realized preview (`curriculum_admin.py`, beside
`voiceFidelity`), under `erasure_honesty_enabled()`, own nested fail-soft
try/except (`erasureMeter: null` on failure, never nulls the realized block),
own `list_assignment_learning_events` read with event types `student.turn`,
`feedback.recast`, `metric.error_detected`, `metric.repeated_error`. API-only —
no frontend rendering (voiceFidelity posture: internal measurement).

## Part 3 — offline TTS known-error eval (floor measurement + meter calibration)

Measures the LM-smoothing component on our EXACT live ASR path today, with zero
users, by injecting known-error speech and diffing persisted transcripts.

- **Battery** `e2e/voice-harness/erasure/battery.json`: ~24 English utterances,
  each `{id, text, category, mustContain: [...], mustNotContain: [...]}`.
  Categories: simple-past errors matching `ERROR_RULES`
  `en.simple_past_mismatch` patterns verbatim ("Yesterday I go to the park" —
  doubles as an end-to-end detection check), third-person -s, article omission,
  plural, irregular past, preposition. Every item chosen so the whisper LM has a
  strong grammatical "correction" attractor (the YL29 mechanism);
  `mustContain`/`mustNotContain` are the preservation oracle (e.g. must contain
  "i go", must not contain "i went").
- **Driver**: the existing voice harness turns mechanism (`harness.js` +
  `turns.example.txt` precedent) speaks the battery lines as successive turns
  into a scripted/conversation assignment on the KR test bed
  (teststudent/testteacher accounts). TTS → injected mic → realtime session →
  whisper transcripts persist as ordinary `student.turn` events.
- **Scorer** `scripts/score_erasure_eval.py`: given a session id + battery path,
  reads the session's persisted `student.turn` contents (backend db layer, same
  access pattern as other scripts/), aligns them to battery items in order, and
  reports per-item `preserved / erased / dropped` + overall preservation rate,
  plus (a) whether `metric.error_detected` fired for the ERROR_RULES-matching
  items (end-to-end detection rate) and (b) the meter's classification of any
  recasts in that session (ground-truth calibration: the injected errors are
  known, so blind-vs-sighted is checkable). Scoring logic is pure and
  unit-tested on synthetic events; only the live run costs money (~1-2 realtime
  sessions).
- **Result recording**: measured rates land in this spec's Outcomes section and
  the roadmap D5 row. Caveat recorded with the number: adult synthetic TTS
  voice — this measures the LM-smoothing floor, not child-acoustics erasure
  (which YL29 says is worse); the number is a lower bound for young learners.

## Acceptance (observable behavior)

- Flag off: session + assignment debrief payloads byte-identical (existing
  tests + explicit equality); realized preview contains no `erasureMeter` key;
  zero extra event reads; full suites green.
- Flag on: both debrief payloads contain the erasure caveat exactly once;
  realized preview contains `erasureMeter`; meter fixtures prove — a voice
  recast with no error event at S counts blind; a voice recast with
  `metric.error_detected` at S counts sighted; an inferred error at A does NOT
  make a recast sighted; text recasts bucket separately;
  no-preceding-student-turn recasts land in `unknown`; rates null at zero
  totals; junk events never raise.
- Meter derivation failure ⇒ `erasureMeter: null`, realized block intact, no
  500.
- Scorer: on synthetic fixture events, reports per-item
  preserved/erased/dropped + preservation rate + detection cross-check
  correctly; battery file validates (unique ids, non-empty oracles).
- Live eval run executed once post-deploy; measured preservation rate recorded
  in Outcomes + roadmap.

## Rollout

Ship behind the flag (substitution `'0'`) → REPLACE-safety audit → deploy inert
→ flip (`--update-env-vars` + cloudbuild default `'0'`→`'1'`) → run the TTS
eval live against the deployed path → record numbers → LIMITATIONS (ddd) +
roadmap tick. Serving-path pieces are read-only presenter/measurement changes —
no persistence, no migration, no frontend. Rollback: flip the one flag.

## Decision Log

- **Approach C (caveats + meter + TTS eval) over A/B/caveats-only (human,
  2026-07-05).** A (meter only) rejected as sole instrument: number accumulates
  only with pilot traffic and recast-regex recall bounds sensitivity. B (eval
  only) rejected: no accumulating real-population signal. C pairs them — the
  eval gives an immediate controlled floor AND calibrates the meter (eval
  sessions carry ground-truth-known errors through the same events pipeline).
- **Audio retention for human-verified ground truth — REJECTED outright.**
  Gold-standard Q3 measurement wants audio review, but retaining minors' audio
  is a compliance posture change (voice retention is high-scrutiny
  architecture); the meter + eval get decision-grade signal without it.
- **No STT model change.** Both available realtime transcription models are
  LM-based (`gpt-realtime-whisper`, `gpt-4o-transcribe`); a CTC path is outside
  the stack. ENGINE_DELTA D5 already ruled: architectural honesty first, model
  work later — the eval's number is the input to that later decision.
- **Recast-only signal; elicitation/review_item excluded.** Recast = tutor
  supplied a correction (direct evidence of a heard problem); elicitation
  regexes include non-corrective moves; review_item is recycling.
- **Sightedness keyed by turn provenance, not errorId lists.** Transcript-side
  errors sit at the student index S; behavior-inferred errors sit at the
  assistant index A (same derived call as the recast). The turn join encodes
  "did the transcript pipeline see it BEFORE the tutor reacted" without
  coupling the meter to `INFERRED_ERROR_METADATA`'s id set.
- **Static caveat, not modality/gate-conditional.** Matches the `_CAVEATS`
  discipline; conditionality would add an events or profile read to a
  fail-soft presenter path for wording precision the teacher doesn't need.
- **No analytics-page disclaimer copy.** The debrief Caveats card is the built
  teacher-facing honesty surface; analytics honesty remains the LIMITATIONS
  #7/#8 doc discipline. A new disclaimer surface on the analytics pages is a
  product-copy decision deferred to the teacher-FDE track.
- **Deferred, recorded:** age-bucketed erasure (Q3's "by age" — needs pilot
  volume joined with profile age; meter aggregates per assignment);
  per-session meter surfacing in the debrief (teacher-facing numbers wait for
  meter calibration); non-Latin battery variants (KR market's learning target
  is English — en battery covers the entry wedge).

## Surprises & Discoveries

- The pipeline already manufactures `metric.error_detected` events FROM tutor
  feedback behavior (`_infer_feedback_errors`, assistant-turn branch of
  `build_derived_learning_events`) — a naive "recast with no error event"
  meter would be self-blinding; the turn-provenance join exists to dodge this.
- (during design) `voice_fidelity.py` (Teacher FDE) already measures the
  *hit under-count* side of voice unreliability; D5's meter completes the
  picture with the *error erasure* side — two different blindnesses, same
  instrument pattern, mounted side by side.

## Outcomes & Retrospective

Shipped same-day (2026-07-05) via the ExecPlan track
(`docs/doperpowers/execplans/2026-07-05-pedagogy-yl-erasure-honesty.md`), worktree
branch `d5-erasure-honesty`, merged `08c4347`. Suite 1849 OK / 15 skipped (baseline
1816 + 33). Review: codex (gpt-5.5 high) ran ~20 min then stalled silent ~40 min —
cancelled; fallback Claude Opus 4.8 high verdict READY-TO-MERGE, 0 major, 2 minor
(meter totality on unhashable session_id; battery `category` unvalidated), both fixed
with tests. All three surfaces prod-runtime-verified via the authenticated teacher
API: session-debrief and roll-up caveats render (roll-up keeps its aggregate line
last), and `realized.erasureMeter` returned REAL data matching the offline scorer
exactly (voice recasts 3 / blind 0).

**The Q3 measurement (live path, en-US bed, adult TTS `alloy`, 24 known-error
utterances, session `019f3267-5aff-7416-a010-b13002d16700`, 24/24 turns persisted):**

    preserved 19 / erased 1 / diverged 4 / dropped 0  ->  preservation 79.2%
    erasure is CATEGORICAL: third-person -s omission erased or diverged 4/5
      ("brother play"->"plays", "she like"->"liked", "dad work"->"worked",
       "he watch"->"watched" — whisper resolves bare verb stems, sometimes by
       FABRICATING past tense); past-marker / agreement / article / plural /
       irregular-past classes survived ~100%
    detection cross-check: 9/10 surviving rule-matched items fired
      metric.error_detected (miss: "Last weekend, I go" — comma broke the regex)
    end-to-end analytics invisibility: 15/24 (62.5%) = 5 ASR + 9 rule-coverage + 1 regex
    meter calibration: 3 recasts / 0 blind — CORRECT per definition, and the live
      log shows the tutor audibly correcting the ERASED errors with phrasing outside
      the 5 EN recast markers -> the meter's recast-recall bound BINDS; enriching the
      recast catalog (or a dedicated tutor-correction event) is the follow-up lever

Interpretation against the evidence base: ~21% erasure even for perfectly enunciated
synthetic adult speech is the BEST-CASE floor; YL29's 44-57% for real child speech
remains the operative planning assumption for the 4-6 feasibility decision. The
concentration in third-person -s (a canonical young-EFL error) means the pipeline is
most blind exactly where young learners err most — the caveat line is not
hypothetical. No en-US class existed in prod before this slice; the eval bed
(class `7iaSkVPBr7vRgJS7xA74`, assignment `j8kyofJXs8mWRo1vJsPF`) is now a standing
English-target test asset.

## Revision Notes

- v1 2026-07-05 — initial spec from the approved design (approach C).
- v2 2026-07-05 — cutover: status LIVE (rev `00108-4qx`), Outcomes & Retrospective
  written with the measured Q3 numbers; no design changes. Review minors folded in
  (meter session_id totality guard; battery category validation).
