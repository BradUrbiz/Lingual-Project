# Build young-learner D2: task-complexity cap + turbulence fallback behind PEDAGOGY_ENGINE_COMPLEXITY_CAP

This ExecPlan is a living document. The sections `Progress`, `Surprises & Discoveries`, `Decision Log`, and `Outcomes & Retrospective` must be kept up to date as work proceeds. It is maintained in accordance with the PLANS.md conventions vendored in the doperpowers plugin (not checked into this repo); the operative rules are: keep this file self-contained, keep the living sections current at every stopping point, and phrase acceptance as observable behavior.

The approved design spec is `docs/superpowers/specs/2026-07-05-pedagogy-yl-complexity-cap-design.md` (commit 054288b). Where this plan and the spec disagree, this plan records the resolution in its Decision Log — one such resolution (equality semantics of the new dataclass field) is already logged below.

## Purpose / Big Picture

Lingual's AI tutor runs teacher-authored speaking tasks (information gap, opinion gap, decision making) for school students. The engine was validated on ages 13+. Research for the Korean 7-13 market (report: `docs/Pedagogy Research/young-learners/RESEARCH_YL_GROUNDING.md`) established three findings this change implements, together called "D2" in the roadmap (`docs/Pedagogy Research/young-learners/KOREA_ENTRY_ROADMAP.md`):

- Finding YL19: even at the top of ages 10-13, real-time perspective-tracking (keeping track of what a conversation partner knows and wants) is not adult-level. So the tutor must not run task coordination at the intensity it uses for 13+ learners — this is an AGE finding and applies even to a young learner whose assessed proficiency is high.
- Findings YL20/YL21: ages 8-10 are a high-variance collaboration zone, and children below the 9/10 boundary negotiate reactively (they repair breakdowns after the fact) rather than proactively (preventing them). The right behavior is a scaffold FALLBACK: when the young learner falters, the tutor absorbs more of the coordination load, instead of switching task types.
- Finding YL25: the 1:1 tutor format is already the favorable one — nothing to change there.

After this change, when the feature flag `PEDAGOGY_ENGINE_COMPLEXITY_CAP` is on, a "capped" learner's assignment system prompt (both voice and text) tells the tutor to: run one question or decision per turn, never stack multi-factor comparison/justification demands, keep the task state explicit itself, and fall back to absorbing coordination load when the learner stalls. It also stops the tutor from "actively press[ing] for elaboration, comparison, and justification" (the `follow_up_pressure="high"` phrasing) for capped learners, replacing it with the balanced press. A teacher previewing the plan sees an honest `taskPosture` marker. With the flag off, every prompt in the system is byte-for-byte identical to today — that is the repo's "byte-identical off" discipline for engine flags, and it is proven with equality tests.

A "capped" learner is: proficiency-gated by the existing D1 gate (assessed Novice, or profile age ≤ 12 with no assessment), OR any learner whose profile age is ≤ 12 regardless of assessment. The second arm is the reason this slice exists as more than a reuse of D1 — an assessed-Intermediate 11-year-old is exactly YL19's population and D1 leaves them ungated.

## Progress

- [x] (2026-07-05) Design approved (approach 1), spec committed at 054288b.
- [x] (2026-07-05) Milestone 1: pure layer — worktree commit 5756941; 14 pure tests OK; D1's 19 tests pass unmodified (compare=False held).
- [x] (2026-07-05) Milestone 2: threading — worktree commit 23d0dcb; 23/23 D2 tests OK; 88 neighbor tests (D1/D4/s1/scripted) OK.
- [x] (2026-07-05) Milestone 3: wiring — worktree commit 07cadaa; full backend suite 1797 OK / 15 skipped (baseline 1774 + 23 new).
- [x] (2026-07-05) Milestone 4: shipped — codex review (1 finding, adjudicated + documented, spec v2 faf38d1); merged + pushed through a3af839; REPLACE audit zero mismatches; deployed inert rev `lingual-app-00103-t6q` (build 5m18s, image a3af839, in-build tests green); flipped rev `lingual-app-00104-rd6` (`PEDAGOGY_ENGINE_COMPLEXITY_CAP=1` verified live, `/` + `/ko/` 200); durability + docs commit (cloudbuild `'1'`, LIMITATIONS (bbb), roadmap D2 row, spec Outcomes).

## Surprises & Discoveries

- Observation: populating `age_years` on every branch of `compute_proficiency_gate` would have broken four existing D1 equality assertions (they compare against positionally-constructed `ProficiencyGate` values, e.g. `test_assessment_beats_age_proxy` in `backend/tests/test_pedagogy_proficiency_gate.py:97`).
  Evidence: `ProficiencyGate(False, "established", "assessment")` would no longer equal a computed gate carrying `age_years=8` if the field participated in `__eq__`.
  Resolution: declare the field `field(default=None, compare=False)` — see Decision Log.
- Observation: codex review (gpt-5.5 high) returned ONE major finding — the `taskPosture` preview key never renders anywhere live, because the teacher plan-preview route (`curriculum_admin.py:1087`) serializes the student-agnostic BASE plan and the session-create snapshot (`curriculum_admin.py:216`) extracts only `recycling`.
  Evidence: `grep -rn serialize_plan_preview backend/ main.py` → exactly those two non-test call sites.
  Resolution: adjudicated as a recorded cross-slice posture, not a D2 regression — D1's `proficiencyGated` key has been equally dormant since it shipped and went through its own review; an assignment-level preview cannot honestly show one student's gate. Documented in spec v2 (worktree commit faf38d1) + deferred-scope list; LIMITATIONS entry at cutover. All other codex checks (byte-identity, key logic, singleton safety, pressure-cap layer, two-flag invariant, import cycles) came back clean.

## Decision Log

- Decision: `ProficiencyGate.age_years` is declared with `dataclasses.field(default=None, compare=False)`.
  Rationale: the spec promises "existing D1 tests (positional construction, equality, serialization shape) pass unmodified." Equality on the gate means "same verdict" (gated/tier/source); `age_years` is evidence carried for the D2 cap key, not part of the verdict. `compare=False` keeps `__eq__` and `__hash__` on the verdict fields only, making the spec's promise literally true with zero test edits.
  Date/Author: 2026-07-05 / Claude (plan authoring).
- Decision: no changes to `backend/routes/chat.py`, `backend/services/practice_analytics.py`, or any frontend file.
  Rationale: the D1 reader already performs the single profile read and threads the gate object into `resolve_assignment_system_prompt`; D2's flag is read at the integration seam. The teacher plan-preview route serves the base plan (no student, no gate), so the `taskPosture` key never appears there — same posture as D1's `proficiencyGated` key.
  Date/Author: 2026-07-05 / Claude (plan authoring).
- Decision: implement directly in a worktree (no parallel subagent fleet), then a third-person codex review before merge.
  Rationale: single-layer backend slice (~1 new module + threading + tests); the D3/D4 slice used parallel agents because it spanned backend+frontend+migration. Review rigor is kept (codex gpt-5.5 high per repo convention).
  Date/Author: 2026-07-05 / Claude (plan authoring).
- Decision: accept the codex major finding (dormant preview key) with documentation instead of building a per-student preview surface in this slice.
  Rationale: matching D1's shipped posture; a per-student preview is new API surface the approved design explicitly deferred (teacher-visibility knob family). The key is correct and activates the moment such a surface exists.
  Date/Author: 2026-07-05 / Claude (post-review adjudication).
- Decision: same-day cutover after inert deploy (flip to '1' + cloudbuild default '1').
  Rationale: matches the revealed rollout pattern of D1 (rev 00100) and D3/D4 (rev 00102) — build inert, verify, flip promptly; behavioral burn-in rides Korean-bed voice dogfooding either way. Rollback is one `--update-env-vars` flip.
  Date/Author: 2026-07-05 / Claude (plan authoring).

## Outcomes & Retrospective

Delivered same-day against the original purpose: capped learners' prompts now carry the YL19 coordination cap and YL20/YL21 turbulence fallback, the pressure FORM caps at balanced, and everything is byte-identical off — proven by 1797 green backend tests including D1's 19 unmodified. The ExecPlan track fit this slice well: the design/spec phase had already exhausted the human-judgment space, so execution ran gate-free from worktree to prod flip (rev 00103 inert → rev 00104 live) in one session with one review round. Gaps remaining, all recorded: the preview honesty key is dormant pending a per-student preview surface (LIMITATIONS bbb, shared with D1); turbulence is prompt-encoded, not runtime-detected (S5-director follow-up seam); behavioral burn-in rides KR voice dogfooding. Lessons: (1) `field(compare=False)` is the right tool when a frozen dataclass gains carried evidence that must not change identity semantics — it turned a four-test breakage into zero edits; (2) the load-bearing design fact (the `high`-pressure phrase IS the YL19 demand) came from reading the stance builder, not the research — evidence-to-code mapping requires both reads; (3) a review finding can be true and still not be a defect of the slice — adjudicating against sibling-slice precedent (D1's identical dormancy) and documenting beats reflexively expanding scope.

## Context and Orientation

The backend is a Flask app rooted at the repository root. The pedagogy engine lives in `backend/services/pedagogy/`. The pieces this plan touches:

- `backend/services/pedagogy/proficiency_gate.py` — pure module from slice D1. Defines the frozen dataclass `ProficiencyGate(gated, tier, source)`, the constant `AGE_PROXY_MAX_AGE = 12`, the singleton `UNGATED`, a private coercion helper `_as_int`, and `compute_proficiency_gate(profile_context)`, a total function (never raises; malformed input degrades to `UNGATED`) that decides whether a learner is below the proficiency floor. Its input `profile_context` is the dict returned by `db.get_user_profile_context(uid)`: `{"age": ..., "results": {"proficiency_level"/"actfl_level"/"global_stage"/"band_scale"/"domain_bands": ...}}`. The impure reader `compute_student_proficiency_gate(db, uid)` in `backend/services/practice_analytics.py` performs that one read only when the D1 flag `PEDAGOGY_ENGINE_PROFICIENCY_GATE` is on, fail-open to `None`. Both chat call sites (voice and text, in `backend/routes/chat.py`) already pass the resulting gate into the prompt resolution — D2 rides this plumbing untouched.
- `backend/services/pedagogy/integration.py` — the flag seam. One small `*_enabled()` reader per engine flag (pattern: `os.environ.get("FLAG", "").strip().lower() in _TRUTHY`), plus `resolve_assignment_system_prompt(bootstrap, *, surface, coverage_state, affect_state, proficiency_gate)` (line ~168), which is the ONLY place env flags are read on the prompt path; it calls `compile_prompt_plan(...)` then `render_assignment_prompt(...)`.
- `backend/services/pedagogy/plan.py` — `compile_prompt_plan(bootstrap, coverage_state, affect_state, proficiency_gate, scripted_tasks)` builds the frozen-ish `PromptPlan` dataclass (fields listed at line ~55; `proficiency_gate` is field line 68). `serialize_plan_preview(plan)` (line ~190) is the teacher-facing L8 honesty surface; D1 appends `correctionPosture.proficiencyGated` only when gated (line ~220).
- `backend/services/pedagogy/render/assignment_prompt.py` — `render_assignment_prompt(plan, surface, correction_light, asr_posture, scripted_tasks)` assembles the prompt sections and calls `_build_tutor_stance(...)` (imported from `backend/services/assignment_resolver.py`, defined at line ~1350). The stance is a fixed block of `- ` bullet lines: feedback line, repair block, affect block, ASR block (D4, voice-only, passed in pre-built as `asr_stance_lines`), then scaffold/modeling/output/clarification/review/scope lines. The output line's press phrase comes from a dict keyed on `follow_up_pressure`; the `"high"` entry reads "actively press for elaboration, comparison, and justification." — that phrase IS the YL19 demand this slice caps.
- `backend/services/pedagogy/asr_posture.py` — the D4 sibling: a pure, stdlib-only module returning stance lines. `task_posture.py` (new in this plan) copies its shape exactly.
- `cloudbuild.yaml` — production deploys are manual (`gcloud builds submit`). Line ~60 is a single long `--set-env-vars=` string (REPLACE semantics: every deploy resets the service env to exactly this list, so every live env var MUST appear here with a substitution default matching the live value, or a deploy silently reverts a flag). The substitutions block (line ~340+) holds `_PEDAGOGY_ENGINE_*` defaults with rollback comments.
- Tests: `backend/tests/test_pedagogy_proficiency_gate.py` (D1: 19 tests incl. byte-identity equality patterns to copy), `backend/tests/test_pedagogy_asr_posture.py` (D4), and `backend/tests/test_pedagogy_engine_s1.py` whose `ImportBoundaryTestCase` asserts every pure pedagogy module imports without pulling in DB/OpenAI — the new module must be added to its probe list. Run everything with `make test-backend` from the repo root (unittest discovery over `backend/tests`). Current baseline: 1774 tests OK (18 pre-existing skips).

Term definitions used below: "byte-identical off" means with the new flag absent/`'0'`, `render_assignment_prompt` and `resolve_assignment_system_prompt` return strings equal (`assertEqual`) to today's output for every fixture; "capped" is the D2 predicate defined in Purpose; "seam" means the one function where env flags are read (`integration.py`) as opposed to the pure modules, which never read env.

## Plan of Work

Milestone 1 — pure layer. In `backend/services/pedagogy/proficiency_gate.py`: import `field` from dataclasses; add `age_years: int | None = field(default=None, compare=False)` to `ProficiencyGate` with a comment stating it is carried evidence for the D2 cap key (age-gated, YL19) and excluded from equality on purpose; at the top of `compute_proficiency_gate` parse `age = _as_int(profile.get("age"))` once, normalize non-positive values to `None` (`age = age if age is not None and age > 0 else None`), and pass `age_years=age` into every constructed return. The final fallback branch needs care: an over-age learner (e.g. age 15) reaches it, and the `UNGATED` module singleton must stay age-free, so return `ProficiencyGate(False, "unknown", "none", age_years=age)` there when `age is not None` and plain `UNGATED` otherwise — with `compare=False` both still compare equal to `UNGATED`, so D1's `{"age": 13}` equality test is unaffected. Keep `serialize_proficiency_gate` unchanged (age is never serialized). Create `backend/services/pedagogy/task_posture.py`, pure and stdlib-only, with module docstring citing YL19/YL20/YL21/YL25 and the spec path, containing exactly three public callables (signatures in Interfaces and Dependencies below): `complexity_capped`, `task_posture_lines`, `cap_follow_up_pressure`. Line wording (final, agreed in design):

    Coordination-cap lines (YL19):
      "Run the task one step at a time: ask one question or set up one decision per turn; never stack multi-part comparisons or ask the learner to weigh several factors at once."
      "You own the task state: keep track of who knows what, what is settled, and what comes next, and restate it in one simple line whenever it changes — never rely on the learner to track your hidden information or remember earlier state."
    Turbulence-fallback lines (YL20/YL21):
      "If the learner stalls or gives minimal answers twice in a row, absorb the coordination load: restate where you both are in one simple line, take the next task step yourself, and hand back one smaller piece — a single choice or one short question."
      "Check understanding before building on a step instead of repairing after a breakdown; prevention is your job here, not the learner's."

Add `backend/tests/test_pedagogy_task_posture.py` covering the pure layer (test list in Validation).

Milestone 2 — threading. In `backend/services/pedagogy/integration.py`: add `complexity_cap_enabled()` reading `PEDAGOGY_ENGINE_COMPLEXITY_CAP`, docstring noting the two-flag invariant (inert without `PEDAGOGY_ENGINE_PROFICIENCY_GATE=1`, because the gate object is what carries the key — never an error). In `resolve_assignment_system_prompt`, pass `complexity_cap=complexity_cap_enabled()` into `compile_prompt_plan` and extend the docstring with a D2 paragraph mirroring the D1/D4 ones. In `backend/services/pedagogy/plan.py`: import the predicate as `from backend.services.pedagogy.task_posture import complexity_capped as _complexity_capped` (alias avoids colliding with the new field name); add `complexity_capped: bool = False` to `PromptPlan` (after `proficiency_gate`, with a `# YL D2 coordination cap (flag AND key)` comment); give `compile_prompt_plan` a `complexity_cap: bool = False` keyword and set the field to `bool(complexity_cap) and _complexity_capped(proficiency_gate)` in the main return (the `custom_prompt` early return keeps the default `False` — raw tutor mode bypasses the engine entirely); in `serialize_plan_preview`, after the D1 block, when `plan.complexity_capped` add `preview["taskPosture"] = {"complexityCapped": True, "source": "proficiency" if plan.proficiency_gate.gated else "age"}` (guarded by the field, which can only be True when the gate exists). In `backend/services/pedagogy/render/assignment_prompt.py`: when `plan.complexity_capped`, function-local-import `task_posture_lines` (mirroring the `asr_stance_lines` import at line ~76) and pass the lines plus a `complexity_capped=True` boolean into `_build_tutor_stance`; note these lines are surface-independent (both voice and text), unlike the ASR block. In `backend/services/assignment_resolver.py` `_build_tutor_stance` (line ~1350): accept `task_posture_lines: list[str] | None = None` and `complexity_capped: bool = False`; build `posture_block` exactly like `asr_block` and place it immediately after `{asr_block}` in the returned f-string; before the `pressure_phrase` lookup, apply the cap — a function-local import of `cap_follow_up_pressure` guarded by `if complexity_capped:` so the ungated path executes byte-identically. Extend `backend/tests/test_pedagogy_task_posture.py` with plan/preview/render/seam tests (list in Validation).

Milestone 3 — wiring + full validation. `cloudbuild.yaml`: append `,PEDAGOGY_ENGINE_COMPLEXITY_CAP=${_PEDAGOGY_ENGINE_COMPLEXITY_CAP}` inside the env string on line ~60 and add to the substitutions block, after `_PEDAGOGY_ENGINE_ASR_POSTURE`, with the comment pattern used there: `# Young-learner D2 — task-complexity cap + turbulence fallback (spec 2026-07-05). Ship inert at '0'; cutover flips to '1' for durability. Rollback: --update-env-vars PEDAGOGY_ENGINE_COMPLEXITY_CAP=0.` and the line `_PEDAGOGY_ENGINE_COMPLEXITY_CAP: '0'`. `backend/tests/test_pedagogy_engine_s1.py` `ImportBoundaryTestCase`: add `import backend.services.pedagogy.task_posture` to the probe. `backend/CLAUDE.md`: add `task_posture.py` to the pedagogy module list, `complexity_cap_enabled()` to the helper list, and one sentence in the flag-state paragraph (default '0', two-flag invariant with the D1 gate). Run the full backend suite; expect ~1790 OK, 18 skips, zero failures.

Milestone 4 — ship. Dispatch the repo's third-person review (`/codex:rescue --model gpt-5.5 --effort high`, falling back to a Claude Opus 4.8 high reviewer if codex is rate-limited) over the branch diff; fix anything real; merge to `main` and push. REPLACE-safety audit before any build: `gcloud run services describe lingual-app --region us-central1 --format 'value(spec.template.spec.containers[0].env)'` and diff every var against the cloudbuild substitution defaults — they must match 1:1 (the new flag will be absent live, and its default is '0', which is the inert state, so no mismatch). Deploy: `gcloud builds submit --config cloudbuild.yaml --substitutions _IMAGE_TAG=$(git rev-parse --short HEAD)` from the repo root. Verify the service is healthy and the flag is present at '0' (`gcloud run services describe ... | grep COMPLEXITY_CAP`). Flip: `gcloud run services update lingual-app --region us-central1 --update-env-vars PEDAGOGY_ENGINE_COMPLEXITY_CAP=1`, then commit the cloudbuild default `'0'`→`'1'` for durability (so the next full deploy does not silently revert it — REPLACE semantics). Update `docs/Pedagogy Research/young-learners/KOREA_ENTRY_ROADMAP.md` (D2 row → BUILT + CUT OVER with flag/rev), add the LIMITATIONS entry in `docs/school-integration/LIMITATIONS.md` (behavior narrower than spec: cap is inference-keyed, no teacher knob; turbulence detection is prompt-encoded, not runtime-detected), and write the spec's `Outcomes & Retrospective` plus this plan's. Commit docs.

## Concrete Steps

All commands run from the repository root `/Users/new/Documents/GitHub/Lingual-U/Lingual-Project` unless stated. The user's working tree has uncommitted frontend changes that must never be committed — work in a worktree:

    git worktree add ../Lingual-worktrees/d2-complexity-cap main
    cd ../Lingual-worktrees/d2-complexity-cap

(If the worktree path exists from a previous attempt: `git worktree remove ../Lingual-worktrees/d2-complexity-cap --force` first. Backend runs from the worktree root the same way.)

Per milestone: edit the files named in Plan of Work, then run the focused suite, then the neighbors, then full:

    python3 -m unittest backend.tests.test_pedagogy_task_posture -v
    python3 -m unittest backend.tests.test_pedagogy_proficiency_gate backend.tests.test_pedagogy_asr_posture backend.tests.test_pedagogy_engine_s1 -v
    make test-backend

Expected: the focused run grows to ~16-18 tests all OK; the D1 file stays at 19 OK with zero edits; full suite ~1790 OK / 18 skipped / 0 failures. Commit at each green milestone (`git commit` — plain messages, no attribution trailers, e.g. `feat(pedagogy): add YL D2 task_posture pure module behind nothing (pure layer)` then `feat(pedagogy): thread YL D2 complexity cap behind PEDAGOGY_ENGINE_COMPLEXITY_CAP`). Merge back:

    cd /Users/new/Documents/GitHub/Lingual-U/Lingual-Project
    git merge --ff-only <branch>   # or plain merge if main moved
    git push origin main
    git worktree remove ../Lingual-worktrees/d2-complexity-cap

Ship (milestone 4) commands are in Plan of Work; deploy takes ~6-8 minutes and prints the new revision name (pattern `lingual-app-00NNN-xxx`) on success.

## Validation and Acceptance

Test inventory for `backend/tests/test_pedagogy_task_posture.py` (names indicative):

Pure key — `complexity_capped` returns True for a gated gate regardless of age; True for `ProficiencyGate(False, "established", "assessment", age_years=10)` (THE load-bearing case: assessed-Intermediate child); False for `age_years=13`, `age_years=None` ungated, `None`, and junk objects (never raises). Age threading — `compute_proficiency_gate({"age": 8, "results": {"proficiency_level": "Intermediate Low"}})` still `==` `ProficiencyGate(False, "established", "assessment")` (compare=False proof) AND its `.age_years == 8`; age carried on the stage branch and the age-proxy branch; `{"age": 15}` fallback carries `age_years=15` ungated; junk age → `age_years is None`; `serialize_proficiency_gate` output has no age key. Pressure — `cap_follow_up_pressure("high") == "balanced"`, identity for "light"/"balanced"/junk. Lines — `task_posture_lines()` returns 4 lines, coordination pair mention one-question-per-turn and owning task state, fallback pair mention absorbing load and prevention. Plan — `compile_prompt_plan(bootstrap, proficiency_gate=aged_established_gate, complexity_cap=True)` sets `complexity_capped=True` while grammar targets KEEP `prompt_first` (D1/D2 key independence); `complexity_cap=False` or gate `None` → `False`; preview shows `taskPosture` `{"complexityCapped": True, "source": "age"}` for the aged-established gate and `"proficiency"` for a gated gate; no `taskPosture` key when uncapped. Render — byte-identity: with flag semantics passed explicitly, `render_assignment_prompt(compile(..., complexity_cap=False, proficiency_gate=aged_established_gate), surface)` equals the no-gate render for BOTH surfaces; capped render contains all four posture lines on BOTH surfaces; with teacher-explicit `outputPolicy.followUpPressure="high"`, capped render does NOT contain "comparison, and justification" and DOES contain the balanced phrase, while the uncapped render keeps the high phrase. Seam — with `mock.patch.dict(os.environ, _FLAGS_OFF)` (copy the D1 test's pattern, adding `PEDAGOGY_ENGINE_COMPLEXITY_CAP: ""`), `resolve_assignment_system_prompt` output equals the pre-change output for the standard grammar bootstrap.

Acceptance is the spec's, restated as behavior: flag off ⇒ all ~1790 tests green with the D1 file untouched, proving byte-identity; flag on ⇒ the three capped branches produce the posture lines + pressure cap + preview marker, the uncapped branches produce today's output. Post-deploy: revision healthy, `PEDAGOGY_ENGINE_COMPLEXITY_CAP=1` in the live env after the flip, rollback lever documented. The prompt change itself is not headlessly observable (prompt-internal, same as D1/D4) — runtime evidence is flag state + unit proof; behavioral burn-in rides Korean-bed voice dogfooding.

## Idempotence and Recovery

All edits are additive and re-runnable; tests are pure (env patched per-test). The worktree can be discarded and recreated at any point (`git worktree remove --force`). The deploy is safe to re-run (each build creates a new revision; traffic moves only on success); rollback of the feature is one env flip (`--update-env-vars PEDAGOGY_ENGINE_COMPLEXITY_CAP=0`) or `gcloud run services update-traffic lingual-app --region us-central1 --to-revisions <prev>=100` for the whole revision. The REPLACE-semantics trap to avoid on any later deploy: once the flag is flipped live, the cloudbuild substitution default MUST be committed as `'1'` first, or the next build reverts it — that is why milestone 4 pairs the flip with the durability commit.

## Artifacts and Notes

The stance block's shape after this change, for a capped voice learner (elided):

    TUTOR STANCE:
    - <feedback line>
    - <repair lines (recast-first if D1-gated)>
    - <affect lines, if strained>
    - <ASR lines (voice, D4)>
    - Run the task one step at a time: ...
    - You own the task state: ...
    - If the learner stalls or gives minimal answers twice in a row, ...
    - Check understanding before building on a step ...
    - Allow about 3000ms of productive silence ...
    - ...
    - Aim for ~8+ word learner turns; do not accept fragments as completion; ask for one more detail or reason when answers stay too brief.   <- capped: balanced phrase even if teacher set high
    - ...

## Interfaces and Dependencies

In `backend/services/pedagogy/proficiency_gate.py`:

    @dataclass(frozen=True)
    class ProficiencyGate:
        gated: bool
        tier: str
        source: str
        age_years: int | None = field(default=None, compare=False)

In `backend/services/pedagogy/task_posture.py` (new; stdlib-only, total):

    def complexity_capped(gate: Any) -> bool
    def task_posture_lines() -> list[str]
    def cap_follow_up_pressure(pressure: str) -> str

In `backend/services/pedagogy/integration.py`:

    def complexity_cap_enabled() -> bool   # reads PEDAGOGY_ENGINE_COMPLEXITY_CAP

`compile_prompt_plan(..., complexity_cap: bool = False)`; `PromptPlan.complexity_capped: bool = False`; `_build_tutor_stance(..., task_posture_lines: list[str] | None = None, complexity_capped: bool = False)`. No new pip dependencies, no DB schema change, no frontend change, no new endpoints.

## Revision Notes

- v1 2026-07-05 — authored from the approved spec (054288b) after seam verification; the compare=False resolution is new relative to the spec and logged in the Decision Log.
