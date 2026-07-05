# Young-Learner D6 — Session Shape as a Band Parameter (PEDAGOGY_ENGINE_SESSION_SHAPE)

This ExecPlan is a living document. The sections `Progress`, `Surprises & Discoveries`,
`Decision Log`, and `Outcomes & Retrospective` must be kept up to date as work proceeds.
Maintained per the doperpowers execplan track's PLANS.md contract (the reference lives in
the doperpowers plugin, not this repo; its requirements are embedded here by construction —
self-contained, novice-guiding, outcome-focused).

Approved design spec (committed): `docs/superpowers/specs/2026-07-05-pedagogy-yl-session-shape-design.md`.
This plan embeds everything needed; the spec is the why-record, this file is the how-record.

## Purpose / Big Picture

Lingual's AI tutor runs teacher-designed speaking practice for school students. For young
learners (the Korea ages-7-13 entry market) the tutor currently has NO concept of session
shape: a practice session ends only when the student presses "End session", the tutor never
paces toward a close, and the default task template actively instructs it to "Close only
after the learner has clearly demonstrated the assignment success criteria" — for a
struggling 8-year-old that is an instruction to stretch the session past any child's
attention span (research finding YL50: ~15 minutes is the honest ceiling even in a
favorable structured 1:1 setting).

After this change, when the feature flag `PEDAGOGY_ENGINE_SESSION_SHAPE` is on and the
learner is a child (profile age 1-12), every assignment tutor prompt (voice and text)
gains three "arc" lines — short segments, steer to a natural close after about 12-16
learner turns, prefer re-running the same task shape with variations over inventing new
scenarios (YL45) — and the default task template's unbounded close rule is replaced by a
bounded one that permits a warm close on partial success. With the flag off, or for any
non-child learner, every prompt is byte-for-byte identical to today. You can see it
working by running the new unit tests (they render prompts both ways and assert the exact
lines), and after deploy by the flag being live in Cloud Run env.

## Progress

- [x] (2026-07-05) Design approved by the human (approach A: prompt posture only); spec committed as `5c4e8b4`.
- [x] (2026-07-05) All code seams read and embedded below (renderer is the sole live call site for both `_build_tutor_stance` and `build_task_template_prompt`).
- [x] (2026-07-05) M1: pure module `session_shape.py` (age-only key + 3 arc lines + bounded strings).
- [x] (2026-07-05) M2: plan threading (`PromptPlan.session_shaped`, compile param, `sessionShape` preview key).
- [x] (2026-07-05) M3: renderer + resolver (stance `session_shape_lines` param + `shape_block`, template identity-checked close swap).
- [x] (2026-07-05) M4: `session_shape_enabled()` + resolve threading + cloudbuild ('0') + import probe + `backend/CLAUDE.md`; 19 new tests; full suite 1816 OK / 15 skipped (baseline 1797 + 19).
- [x] (2026-07-05) M5: exit gate — codex dispatch FAILED (revoked refresh token; interactive re-login is user-only) → fallback per repo owner rule: Claude Opus 4.8 high whole-branch review. Verdict READY-TO-MERGE; 0 major, 1 minor (LIMITATIONS (bbb) cross-ref does not enumerate `sessionShape`; fold into the M6 cutover docs), nits recorded. Merged to main + pushed.
- [x] (2026-07-05) M6: REPLACE audit zero mismatches (new flag the only sub not live, at '0') → deploy inert rev `lingual-app-00105-nls` (build 5m37s, image `fa8731a`, in-build tests green) → flip rev `lingual-app-00106-z6w` → prod `/` + `/ko/` 200, flag=1 verified live → cloudbuild default `'1'` + LIMITATIONS (ccc) + (bbb) enumeration fix + roadmap LIVE row + spec v2 retro.

## Surprises & Discoveries

- Observation: the default task template's close phase is an active anti-YL50 instruction
  ("Close only after the learner has clearly demonstrated the assignment success
  criteria") — D6 is bounding a live harmful-for-children rule, not adding a nicety.
  Evidence: `_DEFAULT_TASK_TEMPLATE_RULE["phases"][2]` in
  `backend/services/assignment_resolver.py` (~line 292).
- Observation: only two template rules can render on the live path — the D3 byte-identity
  quirk passes `task_type=""` for all four legacy types (→ default rule), and the real
  type only for `scripted_practice` while its flag is on. The swap surface is one rule.
  Evidence: `render_assignment_prompt` line ~109 (`plan.task_type if (scripted_tasks and
  plan.task_type == "scripted_practice") else ""`).
- Observation: session-shape telemetry already exists (`student_turn_count`,
  `estimated_speaking_time_seconds` roll per turn in
  `backend/services/practice_analytics.py::apply_learning_event_to_session`), so the
  12-16-turn anchor is checkable against real KR sessions later with a query, zero new code.
- Observation: one test-authoring slip, no code surprises — the byte-identity loop initially compared a D1-gated adult against the NO-gate base, which legitimately differs via D1's recast-first floor; the correct D6 assertion is flag-on vs flag-off with the SAME gate (now `test_gated_adult_render_unchanged_by_the_flag`). Every seam behaved exactly as mapped; the full suite passed on the first post-M4 run.
  Evidence: Ran 1816 tests ... OK (skipped=15).
- Observation: the codex reviewer could not run (OAuth refresh token revoked — needs an
  interactive `codex` re-login only the human can do); the Opus fallback reviewed instead
  and confirmed all 8 invariants PASS, including the D3-quirk adjudication (a persisted
  scripted row with SCRIPTED_TASKS off degrades to the default template, and bounding its
  close for a shaped child is D6's intent — coinciding, not conflicting).
  Evidence: codex job task-mr7jq26e-iq77j2 phase=failed 21s; Opus verdict READY-TO-MERGE.

## Decision Log

All design decisions were made and human-approved in the brainstorming session of
2026-07-05 and are recorded with rejected alternatives in the spec's Decision Log
(`docs/superpowers/specs/2026-07-05-pedagogy-yl-session-shape-design.md`). Summary of the
ones that constrain implementation, so this file stands alone:

- Decision: prompt-posture only (approach A). A deterministic wrap-up nudge riding the
  coach-chip round trip (approach B) is DEFERRED — promoted only if KR dogfooding shows
  the tutor ignoring the prompt arc. A teacher session-length knob (approach C) is
  rejected. Rationale: the session-length evidence is the weakest in the D-series (YL50
  is one classroom observation + a 1990 non-L2 study; YL45 is LOW strength); weakest
  evidence gets the cheapest reversible intervention. Date/Author: 2026-07-05 / human.
- Decision: the shape key is AGE-ONLY (`0 < age_years <= 12`), deliberately narrower than
  D2's `gated OR age<=12`. Rationale: YL50/YL45 are attention/development findings with
  no proficiency arm; shortening an adult novice's sessions would be evidence-free. An
  assessed-novice ADULT is NOT shaped — this is the load-bearing difference from D2 and
  must have a dedicated test. Date/Author: 2026-07-05 / human-approved design.
- Decision: replace (form-swap) the default template's close phase + completion line
  when shaped, instead of stacking a contradicting stance line. Rationale: on text the
  template renders AFTER the stance so the unbounded rule would win; on voice,
  contradictions themselves degrade fragile adherence. Same move as D2's
  `cap_follow_up_pressure`. Date/Author: 2026-07-05 / human-approved design.
- Decision: `scripted_practice` template untouched (its arc is bounded by the finite
  script); arc stance lines still apply to shaped learners in scripted sessions.
  Date/Author: 2026-07-05 / human-approved design.
- Decision: both surfaces (voice AND text) — attention span is not an ASR phenomenon.
  Date/Author: 2026-07-05 / human-approved design.
- Decision: preview key `sessionShape: {"shaped": true, "source": "age"}` added even
  though it is dormant today (same as D1's `proficiencyGated` and D2's `taskPosture`;
  see LIMITATIONS (bbb)) so all three young-learner keys activate together when a
  per-student preview surface lands. Date/Author: 2026-07-05 / human-approved design.
- Decision (plan authoring): the close swap keys on OBJECT IDENTITY
  (`template_rule is _DEFAULT_TASK_TEMPLATE_RULE`), not on `task_type == ""`.
  Rationale: identity is exactly "the unbounded default rule was selected", stays correct
  if an unknown future task_type falls through to the default, and cannot accidentally
  match a named rule. Date/Author: 2026-07-05 / plan author.
- Decision (M5 adjudication): the one minor review finding — plan.py's dormant-key comment
  points at LIMITATIONS (bbb), which enumerates only the D1/D2 keys — is folded into the M6
  cutover doc pass (add `sessionShape` to (bbb)'s enumeration + write the D6 entry) rather
  than blocking the merge, per the reviewer's own recommendation.
  Date/Author: 2026-07-05 / implementer, Opus reviewer concurring.
- Decision (plan authoring): the swap strings live as constants in the pure module and
  `build_task_template_prompt` takes a bool, not the strings themselves. Rationale:
  single source of truth for the strings; minimal resolver signature.
  Date/Author: 2026-07-05 / plan author.

## Outcomes & Retrospective

Delivered end-to-end in one session on 2026-07-05, exactly as planned: pure
module → plan threading → render/resolver → flag wiring → 19 tests → review →
merge → deploy → cutover. Final state: suite 1816 OK / 15 skipped (baseline
1797 + 19), LIVE on rev `lingual-app-00106-z6w` with cloudbuild default `'1'`.
Against the original purpose: a shaped child's tutor prompt now carries the
three arc lines and the bounded close on both surfaces, and every other
learner renders byte-identically (golden tests unmodified). Two deviations
from the happy path, both recorded in Surprises: a test-fixture slip (gated
adult vs no-gate base conflated a D1 difference with a D6 one) and the codex
auth failure (fallback Opus review, READY-TO-MERGE, one minor doc finding
folded into the cutover pass). What remains is not code: behavioral burn-in
via KR voice dogfooding, and validating the 12-16-turn anchor against
`student_turn_count` telemetry — that validation is the explicit promotion
gate for approach B (runtime wrap-up nudge) recorded in the spec's Decision
Log. Lesson repeated from D2: the operative target (the unbounded close rule)
came from reading the code, not the research — the evidence-to-code mapping
step is where these slices earn their keep.

## Context and Orientation

Repository: Lingual — Flask backend at repo root + `backend/` blueprints/services, React
frontend in `frontend/` (untouched by this plan). The "Pedagogy Engine" is a set of pure
modules under `backend/services/pedagogy/` that compile a teacher's assignment into a
system prompt for the AI tutor. Data flow for one practice session:

    backend/routes/chat.py  (voice + text chat routes; computes a ProficiencyGate per student)
      -> backend/services/pedagogy/integration.py :: resolve_assignment_system_prompt
           (reads feature flags from env, one *_enabled() reader per flag)
        -> backend/services/pedagogy/plan.py :: compile_prompt_plan  -> PromptPlan dataclass
        -> backend/services/pedagogy/render/assignment_prompt.py :: render_assignment_prompt
             (assembles prompt sections; imports section builders from assignment_resolver)
          -> backend/services/assignment_resolver.py :: _build_tutor_stance  (the "TUTOR
             STANCE:" block of behavior lines) and build_task_template_prompt (the task
             template: headline + "Phase 1..3" lines + "Completion gate:" line)

Terms used below:

- *ProficiencyGate*: frozen dataclass in `backend/services/pedagogy/proficiency_gate.py`
  — `ProficiencyGate(gated, tier, source, age_years=None)`. Built once per student per
  prompt from a single profile read (young-learner slice D1). `age_years` is an
  evidence field (`field(compare=False)`) populated on every branch when the profile has
  an age; `AGE_PROXY_MAX_AGE = 12` is exported from the same module. The gate object
  exists at the seam only when env flag `PEDAGOGY_ENGINE_PROFICIENCY_GATE` is truthy —
  so the new flag is a two-flag invariant like D2: `SESSION_SHAPE=1` alone is inert,
  never an error.
- *Byte-identical off*: the hard contract every young-learner slice ships under — with
  the new flag off (or no gate / non-child learner), every rendered prompt string must
  equal today's output exactly. Enforced by equality tests that render with and without
  the new arguments.
- *D2 / task_posture*: the previous slice (`backend/services/pedagogy/task_posture.py`,
  flag `PEDAGOGY_ENGINE_COMPLEXITY_CAP`) is the pattern this plan copies file-for-file:
  pure module → plan field → renderer threading → integration reader → cloudbuild
  substitution → mirrored test file (`backend/tests/test_pedagogy_task_posture.py`).

Current facts (verified 2026-07-05, all line numbers approximate):

- `_build_tutor_stance(feedback_policy, scaffold_policy, output_policy, targets=None,
  correction_light=False, affect=None, proficiency_gate=None, asr_stance_lines=None,
  task_posture_lines=None, complexity_capped=False)` at
  `backend/services/assignment_resolver.py:1350`. It assembles the stance as
  `feedback_line, repair_block, affect_block, asr_block, posture_block, scaffold_line,
  modeling_line, output_line, clarification_line, review_line, scope_line`. The
  `posture_block` is built as `"".join(f"- {line}\n" for line in (task_posture_lines or []))`.
- `build_task_template_prompt(*, task_type, assignment, curriculum, pedagogy,
  mapping=None)` at `backend/services/assignment_resolver.py:485`. It selects
  `template_rule = _TASK_TEMPLATE_RULES.get(task_type, _DEFAULT_TASK_TEMPLATE_RULE)` and
  emits headline, `Phase {i}: {phase}` lines, `Completion gate: {completion}`.
  `_DEFAULT_TASK_TEMPLATE_RULE["phases"][2]` is the unbounded close phase ("Close only
  after the learner has clearly demonstrated the assignment success criteria or completed
  the assigned communicative task.") and `_DEFAULT_TASK_TEMPLATE_RULE["completion"]` is
  "Do not treat the task as complete until the learner has produced enough
  assignment-aligned language to show meaningful progress."
- `render_assignment_prompt(plan, surface="text", correction_light=False,
  asr_posture=False, scripted_tasks=False)` at
  `backend/services/pedagogy/render/assignment_prompt.py:34` is the ONLY live caller of
  both functions above. It already does conditional function-local imports for the D2/D4
  line builders and calls `build_task_template_prompt(task_type=plan.task_type if
  (scripted_tasks and plan.task_type == "scripted_practice") else "", ...)`.
- `PromptPlan` dataclass at `backend/services/pedagogy/plan.py` (~line 57) ends with
  `complexity_capped: bool = False`. `compile_prompt_plan(bootstrap, coverage_state=None,
  affect_state=None, proficiency_gate=None, scripted_tasks=False, complexity_cap=False)`
  at line 104; its final `return PromptPlan(...)` sets
  `complexity_capped=bool(complexity_cap) and _complexity_capped(proficiency_gate)`.
  `serialize_plan_preview` (~line 200) adds the `taskPosture` key when capped.
- `backend/services/pedagogy/integration.py` holds the `*_enabled()` readers
  (`complexity_cap_enabled()` at ~line 139 is the newest) and
  `resolve_assignment_system_prompt` (~line 180) which threads
  `complexity_cap=complexity_cap_enabled()` into `compile_prompt_plan` and
  `asr_posture=asr_posture_enabled()` into the renderer. `_TRUTHY` is the module's
  truthy-string set.
- `cloudbuild.yaml` line 60 is one long `--set-env-vars` string containing every
  `PEDAGOGY_ENGINE_*=${_PEDAGOGY_ENGINE_*}` pair; the substitution defaults block has
  `_PEDAGOGY_ENGINE_COMPLEXITY_CAP: '1'` at line ~368 with a comment block above it.
  IMPORTANT repo rule: the deploy uses REPLACE semantics — every substitution default
  must match the LIVE Cloud Run env value before any build, and a NEW flag must default
  `'0'` (inert) for the first deploy.
- The import-boundary probe: `backend/tests/test_pedagogy_engine_s1.py` (~line 200)
  runs a subprocess that imports every pure pedagogy module and asserts no forbidden
  transitive imports; the string list ends with
  `"import backend.services.pedagogy.task_posture\n"`.
- Test baseline before this change: `make test-backend` → 1797 tests OK, 15 skipped.
- `backend/tests/test_pedagogy_task_posture.py` is the D2 test file this plan mirrors;
  `backend/tests/test_pedagogy_proficiency_gate.py` is D1's. Both build a
  `_grammar_bootstrap()` fixture dict and use `mock.patch.dict(os.environ, _FLAGS_OFF)`
  around the resolve seam.

## Plan of Work

Milestone 1 — the pure module. Create `backend/services/pedagogy/session_shape.py`,
stdlib-only (invariant 7a: no DB/OpenAI/Canvas imports), mirroring `task_posture.py`'s
docstring style (evidence pointers to YL50/YL45, the age-only key rationale, the spec
path). Contents, exactly:

    from __future__ import annotations

    from typing import Any

    from backend.services.pedagogy.proficiency_gate import AGE_PROXY_MAX_AGE

    _ARC_LINES = (
        "Keep the pace light and the segments short: one scene and one small goal at "
        "a time; complete each small exchange rather than stretching it with extra "
        "follow-ups.",
        "After about 12-16 learner turns, steer the conversation toward a natural "
        "close instead of opening new scenes; end warmly on something the learner "
        "did well.",
        "When the learner needs more practice, re-run the same task shape with small "
        "variations - new details, same pattern - instead of inventing a new scenario.",
    )

    BOUNDED_CLOSE_PHASE = (
        "Close when the learner has demonstrated the assignment success criteria, or "
        "when the session has run its natural arc; wind down warmly and finish on "
        "something the learner did well, even if the criteria are only partly met."
    )

    BOUNDED_COMPLETION = (
        "Do not stretch the session to force completion; when the arc is spent, a "
        "warm close with partial progress beats a long session that overruns the "
        "learner's attention."
    )

    def session_shaped(gate: Any) -> bool:
        # Total predicate: shaped ONLY on child age (1..AGE_PROXY_MAX_AGE).
        # Deliberately narrower than D2's key - YL50/YL45 are attention/development
        # findings with no proficiency arm, so an assessed-novice ADULT is NOT shaped.
        if gate is None:
            return False
        age = getattr(gate, "age_years", None)
        if isinstance(age, bool) or not isinstance(age, int):
            return False
        return 0 < age <= AGE_PROXY_MAX_AGE

    def session_shape_lines() -> list[str]:
        # The three TUTOR STANCE arc lines for a shaped learner (both surfaces).
        return list(_ARC_LINES)

(The `isinstance(age, bool)` guard exists because `bool` is an `int` subclass in Python —
`True` would otherwise pass the integer check. The strings use plain ASCII hyphens to
match the codebase's prompt-string conventions.)

Milestone 2 — plan threading. In `backend/services/pedagogy/plan.py`: add the aliased
import next to the D2 one (`from backend.services.pedagogy.session_shape import
session_shaped as _session_shaped` — aliased because the module-level predicate would
collide with the new field name at the constructor call site); add field
`session_shaped: bool = False` to `PromptPlan` directly under `complexity_capped` with a
matching one-line comment (`# YL D6 session arc (flag AND age key; False when off)`);
add parameter `session_shape: bool = False` to `compile_prompt_plan` after
`complexity_cap`; set `session_shaped=bool(session_shape) and
_session_shaped(proficiency_gate)` in the final `PromptPlan(...)` construction (the
`custom_prompt` early return keeps the default `False` — raw tutor mode bypasses the
engine). In `serialize_plan_preview`, directly after the `taskPosture` block add:

    if plan.session_shaped:
        # L8 honesty (D6): the session arc was bounded. Source is always "age"
        # (the key has no proficiency arm). Dormant today - see LIMITATIONS (bbb).
        preview["sessionShape"] = {"shaped": True, "source": "age"}

Milestone 3 — renderer and resolver. In
`backend/services/pedagogy/render/assignment_prompt.py`: after the D2 `posture_lines`
block, build the shape lines the same way (`shape_lines: list[str] = []` /
`if plan.session_shaped: from backend.services.pedagogy.session_shape import
session_shape_lines; shape_lines = session_shape_lines()`), pass
`session_shape_lines=shape_lines` into `_build_tutor_stance`, and pass
`session_shaped=plan.session_shaped` into `build_task_template_prompt`. Update the
renderer docstring with one sentence about D6. In
`backend/services/assignment_resolver.py`: `_build_tutor_stance` gains parameter
`session_shape_lines: list[str] | None = None` (after `task_posture_lines`,
before `complexity_capped`) and builds `shape_block = "".join(f"- {line}\n" for line in
(session_shape_lines or []))`, placed in the returned f-string directly after
`{posture_block}` (arc lines sit with the other young-learner posture lines, before the
scaffold/output lines). `build_task_template_prompt` gains keyword parameter
`session_shaped: bool = False`; after `template_rule` is selected, insert:

    close_phase = None
    completion = template_rule["completion"]
    phases = list(template_rule["phases"])
    if session_shaped and template_rule is _DEFAULT_TASK_TEMPLATE_RULE:
        # D6 (YL50): the default rule's unbounded close ("Close only after...") is
        # an instruction to overrun a child's attention span; swap ONLY the close
        # phase and completion line for the bounded forms (form-swap, D2
        # cap_follow_up_pressure precedent). Named rules are untouched - under the
        # D3 task_type quirk only the default and scripted rules can render, and
        # scripted is already arc-bounded by its finite script.
        from backend.services.pedagogy.session_shape import (
            BOUNDED_CLOSE_PHASE,
            BOUNDED_COMPLETION,
        )
        phases[2] = BOUNDED_CLOSE_PHASE
        completion = BOUNDED_COMPLETION

and build the emitted lines from `phases` / `completion` instead of
`template_rule["phases"]` / `template_rule["completion"]` (identity check
`is _DEFAULT_TASK_TEMPLATE_RULE` — not `task_type == ""` — because "the unbounded
default rule was selected" is the exact condition, including any unknown future
task_type falling through). The swap must not mutate `_DEFAULT_TASK_TEMPLATE_RULE`
itself (hence `list(...)` copy).

Milestone 4 — integration seam, flag wiring, docs. In
`backend/services/pedagogy/integration.py`: add after `complexity_cap_enabled()`:

    def session_shape_enabled() -> bool:
        """Young-learner D6 - session shape as a band parameter (default off).

        Reads PEDAGOGY_ENGINE_SESSION_SHAPE. Gates the three session-arc stance
        lines and the default-template bounded-close swap for child learners
        (profile age 1-12; age-only key - an assessed-novice adult is NOT shaped).
        Two-flag invariant: the age evidence rides the ProficiencyGate object,
        which only exists when PEDAGOGY_ENGINE_PROFICIENCY_GATE is also on - this
        flag alone is inert, never an error."""
        return os.environ.get("PEDAGOGY_ENGINE_SESSION_SHAPE", "").strip().lower() in _TRUTHY

and thread `session_shape=session_shape_enabled()` into `compile_prompt_plan` inside
`resolve_assignment_system_prompt`, with a docstring paragraph mirroring the D2 one.
In `cloudbuild.yaml`: append `,PEDAGOGY_ENGINE_SESSION_SHAPE=${_PEDAGOGY_ENGINE_SESSION_SHAPE}`
inside the line-60 env string (directly after the `PEDAGOGY_ENGINE_COMPLEXITY_CAP` pair),
and add below the `_PEDAGOGY_ENGINE_COMPLEXITY_CAP: '1'` substitution:

    # Young-learner D6 session shape (docs/superpowers/specs/
    # 2026-07-05-pedagogy-yl-session-shape-design.md, YL50/YL45). Gates the
    # session-arc stance lines + the default-template bounded-close swap for
    # child learners (age-only key, profile age<=12), both surfaces. Two-flag
    # invariant: inert without PEDAGOGY_ENGINE_PROFICIENCY_GATE=1. NEW flags
    # ship '0' (inert) and are flipped post-deploy; bump to '1' for durability
    # after cutover. Rollback: --update-env-vars PEDAGOGY_ENGINE_SESSION_SHAPE=0.
    _PEDAGOGY_ENGINE_SESSION_SHAPE: '0'

In `backend/tests/test_pedagogy_engine_s1.py`: add
`"import backend.services.pedagogy.session_shape\n"` after the `task_posture` line in
the import-boundary probe string. In `backend/CLAUDE.md`: add `session_shape.py` to the
pedagogy module list and `session_shape_enabled()` beside the other readers, and extend
the young-learner flag-state paragraph (mirror the D2 sentences; note default '0' until
cutover).

Milestone 5 — tests, suite, review, merge. New file
`backend/tests/test_pedagogy_session_shape.py` mirroring the D2 file's structure
(fixtures `_grammar_bootstrap()`, `_FLAGS_OFF` — the D2 dict PLUS
`"PEDAGOGY_ENGINE_SESSION_SHAPE": ""`). Gate fixtures:

    _SHAPED_CHILD = ProficiencyGate(False, "established", "assessment", age_years=10)
    _GATED_ADULT = ProficiencyGate(True, "novice", "assessment")          # NOT shaped
    _GATED_CHILD = ProficiencyGate(True, "novice", "age_proxy", age_years=9)
    _ADULT = ProficiencyGate(False, "established", "assessment")

Test cases (~18): `SessionShapedTestCase` — shaped for `_SHAPED_CHILD`/`_GATED_CHILD`;
NOT shaped for `_GATED_ADULT` (the load-bearing D6-vs-D2 difference), `_ADULT`, age 13,
age 0, `UNGATED`, `None`; total on junk (`"junk"`, `7`, `object()`, `{"age_years": 5}`);
`True` (a bool) as age_years does not shape. `ShapeLinesTestCase` — three lines, content
probes ("one scene and one small goal", "12-16 learner turns", "same task shape"),
fresh-list mutation guard. `ShapedPlanTestCase` — flag AND key (`session_shape=True` +
`_SHAPED_CHILD` shaped; flag False or gate `None`/`_GATED_ADULT` unshaped); D1 routes
independent (shaped-established child keeps `prompt_first` grammar routes); preview key
equals `{"shaped": True, "source": "age"}` when shaped, absent when not.
`ShapedRenderTestCase` — byte-identical off on both surfaces (flag-off with
`_SHAPED_CHILD`; flag-on with `_ADULT` and with `_GATED_ADULT` — all three must equal
the no-gate base render); shaped render contains all three arc lines on both surfaces;
shaped TEXT render does NOT contain "Close only after the learner has clearly
demonstrated" and DOES contain both bounded strings; unshaped render keeps the original
close phase; scripted template untouched (bootstrap with
`"taskType": "scripted_practice"`, render with `scripted_tasks=True`,
`proficiency_gate=_SHAPED_CHILD`, `session_shape=True` at compile: template still
contains "Close with a quick re-performance", bounded close absent, arc lines still
present in the stance); repeated-render purity (render twice, assert equal — proves the
swap didn't mutate the module-level rule dict). `ResolveSeamTestCase` — `_FLAGS_OFF`
byte-identity even with `_SHAPED_CHILD`; flag-on seam threads (arc line present for
`_SHAPED_CHILD`, absent for `_GATED_ADULT`). Then: run the new file, the D1/D2/D4/D3
pedagogy files, the S1 golden file, then the full backend suite; dispatch the codex
whole-branch review (`/codex:rescue --model gpt-5.5 --effort high`; fallback per user
config: Claude Opus 4.8 high), adjudicate findings, merge the worktree branch to `main`,
push.

Milestone 6 — deploy and cutover. REPLACE audit (compare every cloudbuild substitution
default against the live Cloud Run env; the new flag must be '0' for the first build),
deploy via `gcloud builds submit --config cloudbuild.yaml --substitutions
_IMAGE_TAG=$(git rev-parse --short HEAD)` from repo root (project lingu-480600, service
lingual-app, region us-central1), verify inert, flip
`gcloud run services update lingual-app --region us-central1 --update-env-vars
PEDAGOGY_ENGINE_SESSION_SHAPE=1`, verify prod health (`/` and `/ko/` return 200), then
bump the cloudbuild default to `'1'` for durability, add the LIMITATIONS entry (next
letter after (bbb): the shape is prompt-internal, the preview key is dormant, the
12-16-turn anchor is a heuristic pending telemetry validation), tick the roadmap D6 row,
update the spec's Status + Outcomes & Retrospective, and update this file's Progress.

## Concrete Steps

All commands run from the repo root
(`/Users/new/Documents/GitHub/Lingual-U/Lingual-Project`) unless stated.

Create the worktree (isolated workspace; the repo already uses this pattern):

    git worktree add ../Lingual-Project-d6 -b d6-session-shape
    cd ../Lingual-Project-d6

Implement M1-M4 as described in Plan of Work, committing per milestone
(`feat(pedagogy): YL D6 pure session_shape module`, `feat(pedagogy): thread YL D6
session shape through plan/render/resolver`, `chore(pedagogy): wire
PEDAGOGY_ENGINE_SESSION_SHAPE flag (cloudbuild '0', import probe, docs)` — no
Co-Authored-By trailers, per repo owner rule).

Run tests (expected transcripts abbreviated):

    python3 -m unittest backend.tests.test_pedagogy_session_shape -v
        ... Ran ~18 tests ... OK
    python3 -m unittest backend.tests.test_pedagogy_task_posture backend.tests.test_pedagogy_proficiency_gate backend.tests.test_pedagogy_asr_posture backend.tests.test_pedagogy_scripted_practice backend.tests.test_pedagogy_engine_s1 -v
        ... OK (every pre-existing test unmodified and green)
    make test-backend
        ... Ran 1797+N tests ... OK (skipped=15)

The byte-identity proof is behavioral: `test_pedagogy_engine_s1`'s golden render tests
pass UNMODIFIED (they render without any gate → the new defaults keep output identical),
and the new equality tests compare flag-off/adult renders against the no-gate base
string with `assertEqual`.

Review, merge, push (exit gate):

    (dispatch codex whole-branch review; adjudicate; fix or record each finding)
    cd /Users/new/Documents/GitHub/Lingual-U/Lingual-Project
    git merge d6-session-shape   (or squash-merge per finishing-a-development-branch)
    git push origin main
    git worktree remove ../Lingual-Project-d6

Deploy inert, flip, durability (M6):

    (REPLACE audit first: gcloud run services describe lingual-app --region us-central1
     --format=... | compare against cloudbuild substitution defaults — zero mismatches
     required, new flag '0')
    gcloud builds submit --config cloudbuild.yaml --substitutions _IMAGE_TAG=$(git rev-parse --short HEAD)
    gcloud run services update lingual-app --region us-central1 --update-env-vars PEDAGOGY_ENGINE_SESSION_SHAPE=1
    curl -s -o /dev/null -w '%{http_code}' https://l1ngual.com/        -> 200
    curl -s -o /dev/null -w '%{http_code}' https://l1ngual.com/ko/     -> 200
    (then cloudbuild default '0' -> '1' + LIMITATIONS + roadmap + spec updates, commit, push)

## Validation and Acceptance

Acceptance is the spec's, phrased as observable behavior:

- With `PEDAGOGY_ENGINE_SESSION_SHAPE` unset/0, or `PEDAGOGY_ENGINE_PROFICIENCY_GATE=0`
  (no gate object), or a gate with no `age_years`, or `age_years > 12`: every assignment
  prompt is byte-identical on both surfaces, proven by `assertEqual` against the base
  render and by the untouched golden tests. The plan preview has no `sessionShape` key.
- Flag on + child learner (`age_years` 1-12 via ANY gate branch, gated or not): the
  TUTOR STANCE contains the three arc lines on voice AND text; the rendered default
  template contains the bounded close phase and bounded completion line and does NOT
  contain "Close only after the learner has clearly demonstrated"; the preview shows
  `sessionShape: {"shaped": true, "source": "age"}`.
- Flag on + assessed-novice ADULT (gated, no age): byte-identical to flag-off — the
  dedicated test for the age-only key.
- `scripted_practice` sessions for shaped learners keep their own template unchanged
  while the stance still carries the arc lines.
- `session_shaped` never raises on junk input; rendering twice produces identical output
  (no mutation of the shared rule dict).
- Full backend suite green at the pre-change count plus the new tests (baseline
  1797 OK / 15 skipped).
- Post-M6: the flag is visible as `PEDAGOGY_ENGINE_SESSION_SHAPE=1` in
  `gcloud run services describe lingual-app`, prod `/` and `/ko/` return 200, and the
  shaped behavior itself is prompt-internal (burn-in rides KR voice dogfooding, same
  posture as D1/D2/D4 — record this honestly in the roadmap row).

## Idempotence and Recovery

Every step is additive and re-runnable: re-running tests is safe; re-creating the
worktree after `git worktree remove` is safe; the cloudbuild edit is a pure addition.
The deploy is the repo's standard manual Cloud Build; if it fails mid-build nothing
changes (Cloud Run keeps serving the prior revision). Rollback at any point after
cutover is one command: `gcloud run services update lingual-app --region us-central1
--update-env-vars PEDAGOGY_ENGINE_SESSION_SHAPE=0` (byte-identical prompts return
immediately; no persistence, no migration, no frontend change exists in this slice).
If the REPLACE audit finds any substitution/live mismatch, STOP and reconcile the
cloudbuild defaults to the live values before building — this is a standing repo rule
(REPLACE semantics would silently revert live flags).

## Artifacts and Notes

The two strings being replaced (for grep-ability during review), from
`backend/services/assignment_resolver.py` `_DEFAULT_TASK_TEMPLATE_RULE`:

    phases[2]:  "Close only after the learner has clearly demonstrated the assignment
                 success criteria or completed the assigned communicative task."
    completion: "Do not treat the task as complete until the learner has produced
                 enough assignment-aligned language to show meaningful progress."

Evidence anchors (embedded so no external doc is needed): YL50 — one grade-1 classroom
observation found ~7 minutes of sustained attention, while the structured-1:1 literature
supports ~15 minutes without decline from age ~3.5; our format is 1:1, so ~15 minutes
(~12-16 learner turns at voice cadence) is the arc anchor, stated as a heuristic. YL45 —
10-year-olds repeating the same task shape with fresh content gained pace, words,
accuracy, confidence (LOW strength; replication confirmed fluency, not accuracy). Both
weak → cheapest reversible intervention (prompt posture behind a flag).

## Interfaces and Dependencies

At the end of M4 the following must exist exactly:

In `backend/services/pedagogy/session_shape.py` (new, stdlib-only):

    BOUNDED_CLOSE_PHASE: str
    BOUNDED_COMPLETION: str
    def session_shaped(gate: Any) -> bool
    def session_shape_lines() -> list[str]

In `backend/services/pedagogy/plan.py`:

    PromptPlan.session_shaped: bool = False
    def compile_prompt_plan(..., complexity_cap: bool = False, session_shape: bool = False) -> PromptPlan
    serialize_plan_preview: adds preview["sessionShape"] = {"shaped": True, "source": "age"} iff plan.session_shaped

In `backend/services/pedagogy/integration.py`:

    def session_shape_enabled() -> bool   # reads PEDAGOGY_ENGINE_SESSION_SHAPE
    resolve_assignment_system_prompt threads session_shape=session_shape_enabled()

In `backend/services/pedagogy/render/assignment_prompt.py`:

    render_assignment_prompt passes session_shape_lines=... to _build_tutor_stance and
    session_shaped=plan.session_shaped to build_task_template_prompt

In `backend/services/assignment_resolver.py`:

    def _build_tutor_stance(..., task_posture_lines=None, session_shape_lines: list[str] | None = None, complexity_capped=False) -> str
    def build_task_template_prompt(*, task_type, assignment, curriculum, pedagogy, mapping=None, session_shaped: bool = False) -> str

No new dependencies, no frontend change, no migration, no new persistence.

## Revision Notes

- v1 2026-07-05 — authored from the approved spec + the seam survey done in the same
  session; all human decisions were resolved in the brainstorming grill (spec Decision
  Log) so this plan contains no open questions. (An earlier draft of this file was
  mistakenly written with completed Progress/Outcomes sections before any implementation
  had happened; corrected to reflect actual state before the first commit.)
- v2 2026-07-05 — completion: M5/M6 checked with real evidence (rev numbers, suite
  count, review verdict), codex-failure + adjudication entries added to Surprises and
  the Decision Log, Outcomes & Retrospective written. No plan-of-work changes were
  needed during execution.
