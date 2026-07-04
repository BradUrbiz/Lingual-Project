# Young-Learner D1 — Proficiency-Gated Feedback Direction

Status: LIVE — CUT OVER 2026-07-05 (`PEDAGOGY_ENGINE_PROFICIENCY_GATE=1`, rev `lingual-app-00100-mwn`, cloudbuild default `'1'`)
Evidence: `docs/Pedagogy Research/young-learners/RESEARCH_YL_GROUNDING.md` YL12 / YL13 / YL15
Delta analysis: `docs/Pedagogy Research/young-learners/ENGINE_DELTA.md` §2 D1

## Problem

The engine's highest-evidence lever routes grammar targets prompt-first (elicit self-repair;
Lyster). For low-proficiency, low-input EFL learners — the Korean elementary-academy entry
population — that direction *inverts*: recasts beat explicit correction on accuracy AND
willingness-to-communicate (YL12, mean age ~10), and metalinguistic self-repair presupposes
capacity that consolidates only through ~7 and transfers by KR grades 4-6 (YL13, YL15).

## Design

One new pure module + the established S2/S4.1 reader/threading shape; no new persistence,
no new endpoint, byte-identical when off.

- `pedagogy/proficiency_gate.py` (pure, stdlib-only): `compute_proficiency_gate(profile_context)
  -> ProficiencyGate{gated, tier, source}`. Precedence: assessment level string (scale-free) >
  assessment `global_stage` (band-scale-aware: novice = ≤2 of 10 / ≤1 of 5, legacy-scale
  inference mirrors `get_user_proficiency_context`) > profile `age ≤ 12` proxy > ungated.
  Total function; malformed input → UNGATED.
- Reader `practice_analytics.compute_student_proficiency_gate(db, uid)`: flag gate OUTSIDE the
  try (off ⇒ zero reads ⇒ None), fail-open. One profile read; no session reads.
- Threading: `chat.py` (both voice + text assignment call sites) → `resolve_assignment_system_prompt`
  → `compile_prompt_plan(proficiency_gate=…)`. When gated: every `Target.feedback_route` floors
  to `recast_first` (grammar included) and `repair_directive_lines(proficiency_gated=True)`
  emits ONE recast-and-flow line whose escalation *models* the form ("briefly model the correct
  form and invite them to try it once more") instead of prompting self-correction.
- L8 honesty: `serialize_plan_preview` adds `correctionPosture.proficiencyGated` + `…GateSource`
  only when gated (preview shape unchanged otherwise).

## Decisions (and rejected alternatives)

1. **Proficiency primary, age proxy secondary** — per engine §7. Rejected: age-primary banding
   (Track A verdict: feedback is proficiency-gated, not age-gated between 7-13).
2. **Gate overrides the correction FORM even against `recast_default=False`** — bounded nudge:
   correction still fires, only elicitation form is replaced. Rejected: honoring teacher
   elicitation preference below the floor (YL12 is evidence that the form itself harms there).
3. **Applies to all assessed-novice learners, not only children** — consistent with F5
   (prompts favor higher proficiency). Rejected: AND-ing an age condition — it would silently
   keep the inverted route for adult novices with no evidence in their favor.
4. **No-signal students stay ungated** (school students without assessment or profile age render
   byte-identically). Rejected: defaulting KR classes to gated via locale — org/class-level
   policy is a later, teacher-visible knob, not an inference.
5. **Deferred**: threading into S3.2 chip prompts / S3.3 promote-back thresholds;
   `analysis_state` snapshot; input-regime dimension (segment data doesn't exist yet).

## Acceptance (verified)

- Flag off / gate None: assignment prompts byte-identical (golden + new equality tests).
- Gated: all routes recast-first; single gated stance line; preview shows the gate.
- Reader: off ⇒ zero db calls; on ⇒ one profile read; db failure ⇒ ungated, never 500.
- Full backend suite: 1725 tests OK (2026-07-05).

## Cutover

Flip `PEDAGOGY_ENGINE_PROFICIENCY_GATE=1` (cloudbuild default `'0'` → `'1'` for durability)
after KR 7-13 dogfood; add the LIMITATIONS entry then. Rollback:
`gcloud run services update lingual-app --update-env-vars PEDAGOGY_ENGINE_PROFICIENCY_GATE=0`.
