# Young-Learner D6 — Session Shape as a Band Parameter

Status: LIVE — CUT OVER 2026-07-05 (`PEDAGOGY_ENGINE_SESSION_SHAPE=1`, rev
`lingual-app-00106-z6w`, cloudbuild default `'1'`; deployed inert on rev 00105
then flipped)
Evidence: `docs/Pedagogy Research/young-learners/RESEARCH_YL_GROUNDING.md` YL50 / YL45
Delta analysis: `docs/Pedagogy Research/young-learners/ENGINE_DELTA.md` §2 D6
Roadmap: `docs/Pedagogy Research/young-learners/KOREA_ENTRY_ROADMAP.md`

## Purpose

The engine has no session-shape concept at all. A session ends only when the
student presses "End session" (or abandons and the hourly reconciler closes
it); the tutor has no arc, no pacing posture, and no length anchor. Worse, the
default task template actively points the other way: *"Close only after the
learner has clearly demonstrated the assignment success criteria"* — for a
struggling 8-year-old that is an instruction to stretch the session
indefinitely, exactly what the attention evidence says not to do.

- **YL50** — sustained attention in a real grade-1 classroom ran ~7 minutes,
  but a structured, engaging 1:1 setting supports ~15 minutes without decline
  from age ~3.5. Our 1:1 format sits on the favorable side; ~15 minutes is the
  honest arc anchor, not an unbounded session.
- **YL45** — repeating the same task shape with fresh content (not literal
  identical scenes) increased pace, words, accuracy, and confidence at age 10.
  Repetition-over-novelty is a session-design lever; S2 recycling and D3
  scripted_practice already embody it across sessions — this slice adds the
  within-session preference.

Both findings are explicitly weak (the report's own gap list says
"session-length evidence is weak"; YL45 is LOW strength, replication confirmed
fluency but not accuracy). Weak evidence ⇒ the cheapest reversible
intervention: prompt posture behind a flag, no runtime machinery.

## The shape key (who gets it)

`shaped = gate.age_years is not None and 0 < gate.age_years <= AGE_PROXY_MAX_AGE`

**Age-only — deliberately narrower than D2's key.** D2 caps `gated OR age≤12`
because coordination load harms low-proficiency learners too. YL50/YL45 are
attention/development findings with no proficiency arm: there is no evidence
for shortening an adult novice's session. `age_years` rides the gate object
from D2's change (populated on every branch, same single profile read — zero
new reads). Conservative gap, recorded: an assessed-novice child with no
profile age gets no shaping (same no-signal posture as D1).

## New pure module `backend/services/pedagogy/session_shape.py`

Mirrors `task_posture.py` discipline: stdlib-only, total functions, no
DB/OpenAI imports (invariant 7a).

- `session_shaped(gate: Any) -> bool` — the key above; `None`/malformed →
  `False`.
- `session_shape_lines() -> list[str]` — three arc lines, both surfaces:
  1. *Short segments (YL50):* keep the pace light and segments short — one
     scene, one small goal at a time; complete each small exchange rather than
     stretching it with extra follow-ups.
  2. *Bounded arc (YL50):* after about 12–16 learner turns, steer toward a
     natural close instead of opening new scenes; end warmly on something the
     learner did well. (The turn anchor is the ~15-minute structured-1:1
     evidence converted to exchanges — the model can count exchanges in its
     context; it cannot count minutes.)
  3. *Repetition over novelty (YL45):* when the learner needs more practice,
     re-run the same task shape with small variations (new details, same
     pattern) instead of inventing a new scenario.
- `BOUNDED_CLOSE_PHASE` / `BOUNDED_COMPLETION` — the form-swap strings for the
  default task template (below): close when the success criteria are
  demonstrated **or** when the arc is spent — wind down warmly even if the
  criteria are only partly met; never stretch the session to force completion.

## Bounding the unbounded-close rule (form swap, D2 precedent)

`build_task_template_prompt` gains `session_shaped: bool = False`. When true
AND the default rule renders, the default rule's close phase (*"Close only
after…"*) and completion line (*"Do not treat the task as complete until…"*)
are replaced by the bounded variants. Rationale for replacing rather than
adding a contradicting stance line: on text the template renders AFTER the
stance, so the unbounded rule would get the last word; on voice, instruction
adherence is fragile and an internal contradiction is itself harmful. Same
"replace only the harmful FORM" move as D2's `cap_follow_up_pressure`.

Scope note: under the D3 `task_type=""` quirk only two template rules can ever
render — the default rule and `scripted_practice`. Scripted is inherently
arc-bounded (finite script lines), so it is untouched; the swap targets the
default rule only.

## Threading

- `integration.session_shape_enabled()` reads `PEDAGOGY_ENGINE_SESSION_SHAPE`
  beside the other `*_enabled()` readers.
- `resolve_assignment_system_prompt` passes `session_shape=session_shape_enabled()`
  into `compile_prompt_plan`, which sets `PromptPlan.session_shaped: bool = False`
  (flag AND `session_shaped(gate)` — flag off or gate absent ⇒ `False`).
- `render_assignment_prompt`: when `plan.session_shaped`, the arc lines ride in
  the stance directly after the D2 `task_posture` slot (new
  `_build_tutor_stance` param, same pattern as `task_posture_lines`), and
  `build_task_template_prompt(..., session_shaped=True)` performs the close
  swap. **Both surfaces** — attention span is not an ASR phenomenon; typed
  sessions drag too.
- `assignment_resolver` importing `pedagogy.session_shape` is boundary-clean
  (pure→pure; the resolver already imports `pedagogy.routing`).
- Two-flag invariant (same as D2): the gate object only exists when
  `PEDAGOGY_ENGINE_PROFICIENCY_GATE=1`. `SESSION_SHAPE=1` with
  `PROFICIENCY_GATE=0` is inert, never an error.
- `chat.py` is untouched — the existing gate compute already carries
  `age_years`.

## L8 honesty (plan preview)

`serialize_plan_preview` adds, **only when `plan.session_shaped`**:

```json
"sessionShape": {"shaped": true, "source": "age"}
```

Dormant today for the same reason as D1's `proficiencyGated` and D2's
`taskPosture` (the teacher preview serves the student-agnostic base plan —
LIMITATIONS (bbb)); added anyway so all three young-learner keys activate
together the moment a per-student preview surface exists.

## Acceptance (observable behavior)

- Flag off (or `PROFICIENCY_GATE=0`, or gate `None`, or no `age_years`, or
  age > 12): every assignment prompt byte-identical, voice and text, including
  the resolve seam; preview contains no `sessionShape` key; full suites green.
- Flag on + shaped learner (child age via any gate branch): stance contains
  the three arc lines on BOTH surfaces; the rendered default template contains
  the bounded close phase and completion line and does NOT contain "Close only
  after the learner has clearly demonstrated"; preview shows
  `sessionShape.shaped: true`.
- Flag on + adult (no age / age > 12, any proficiency): byte-identical to
  flag-off — an assessed-novice adult is NOT shaped.
- Scripted_practice: template byte-identical shaped vs not (arc lines still
  present in stance).
- Pure-module totality: `session_shaped` never raises on junk input.

## Rollout

Ship behind the flag (cloudbuild substitution
`_PEDAGOGY_ENGINE_SESSION_SHAPE: '0'`) → REPLACE-safety audit → deploy inert →
flip (`--update-env-vars` + cloudbuild default `'0'`→`'1'` for durability) →
LIMITATIONS entry + roadmap tick. Prompt-internal behavior: runtime evidence
is flag + unit tests; behavioral burn-in rides KR voice dogfooding (same
posture as D1/D2/D4). Rollback: flip the one flag; no persistence, no
migration, no frontend change anywhere in this slice.

## Decision Log

- **Approach A (prompt posture) over B/C (human, 2026-07-05).** (B) a
  deterministic wrap-up nudge riding the coach-chip round trip rejected *for
  now*: real enforcement, but it adds a third source to the same-turn
  coachNote merge seam (5a83b67) and the evidence is too weak to buy that
  complexity — promoted only if KR dogfooding shows the tutor ignoring the
  prompt arc. (C) a teacher-facing session-length knob + student progress UI
  rejected: new product surface on the weakest evidence in the D-series.
- **Age-only key, not D2's `gated OR age` key.** YL50/YL45 have no proficiency
  arm; shortening adult-novice sessions would be evidence-free. The gate
  object is shared plumbing, not a shared predicate (D2 set the precedent of
  per-item keys).
- **Form-swap the unbounded close rule instead of stacking a contradicting
  stance line.** Text surface ordering would let the template win; voice
  adherence degrades under contradiction. D2 `cap_follow_up_pressure`
  precedent.
- **Turn anchor "about 12–16 learner turns" is a stated heuristic**, not a
  measured constant: ~15 min structured-1:1 (YL50) at realistic voice exchange
  cadence. Telemetry already logs `student_turn_count` +
  `estimated_speaking_time_seconds` per session, so the anchor is checkable
  against real KR sessions later — open question 4 in the research report.
- **Both surfaces** (attention is modality-independent; D2 precedent, D4
  contrast).
- **Scripted_practice untouched** — already arc-bounded by construction
  (finite script); a swap there would be speculative.
- **Deferred, recorded:** approach B (turn-budget wrap nudge on the chip
  round trip); session-shape telemetry check (does the 12–16 anchor match
  real KR session curves — research open question 4); teacher-visible session
  length knob (approach C); threading shape into S3.2 chip prompts.

## Surprises & Discoveries

- The default task template's close phase (*"Close only after the learner has
  clearly demonstrated the assignment success criteria"*,
  `assignment_resolver.py`) is an active anti-YL50 instruction for struggling
  young learners — D6 is not adding a missing nicety, it is bounding a live
  harmful-for-children rule. Found by code read, not research read (same
  lesson as D2's pressure phrase).
- Only two template rules can render on the live path (default +
  `scripted_practice`, thanks to the D3 byte-identity quirk), which shrank the
  swap surface from five rules to one.
- Session-shape telemetry already exists (`student_turn_count`,
  `estimated_speaking_time_seconds` roll per turn) — measurement needs zero
  new code, only a query, when the anchor gets validated against KR pilots.

## Outcomes & Retrospective

Shipped same-day (2026-07-05), single-session direct implementation via the
ExecPlan track (`docs/doperpowers/execplans/2026-07-05-pedagogy-yl-session-shape.md`),
worktree branch `d6-session-shape`, 3 commits merged to `main`. 19 new tests in
`backend/tests/test_pedagogy_session_shape.py`; full backend suite 1816 OK / 15
skipped (baseline 1797) — golden S1 render tests passed unmodified, proving
byte-identity off. Review: the codex dispatch failed (revoked OAuth refresh
token — interactive re-login is user-only), so the fallback Claude Opus 4.8
high review ran per repo owner rule: verdict READY-TO-MERGE, 0 major, 1 minor
(the dormant-preview-key cross-reference in LIMITATIONS (bbb) did not
enumerate `sessionShape` — fixed in the cutover doc pass), plus the D3-quirk
adjudication that a persisted scripted row with `SCRIPTED_TASKS` off correctly
receives the bounded close when shaped (degradation and child-bounding intents
coincide). Deployed inert rev 00105 (REPLACE audit: zero mismatches, new flag
`'0'`) → flipped rev `00106-z6w` → prod `/` and `/ko/` 200, flag verified live
→ cloudbuild default bumped `'1'`; LIMITATIONS (ccc) added. One test-authoring
slip during implementation (byte-identity fixture compared a D1-gated adult
against the no-gate base — a D1 difference, not a D6 one) was the only
deviation from plan. Behavioral burn-in rides KR voice dogfooding alongside
D1/D2/D4; the 12-16-turn anchor validation against `student_turn_count`
telemetry (research open question 4) is the promotion gate for approach B.

## Revision Notes

- v1 2026-07-05 — initial spec from the approved design (approach A; B and C
  rejected/deferred in the Decision Log).
- v2 2026-07-05 — cutover: status LIVE (rev `00106-z6w`), Outcomes &
  Retrospective written; no design changes.
