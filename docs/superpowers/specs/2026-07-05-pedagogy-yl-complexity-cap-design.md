# Young-Learner D2 — Task-Complexity Cap + 8-10 Turbulence Fallback

Status: LIVE — CUT OVER 2026-07-05 (`PEDAGOGY_ENGINE_COMPLEXITY_CAP=1`, rev
`lingual-app-00104-rd6`, cloudbuild default `'1'`; deployed inert on rev 00103
then flipped)
Evidence: `docs/Pedagogy Research/young-learners/RESEARCH_YL_GROUNDING.md` YL19 / YL20 / YL21 / YL25
Delta analysis: `docs/Pedagogy Research/young-learners/ENGINE_DELTA.md` §2 D2
Roadmap: `docs/Pedagogy Research/young-learners/KOREA_ENTRY_ROADMAP.md`

## Purpose

Three findings put a ceiling on how much *coordination* our conversation tasks
may demand from 7-13 learners:

- **YL19** — real-time perspective-tracking is still non-adult at the top of
  10-13: even a well-assessed 12-year-old cannot be run at the secondary (13+)
  opinion-gap/decision complexity baseline. This is an **age** finding — it
  applies regardless of proficiency.
- **YL20/YL21** — 8-10 is a high-variance collaboration zone, and negotiation
  matures from *reactive repair* to *proactive prevention* only across the
  9/10 hinge. The right response is scaffold-**fallback** behavior (the AI
  absorbs more of the coordination load when the learner falters), not a hard
  band switch.
- **YL25** — the 1:1 dyadic format is the favorable one; already our shape,
  nothing to change.

Two code realities shape the design. First, the per-type task templates are
dead in the live render path (the `task_type=""` quirk, preserved by D3 for
byte-identity), so the operative surface is the TUTOR STANCE block. Second,
the stance's own output line at `follow_up_pressure="high"` says *"actively
press for elaboration, comparison, and justification"* — stacked comparison
and justification is exactly the perspective-coordination demand YL19 caps, so
a real cap must also cap that phrase, not just add lines.

## The cap key (who gets it)

`capped = gate.gated OR (gate.age_years is not None and gate.age_years <= AGE_PROXY_MAX_AGE)`

- `ProficiencyGate` gains `age_years: int | None = None`, and
  `compute_proficiency_gate` populates it on **every** branch — including the
  assessment branches. The field exists precisely so an assessed-Intermediate
  11-year-old (ungated by D1, squarely inside YL19's population) still gets
  the cap. Frozen-dataclass default keeps existing positional constructions
  and equality tests valid.
- Zero new reads: the D1 reader's single profile read already carries `age`.
- Constant reuse: `AGE_PROXY_MAX_AGE = 12` (13 is where the secondary engine's
  own validated baseline begins; see Decision Log).
- D1 and D2 key differently on purpose: the research splits them — feedback
  direction is proficiency-gated (YL12 → D1), task-complexity is age-gated
  (YL19 → D2). The gate object is shared plumbing, not a shared predicate.

## New pure module `backend/services/pedagogy/task_posture.py`

Mirrors `proficiency_gate.py`/`asr_posture.py` discipline: stdlib-only, total
functions, no DB/OpenAI imports (invariant 7a).

- `complexity_capped(gate: Any) -> bool` — the key above; `None`/malformed →
  `False`.
- `task_posture_lines() -> list[str]` — two clusters, both surfaces:
  - *Coordination cap (YL19):* one question or one decision per turn — never
    stack multi-factor comparison or justification demands; the tutor keeps
    the task state (who knows what, what is settled, what is next) explicit,
    restating it in one simple line whenever it changes — never rely on the
    learner to track the tutor's hidden information or earlier state.
  - *Turbulence fallback (YL20/YL21):* if the learner stalls or gives minimal
    answers twice in a row, absorb the coordination load — restate where you
    both are in one simple line, take the next task step yourself, and hand
    back a smaller piece (one choice or one short question); check
    understanding *before* building on a step rather than repairing after a
    breakdown (below the 9/10 hinge, learner negotiation is reactive, so
    prevention is the tutor's job).
- `cap_follow_up_pressure(pressure: str) -> str` — `"high"` → `"balanced"`,
  everything else passes through. Applied even against a teacher-explicit
  `high` (bounded nudge, D1 decision-2 precedent: only the harmful FORM is
  overridden — the tutor still presses for one more detail, it just stops
  pressing for comparison/justification).

## Threading

- `integration.complexity_cap_enabled()` reads `PEDAGOGY_ENGINE_COMPLEXITY_CAP`
  beside the other `*_enabled()` readers.
- `resolve_assignment_system_prompt` passes `complexity_cap=complexity_cap_enabled()`
  into `compile_prompt_plan`, which sets `PromptPlan.complexity_capped: bool = False`
  (flag AND `complexity_capped(gate)` — flag off or gate absent ⇒ `False`).
- `render_assignment_prompt` / `_build_tutor_stance`: when
  `plan.complexity_capped`, the posture lines ride in the stance directly
  after the `asr_block` slot, and the pressure phrase is capped. **Both
  surfaces** — perspective coordination is modality-independent (unlike D4's
  voice-only ASR lines).
- Dependency: the gate object only exists when `PEDAGOGY_ENGINE_PROFICIENCY_GATE=1`
  (the D1 reader is the single profile read). D2 is therefore a two-flag
  invariant like S3.3↔COACH_CHIPS: `COMPLEXITY_CAP=1` with
  `PROFICIENCY_GATE=0` is inert, never an error. Both are live in prod.
- `scripted_practice` assignments get the same lines when capped — no
  special-casing (in the scripted flow the tutor already owns all
  coordination; the lines are compatible, and a carve-out is speculative).

## L8 honesty (plan preview)

`serialize_plan_preview` adds, **only when `plan.complexity_capped`**:

```json
"taskPosture": {"complexityCapped": true, "source": "proficiency" | "age"}
```

`source` is `"proficiency"` when `gate.gated`, else `"age"`. The raw age value
is never serialized. Preview shape is unchanged when not capped (D1 precedent).

Honesty about the honesty key (codex review, adjudicated): today NO live
surface renders it. The teacher plan-preview route serves the student-agnostic
BASE plan (no gate can exist there — an assignment has many students), and the
session-create snapshot extracts only `recycling`. D1's `proficiencyGated` key
has been equally dormant since it shipped — both keys activate the moment a
per-student preview surface exists, which is deferred scope (below). Recorded
in LIMITATIONS at cutover so nobody reads the preview as showing per-student
gating.

## Acceptance (observable behavior)

- Flag off (or `PROFICIENCY_GATE=0`, or gate `None`, or adult-established
  gate): every assignment prompt byte-identical, voice and text; preview
  contains no `taskPosture` key; full suites green.
- Flag on + capped learner (each key branch: assessed-novice; assessed-
  established with `age_years=10`; age-proxy-only): stance contains the
  coordination-cap and turbulence-fallback lines on BOTH surfaces; a
  teacher-explicit `follow_up_pressure="high"` renders the balanced phrase
  ("comparison, and justification" absent); preview shows
  `taskPosture.complexityCapped` with the correct `source`.
- Flag on + uncapped learner (adult established, no age): byte-identical to
  flag-off; teacher `high` pressure phrase unchanged.
- `ProficiencyGate` age field: existing D1 tests (positional construction,
  equality, serialization shape) pass unmodified; `serialize_proficiency_gate`
  output unchanged.
- Pure-module totality: `complexity_capped` never raises on junk input.

## Rollout

Ship behind the flag (cloudbuild substitution `_PEDAGOGY_ENGINE_COMPLEXITY_CAP: '0'`)
→ REPLACE-safety audit (live env vs substitution defaults 1:1) → deploy inert
→ flip (`--update-env-vars` + cloudbuild default `'0'`→`'1'` for durability) →
LIMITATIONS entry + roadmap tick. Prompt-internal behavior: runtime evidence is
flag + unit tests; behavioral burn-in rides KR voice dogfooding (same posture
as D1/D4). Rollback: flip the one flag; no persistence, no migration, no
frontend change anywhere in this slice.

## Decision Log

- **Approach 1 (posture slice + age-aware key) over 2/3 (human, 2026-07-05).**
  (2) reuse-D1-gate-only rejected: misses assessed non-novice children — the
  actual YL19 population — and leaves the comparison/justification pressure
  live for capped learners. (3) young-learner task-template variants +
  fixing the `task_type=""` quirk rejected: changes every live assignment
  prompt — same blast-radius rejection as D3/D4's approach 3; revisit only
  with burn-in evidence.
- **Age ceiling stays 12 (`AGE_PROXY_MAX_AGE`), not 13.** YL19 arguably
  extends the cap through 13, but 13+ is the population the secondary engine
  was actually validated on; keeping one constant keeps one boundary story.
  Revisit only with KR pilot evidence from 13-year-olds.
- **Pressure cap overrides teacher-explicit `high`.** Bounded nudge (D1
  decision-2 precedent): YL19 indicts the demand form itself, so honoring the
  teacher preference below the cap would preserve the harm; only the FORM is
  replaced (balanced press instead of comparison/justification press).
- **Both surfaces, unlike D4.** Perspective coordination is not an ASR
  phenomenon; text learners coordinate too. Voice-only would have halved the
  blast radius for no evidentiary reason.
- **One flag, one key for both halves.** YL20/21's turbulence zone is
  nominally 8-10, but we have no fine-grained age banding worth a second key —
  the fallback lines are harmless above the zone (high-variance is soft), and
  a second flag/key would be speculative structure.
- **No scripted_practice carve-out** (YAGNI — tutor already owns coordination
  there; lines are compatible).
- **Deferred, recorded:** S5 director runtime turbulence detection; threading
  the cap into S3.2 chip prompts / S3.3 thresholds; a teacher-visible
  class-level knob; a per-student plan-preview surface (would activate the
  dormant D1+D2 honesty keys — codex-review adjudication); template variants
  (approach 3).

## Surprises & Discoveries

- The `follow_up_pressure="high"` stance phrase ("press for elaboration,
  comparison, and justification") turned out to BE the YL19 demand — the cap
  had to touch an existing line, not merely add new ones. Found by reading the
  stance builder, not the research.
- D1's gate object had no age on its assessment branches — the age-gated vs
  proficiency-gated split the research makes (YL12 vs YL19) required carrying
  age through all branches, which D1 alone never needed.

## Outcomes & Retrospective

Shipped same-day (2026-07-05), single-session direct implementation (no
subagent fleet — single-layer backend slice) via the ExecPlan track
(`docs/doperpowers/execplans/2026-07-05-pedagogy-yl-complexity-cap.md`).
4 worktree commits; 23 new tests; full backend suite 1797 OK / 15 skipped;
D1's 19 tests passed UNMODIFIED — the `field(compare=False)` choice made the
spec's compatibility promise literally true. Codex (gpt-5.5 high) review: one
major finding (the preview honesty key renders nowhere live — the teacher
plan-preview is student-agnostic), adjudicated as D1's identical shipped
posture and recorded in v2 + LIMITATIONS (bbb) rather than expanding scope;
all other invariants (byte-identity, key logic, singleton safety, pressure-cap
layer, two-flag inertness) verified clean. Deployed inert rev 00103 (REPLACE
audit: zero mismatches) → flipped rev 00104 → prod healthy (`/` and `/ko/`
200). Gated behavior is prompt-internal; behavioral burn-in rides KR voice
dogfooding alongside D1/D4. Lesson: the "cap" was only real because code
reading found the `high`-pressure phrase IS the YL19 demand — evidence-to-code
mapping needs the code read, not just the research read.

## Revision Notes

- v1 2026-07-05 — initial spec from the approved design (approach 1).
- v2 2026-07-05 — post-review: documented that the `taskPosture` preview key
  (like D1's `proficiencyGated`) is dormant today — the assignment-level
  teacher preview is student-agnostic; per-student preview recorded as
  deferred scope (codex major finding, adjudicated as recorded cross-slice
  posture, not a D2 regression).
