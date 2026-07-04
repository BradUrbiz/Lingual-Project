# Track A Handoff — Young-Learner (4–13) SLA Deep Research

Status: **FIRED 2026-07-04 — report landed** at `RESEARCH_YL_GROUNDING.md` (v1: 73 raw claims →
60 deduped → 48 confirmed / 12 killed via 3-vote adversarial verification; mixed Sonnet/Opus
pipeline, 187 agents). **Track C engine-delta DONE 2026-07-05** (`ENGINE_DELTA.md` —
recommendation: enter 7-13 first via modulation items D1-D8; hold 4-6 as a gated program).
Next: Track B (KR market/regulatory), prompt priorities refined in ENGINE_DELTA §4.3.
Owner: Product + Engineering

## Why this run exists

New market under evaluation: ages 4–13 — Korean English-medium kindergartens (semi-immersion,
roughly 15–25 h/week of English exposure) through conversation-focused elementary academies
(roughly 1–5 h/week). The current pedagogy engine is designed and evidence-grounded for ~13+
(`RESEARCH_SLA_GROUNDING.md`, HS advanced Spanish). Early-childhood / elementary L2 needs a
substantially different engine — but *how* different, and *where the boundaries fall inside 4–13*,
is an evidence question, not an opinion. This run buys that evidence before any design work.

Track split (decided 2026-07-04):
- **Track A (this run):** young-learner SLA / child-development / child-HCI evidence.
- **Track B (separate, later run):** Korean market, regulation (영어유치원 legal status, 학원법,
  PIPA under-14 guardian consent), competitive landscape. Deliberately NOT mixed into A.
- **Track C (internal, after A):** engine-delta analysis — which of S1–S5 survives per age band.
  Done by us with codebase knowledge; explicitly out of the research agent's scope.

## How to fire

Invoke `/deep-research` with the args block below, verbatim. Precedent run: the Teacher-FDE SLA
grounding (2026-06-27, Opus 4.8, 5 angles, 24 sources, adversarial 3-vote verification) — same
rigor and output shape expected. Report destination:
`docs/Pedagogy Research/young-learners/RESEARCH_YL_GROUNDING.md`.

## Files the agent must read before searching (and why these, only these)

| File | Role |
|---|---|
| `docs/Pedagogy Research/young-learners/ENGINE_CAPSULE.md` | What we run today, plus the explicit list of secondary-level assumptions under question. Frames every finding as a delta. |
| `docs/school-integration/teacher-fde/RESEARCH_SLA_GROUNDING.md` | Our verified secondary-level grounding (F1–F8). Not to be re-verified generally — but each finding must be tested for whether it holds / inverts / goes inapplicable at 4–13. |
| `docs/school-integration/teacher-fde/DESIGN_LANGUAGE.md` §A only | The task–target alignment spine. One research sub-question hangs on it (does "designed constraint on dialogue" survive play-based early childhood pedagogy?). |

Deliberately NOT attached: `PEDAGOGY_ENGINE.md` and S1–S5 spec files (the capsule replaces them —
full specs would anchor the research on our secondary-level choices and burn context), PRD/TECH_SPEC
(product scope is not the research question), prior deep-research reports (superseded as inputs by
the two grounding docs above).

---

## The prompt (paste as `/deep-research` args)

```
Research question: For children ages 4-13 learning a foreign language through conversational-AI
speaking practice — primary population: Korean children learning English in (a) English-medium
kindergartens (semi-immersion, ~15-25 h/week exposure, ages 4-7) and (b) conversation-focused
elementary academies (~1-5 h/week, ages 7-13) — what does the SLA, child-development, and
child-computer-interaction evidence establish about how such practice must be designed, and where
do the pedagogically meaningful AGE-BAND BOUNDARIES fall within 4-13?

Read before searching:
1. docs/Pedagogy Research/young-learners/ENGINE_CAPSULE.md — what we run today (an engine designed
   and validated for ~13+), including the explicit list of secondary-level assumptions under
   question. Every finding should land as a DELTA against this.
2. docs/school-integration/teacher-fde/RESEARCH_SLA_GROUNDING.md — our adversarially-verified
   secondary-level grounding (findings F1-F8). Do NOT re-verify these in general; DO test, for each
   one your angles touch, whether it holds, inverts, or becomes inapplicable for 4-13.
3. docs/school-integration/teacher-fde/DESIGN_LANGUAGE.md §A only — the task-target alignment
   thesis ("an assignment is a designed constraint on an open-ended dialogue"). One sub-question
   below tests whether this spine survives early-childhood pedagogy.

HEADLINE DELIVERABLE — the age-band boundary verdict. Our working hypothesis to attack:
pre-literate 4-6 / emergent-literacy 7-9 / fluent-literacy 10-13. For each of (a) corrective-
feedback type, (b) task shape, (c) modality and interface, (d) session structure and length,
(e) assessment framework: where does the evidence actually draw the lines? If it draws different
lines than our hypothesis — or shows a dimension where banding by age is the wrong frame entirely
(e.g., L1 literacy or proficiency gates matter more than age) — say so explicitly. Also answer:
below which boundary is a structurally DIFFERENT engine required, versus parameter modulation of
the existing one?

Angle 1 — Age effects and input regime. What does instructed-vs-immersion evidence (Barcelona Age
Factor project and successors; East Asian early-EFL studies) say about early-start efficacy at
different input intensities? Deliverables: the approximate input threshold (h/week) separating
"younger-is-better" regimes from "older-learns-faster" regimes; what this implies for a product
spanning a semi-immersion kindergarten segment AND a low-input academy segment; the development of
metalinguistic awareness across 4-13 and its dependence on L1 literacy (Korean L1 specifically
where evidence exists).

Angle 2 — Corrective feedback and interaction for child L2 learners. Our highest-evidence
secondary-level lever is corrective feedback with prompts/elicitation > recasts (F4/F5) — and the
foundational Lyster & Ranta 1997 corpus was itself child (grade 4-6) French immersion. What do
age-moderator meta-analyses and child-specific studies actually show for 4-6, 7-9, 10-13: when does
elicitation/self-repair become usable; when does metalinguistic feedback start to work; what is the
evidenced feedback posture for pre-literate learners (recast-and-flow? modeling and repetition?
nothing explicit at all?); what is known about children's capacity for negotiation of meaning
(Oliver and successors) and uptake?

Angle 3 — Task shapes and session design for young learners. Task-based instruction adapted for
children (input-based tasks — Shintani; child TBLT studies), TPR, story-based and narrative
approaches, songs/chants/games, pretend-play and role-play with characters or puppets. Which task
families have evidence per band; what replaces our information-gap / opinion-gap / decision-making
set below the age where those work; attention-span and session-length evidence per band; the role
of repetition and routine (vs. novelty) in early-childhood L2; whether the task-target alignment
spine (DESIGN_LANGUAGE §A) survives — i.e., can a play-shaped task still be a designed constraint
that makes target language necessary, or does early-childhood evidence favor input-flooding over
target-forcing?

Angle 4 — Children and voice AI. Child ASR accuracy by age (especially 4-7: developmental
pronunciation, pitch, disfluency) and the consequences for feedback gating — how conservative must
correction be when recognition itself is unreliable; evidence on children conversing with voice
agents and conversational agents (comprehension, turn-taking, conversational repair, over-trust and
anthropomorphism, parasocial attachment — benefits AND documented risks); design guidance from
child-computer-interaction literature for pre-readers (visual/iconic scaffolding, caregiver co-use
patterns); documented failure modes of speech technology with young children.

Angle 5 — Measuring child L2 speaking, and child affect. Which proficiency frameworks are valid
for 4-13 oral L2 (Cambridge YLE Starters/Movers/Flyers, CEFR young-learner adaptations, WIDA,
SOPA/ELLOPA, GSE young learners); what oral-production measures are reliable per band; motivation,
engagement, and anxiety constructs for children (is willingness-to-communicate even a meaningful
construct at age 5, and what replaces it); evidence on rewards, characters, and gamification for
young learners — effects on engagement AND documented harms or motivational crowding-out.

Cross-cutting requirements for every claim:
- Tag with age band(s) [4-6] [7-9] [10-13] and population type (instructed EFL / immersion /
  naturalistic-bilingual / L1) — do NOT let immersion findings masquerade as low-input-EFL findings;
  the input-regime distinction is load-bearing for this product.
- Where a claim touches one of the six engine invariants or one of F1-F8 (both listed in the
  capsule), name it and state: holds / inverts / inapplicable — with the band it applies to.
- Prefer meta-analyses and child-specific primary studies; East Asian EFL populations are
  especially valuable; effect sizes and delayed-post-test results where available.

Out of scope — do not spend budget: Korean market sizing, competitor analysis, legal/regulatory
research (PIPA/COPPA compliance design is a separate track; note a regulation only where it
directly constrains pedagogy or architecture, e.g., processing minors' voice data), engine
implementation design, UI design.

Output: mirror the structure of RESEARCH_SLA_GROUNDING.md — Headline; Age-band boundary verdict
(the headline deliverable, its own section); Confirmed findings (effect sizes, citations, explicit
caveats); Refuted or unsupported common beliefs — especially commercially convenient ones (e.g.,
"start at 4 or the window closes", "more correction = more learning", "kids learn effortlessly");
Evidence gaps stated as gaps; Open questions our own product telemetry could answer; Implications
for the engine, tagged per layer/invariant per band. Write the report to
docs/Pedagogy Research/young-learners/RESEARCH_YL_GROUNDING.md.
```

---

## What happens after the run

1. Fold the report into a Track C engine-delta analysis (internal): per age band, which of S1–S5
   survives, which invariants flip, what new layers/render targets are required.
2. Fire Track B (KR market/regulatory) as a separate `/deep-research` run — its prompt should be
   written only after A's band verdict, since the viable band determines which market segment and
   which regulations matter most.
3. Only then: product decision on whether/where to enter, weighed against the current school-
   integration priority.
