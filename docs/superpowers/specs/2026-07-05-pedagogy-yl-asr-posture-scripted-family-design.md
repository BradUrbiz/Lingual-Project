# Young-Learner D4+D3 — Child ASR Posture + Scripted-Practice Task Family

Status: LIVE — CUT OVER 2026-07-05 (`PEDAGOGY_ENGINE_SCRIPTED_TASKS=1` + `PEDAGOGY_ENGINE_ASR_POSTURE=1`, rev `lingual-app-00102-vbl`, cloudbuild defaults `'1'`, Alembic 0004 on prod)
Evidence: `docs/Pedagogy Research/young-learners/RESEARCH_YL_GROUNDING.md` YL27 / YL28 / YL30 / YL31 / YL34 (D4); YL30 (D3)
Delta analysis: `docs/Pedagogy Research/young-learners/ENGINE_DELTA.md` §2 D3, D4
Roadmap: `docs/Pedagogy Research/young-learners/KOREA_ENTRY_ROADMAP.md` (D4+D3 = the child-voice reliability pair)

## Purpose

Child speech breaks the engine's ASR assumptions in two ways. First, recognition
is unreliable and *context*-conditioned — WER is age-graded up to ~7-fold (YL27)
and task format moves it as much as age (scripted-read is ~7-8× more reliable
than spontaneous speech, YL30). Second, after a misrecognition children
hyperarticulate and raise pitch, so an identically repeated prompt degrades the
retry (YL34). Meanwhile the engine document declares invariant 4 ("a mishearing
must never be scored as a learner error") but **no line of the live tutor prompt
implements it** — it exists only in the S3.1 coach-review prompt
(`coach_review.py:159,210`).

This slice ships the two levers:

- **D3** — a `scripted_practice` task family (model → repeat → vary), the ASR
  reliability lever, as the **first teacher-selectable task type** in the
  builder (human decision 2026-07-05: option A, teacher-selectable, over a
  gate-triggered auto warm-up).
- **D4** — the child ASR posture: invariant 4 finally lands in the live voice
  prompt for everyone, proficiency-gated learners additionally get the
  no-identical-reprompt/downshift retry posture, and the coach track's
  *evidence thresholds* rise for gated learners (the concrete meaning of
  "confidence thresholds" in a stack with no numeric ASR confidence — the
  realtime tutor hears audio natively and `gpt-realtime-whisper` exposes none).

D4 deliberately picks up the seam D1 deferred: threading the proficiency gate
into S3.3 promote-back thresholds and the S3.2 chip prompt.

## Flags

Two independent cutovers, both `default '0'` in cloudbuild, byte-identical off:

- `PEDAGOGY_ENGINE_SCRIPTED_TASKS` (D3) — gates route validation acceptance,
  the `scriptedTasksEnabled` field the builder consumes, AND the template /
  output-policy passthrough (threaded as a boolean from
  `resolve_assignment_system_prompt`, keeping the renderer pure) — so flipping
  it off rolls persisted scripted rows back to the default template.
- `PEDAGOGY_ENGINE_ASR_POSTURE` (D4) — gates the voice stance lines, the
  promote-back delta, and the chip-prompt caution line.

Helpers live in `backend/services/pedagogy/integration.py` beside the other
`*_enabled()` readers.

## D3 — `scripted_practice` design

### Enum extension (three sites + migration)

- Route validation `backend/routes/curriculum_admin.py:350`: accept
  `scripted_practice` **only when `scripted_tasks_enabled()`** (off ⇒ the
  existing `Invalid taskType.` 400). Additional guard: a scripted assignment
  requires ≥1 of `targetExpressions`/`targetVocabulary` (they are the script) ⇒
  else 400 with a distinct message.
- PG: `backend/db/models/assignment.py:71` CheckConstraint gains
  `'scripted_practice'`; Alembic migration `0004_scripted_practice_task_type`
  drops and recreates the named `task_type` CHECK with explicit ops (the
  baseline's metadata-bootstrap pattern is first-migration-only). The
  constraint is NOT flag-conditional — schema accepts the value regardless;
  inert until rows exist.
- Frontend union `frontend/src/types/assignment.ts:33`.

### Selective template passthrough (the load-bearing quirk)

The render path today passes `task_type=""` into both
`build_task_template_prompt` (`render/assignment_prompt.py:68`) and
`normalize_output_policy` (`plan.py:141`, mirrored at
`assignment_resolver.py:1005`), so the per-type `_TASK_TEMPLATE_RULES` and
per-type output-policy derivation are dead in the live path — every assignment
gets the default template. **Preserve that for the four existing types**; pass
the real task type through *only* when it equals `scripted_practice` AND the
flag boolean threaded from the integration seam is on (the renderer stays
pure — `resolve_assignment_system_prompt` reads the env). Existing assignment
prompts stay byte-identical (golden equality tests), and a pre-existing
scripted row degrades to the default template the moment the flag is
reverted — the flip is a real template rollback lever, not just a creation
gate. (v1 of this spec said "no flag check in the renderer", which contradicted
its own rollback sentence; the codex review caught the implementation following
the former — resolved in favor of the rollback semantics.)

### Template content (`_TASK_TEMPLATE_RULES['scripted_practice']`)

In-repo versioned strings per engine doc §8 (the task library's first real
keyed entry). Shape:

- headline: scripted repeat-after practice; the teacher's target expressions
  are the script — model each line, learner repeats, then varies briefly.
- phases: (1) set the scene in one line, model the first script line clearly,
  invite the repeat; (2) after each successful repeat, prompt ONE short
  variation of the same line (swap a word / answer it) before the next line;
  (3) close with a quick re-performance of the practiced lines without the
  model.
- completion: every script line attempted at least once (repeat + one
  variation).
- extra lines appended by the builder function when the type is scripted:
  - the enumerated script lines from `mapping.targetExpressions`
    (+ `targetVocabulary` items as fallback/extra lines);
  - the YL34 retry rule *inside the task*: if a repeat misses, model the line
    once more slowly — never ask for the same line more than twice in a row;
    vary it or move on;
  - short-turn allowance: single-line learner turns are correct here; do not
    press for longer turns during repeats.

### Output policy scripted branch

`_derived_output_policy_defaults` (`policies.py:114`) gets an **early return**
for `scripted_practice`: `min_student_turn_words=3`,
`follow_up_pressure="light"`, `allow_clarification_requests=True` — placed so
the evidence-minTurns and accuracy-first bumps cannot re-raise the word floor
(repeat-after turns are legitimately short). Teacher-explicit `outputPolicy`
still overrides via `normalize_output_policy`, as everywhere.

### Teacher surface

- Builder (`TeacherAssignmentBuilderPage.tsx`, manual/non-Canvas flow only —
  Canvas-derived assignments keep the conversation default in v1, LIMITATIONS
  entry): a "연습 형식 / Practice format" radio — conversation (default) vs
  scripted repeat-after — mutually exclusive with the custom-prompt entry mode.
  Selected ⇒ `taskType: 'scripted_practice'` in the create payload.
- Visibility gated by `scriptedTasksEnabled: bool` added to the class-data
  response the builder already loads (`loadClassData`), following the
  `debriefEnabled` pattern (`curriculum_admin.py:898`).
- i18n: `teacher.builder.format.*` keys in both `en.json`/`ko.json` (합쇼체),
  parity test green.
- Student surface: zero changes. The tutor carries the flow; `plan-preview`
  already surfaces `taskType` (L8 honesty for free).

## D4 — child ASR posture design

### New pure module `backend/services/pedagogy/asr_posture.py`

Mirrors `proficiency_gate.py` discipline (stdlib-only, total functions):
`asr_stance_lines(proficiency_gated: bool, surface: str) -> list[str]`.

- Returns `[]` unless `surface == "voice"` — typed text has no ASR; **text
  prompts are untouched** by this whole slice.
- Baseline line (ALL learners, flag on): if not confident what the learner
  said, briefly confirm meaning instead of correcting; never treat a possible
  mishearing as a learner error (invariant 4, first live-path implementation).
- Gated additions (YL34 + downshift): when asking for another try after an
  unclear/missed attempt, never repeat the question or model sentence
  word-for-word — rephrase more simply, offer a two-option choice, or model
  the target once more slowly; if a second attempt still fails, move on and
  revisit later.

### Threading

`resolve_assignment_system_prompt` (integration.py:147) computes
`asr_posture=asr_posture_enabled()` and passes it to
`render_assignment_prompt`, which appends the lines into the TUTOR STANCE
block (voice keeps critical-rules-last; the lines ride inside the stance the
same way `affect_block` does). The gated variant keys on the already-threaded
`plan.proficiency_gate` — zero extra reads on the prompt path.

### Coach-track evidence thresholds (the D1-deferred seam)

- `decide_promote_back` (`promote_back.py:80`) accepts
  `threshold_delta: int = 0`, added to both regular and hard-target
  thresholds; cooldown and per-session cap unchanged.
- `coach_chip_service.py` (the S3.2/S3.3 orchestrator): when
  `asr_posture_enabled()`, compute the proficiency gate for the student (reuse
  `compute_student_proficiency_gate`; one profile read per coach round-trip —
  noise next to its existing transcript reads + LLM call; fail-open ungated)
  and (a) pass `threshold_delta=1` to promote-back when gated, (b) add one
  caution line to the chip-generation prompt when gated: transcripts of this
  learner's speech may contain recognition errors — do not base a chip on
  wording you are not confident was actually said.

## Acceptance (observable behavior)

- Both flags off: every existing prompt byte-identical (golden equality,
  voice+text, gated and ungated); create route rejects `scripted_practice`;
  builder shows no format radio; full suites green.
- `PEDAGOGY_ENGINE_SCRIPTED_TASKS=1`: teacher can create a scripted assignment
  (with ≥1 target expression; without ⇒ 400); its system prompt contains the
  scripted template with the enumerated script lines and the YL34 retry rule;
  its output policy floors at 3 words / light pressure; plan-preview shows
  `taskType: scripted_practice`; the PG insert passes the new CHECK; creating
  with flag off still 400s.
- `PEDAGOGY_ENGINE_ASR_POSTURE=1`: every VOICE assignment prompt contains the
  baseline mishearing line; TEXT prompts are byte-identical to flag-off;
  proficiency-gated learners' voice prompts additionally contain the
  no-identical-reprompt/downshift lines; promote-back for a gated learner
  requires one more repeat than ungated; the chip prompt for a gated learner
  carries the caution line; db failure in the coach-path gate read ⇒ ungated
  behavior, never a 500.
- Migration 0004 upgrades a baseline DB in place (constraint swap), and
  `scripted_practice` inserts succeed after it.

## Rollout

Ship behind both flags (cloudbuild substitutions default `'0'`) → REPLACE-safety
audit (live env vs substitution defaults 1:1) → deploy inert → runtime-verify
via playwright (test teacher creates a scripted assignment after flip; student
bootstrap shows the type) → flip flags (cloudbuild defaults `'0'`→`'1'` for
durability) → LIMITATIONS/TASKS/TECH_SPEC/ROADMAP updates. D4's gated prompt is
prompt-internal (not headlessly observable) — runtime evidence is flag + unit
tests; behavioral burn-in rides KR voice dogfooding, same posture as D1.
Rollback: `--update-env-vars` per flag; scripted rows degrade to the default
template if D3 is reverted (documented above).

## Decision Log

- **Teacher-selectable task type over gate-triggered auto warm-up (human,
  2026-07-05).** Options: (A) builder-selectable `scripted_practice`; (B)
  proficiency-gated automatic pretask warm-up inside existing assignments; (C)
  A now + B deferred. Human chose A. Rationale: native fit for the KR academy
  (hagwon) authoring culture, consistent with the teacher-designed→AI-executed
  spine (D8), and it labels pronunciation evidence at the assignment level. B
  remains a possible follow-up but is NOT scheduled.
- **Approach 1 over 2/3 (human, 2026-07-05).** (2) prompt-only D4 rejected:
  leaves "confidence thresholds" unimplemented and the D1-deferred coach-track
  seam open. (3) fixing the `task_type=""` quirk for all four legacy types +
  conditioning the chip fast gate rejected: changes every live assignment
  prompt — blast radius incompatible with the byte-identical-off discipline;
  revisit only with burn-in evidence.
- **Selective passthrough, not a global quirk fix.** The dead per-type
  templates for information_gap/opinion_gap/decision_making stay dead in this
  slice; only `scripted_practice` passes its real type. Byte-identity for all
  existing assignments is the invariant being protected.
- **No numeric confidence thresholds.** The stack exposes none (realtime tutor
  hears audio natively; whisper-class STT returns no scores). D4 translates
  "age/context-conditioned confidence thresholds" into (i) prompt posture and
  (ii) coach-track evidence thresholds keyed on the D1 proficiency gate —
  age-conditioned via the gate's age≤12 proxy, context-conditioned via
  voice-surface-only + the D3 task format lever.
- **Script source = existing target fields.** No new "script" content field;
  `targetExpressions` (+vocabulary fallback) already carry teacher intent
  (YAGNI). Revisit only if pilot teachers ask for line-level authoring.
- **Voice-only stance lines.** Text input has no ASR; halving the blast radius
  and keeping text goldens untouched.

## Surprises & Discoveries

- Invariant 4 was never implemented in the live tutor prompt — only in the
  S3.1 coach-review prompt. D4 is the invariant's first live-path landing, not
  a young-learner-only add-on.
- The per-type task templates and per-type output-policy derivation are dead
  code in the live render path (`task_type=""` at three call sites), preserved
  for byte-equivalence with the retired legacy builder. D3 is the first task
  type whose template actually fires.
- Teachers have never chosen a task type: the builder only ever sets
  `custom_prompt`; everything else defaults to `decision_making`
  (`curriculum_admin.py:348`, PG server_default). D3's radio is the product's
  first task-type authoring affordance.
- The live CHECK constraint is named `ck_assignments_task_type`, not the
  model's bare `name='task_type'` — the 0001 baseline bootstrapped through
  `NAMING_CONVENTION` (`backend/db/base.py`), which `op.create_check_constraint`
  does not apply. The impl agent caught this by introspecting
  `Assignment.__table__.constraints`; a migration against the bare name would
  have failed in prod.
- Codex review (gpt-5.5 high) caught the one real defect: the renderer passed
  a persisted scripted row's type through with the flag OFF, breaking both the
  byte-identical-off invariant and the spec's own rollback promise. Fixed by
  threading the flag boolean through `compile_prompt_plan` /
  `render_assignment_prompt` from the seam (+3 tests, incl. a flag-off
  byte-equality test against a legacy-type row).

## Outcomes & Retrospective

Shipped same-day (2026-07-05). Built by two parallel Sonnet worktree agents
(backend 1771-test green incl. 40 new; frontend 461-test green incl. 9 new),
codex (gpt-5.5 high) third-person review, deployed inert rev 00101 →
flipped rev 00102, prod-verified end-to-end: builder radio rendered live
(`scriptedTasksEnabled: true`), scripted assignment created on the Korean bed
("따라 말하기 검증 (D3 runtime)", `eSE3NAktK0xI6kuTUaM9`, published — PG
5-value CHECK passed, list read PG-authoritative), plan-preview returned
`taskType: scripted_practice` with the target expression as script.

Two defects found after "green tests", both worth remembering:
1. Codex caught the renderer passing a persisted scripted row's type with the
   flag OFF (broke byte-identical-off + the spec's rollback promise) — the
   impl agent had followed the spec's self-contradictory v1 sentence. Fixed by
   threading the flag from the seam; +3 tests.
2. Migration 0004 failed on prod first run: this alembic env applies
   NAMING_CONVENTION to op names, so the pre-prefixed constraint name
   double-wrapped (`ck_assignments_ck_assignments_task_type`). Unit tests
   could not catch it (no PG harness); prod transaction rolled back cleanly.
   Fixed to the bare name; re-applied; verified via `pg_get_constraintdef`.

D4's gated behavior remains unit-proven only (prompt-internal) — behavioral
burn-in rides KR voice dogfooding on the scripted bed assignment.

## Revision Notes

- v1 2026-07-05 — initial spec from the approved design (approach 1, option A).
- v2 2026-07-05 — post-review: flag now gates the template/output-policy
  passthrough at the integration seam (codex finding); v1's "no flag check in
  the renderer" sentence removed as self-contradictory with the rollback
  promise.
