# Track A Handoff — Young-Learner (4–13) SLA Deep Research

Status: ready to fire, 2026-07-04
Owner: Product + Engineering
Target harness: **GPT Deep Research** (ChatGPT). It has **no filesystem or repository access** —
its entire context is the pasted prompt plus the attached files. Everything it needs must be in
those two channels; everything else here is for us.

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

1. Open GPT Deep Research and **attach exactly two files**:

| Attachment | Role |
|---|---|
| `docs/Pedagogy Research/young-learners/ENGINE_CAPSULE.md` | Self-contained picture of what we run today + the explicit list of secondary-level assumptions under question + the task–target alignment thesis (folded in from `DESIGN_LANGUAGE.md` §A so that doc need not be attached). Frames every finding as a delta. |
| `docs/school-integration/teacher-fde/RESEARCH_SLA_GROUNDING.md` | Our verified secondary-level grounding (F1–F8). Not to be re-verified generally — but each finding must be tested for whether it holds / inverts / goes inapplicable at 4–13. |

2. **Paste the prompt block below verbatim.**
3. When the run finishes, save the report into the repo as
   `docs/Pedagogy Research/young-learners/RESEARCH_YL_GROUNDING.md` (the agent cannot write files;
   archiving is our step). Then distill it the way `RESEARCH_SLA_GROUNDING.md` distilled its run.

Deliberately NOT attached: `PEDAGOGY_ENGINE.md` and the S1–S5 spec files (the capsule replaces
them — full specs would anchor the research on our secondary-level choices and waste attachment
context), `DESIGN_LANGUAGE.md` (only its §A thesis matters here and that is folded into the
capsule; §B–§E would anchor the agent on secondary-level variables and archetypes), PRD/TECH_SPEC
(product scope is not the research question), prior deep-research reports (superseded as inputs by
the two attachments).

---

## The prompt (paste into GPT Deep Research, with the two attachments)

```
Research question: For children ages 4-13 learning a foreign language through conversational-AI
speaking practice — primary population: Korean children learning English in (a) English-medium
kindergartens (semi-immersion, ~15-25 h/week exposure, ages 4-7) and (b) conversation-focused
elementary academies (~1-5 h/week, ages 7-13) — what does the SLA, child-development, and
child-computer-interaction evidence establish about how such practice must be designed, and where
do the pedagogically meaningful AGE-BAND BOUNDARIES fall within 4-13?

Two files are attached; read both before searching:
1. ENGINE_CAPSULE.md — what we run today (an AI speaking-practice engine designed and validated
   for learners ~13+), including the explicit list of secondary-level assumptions under question,
   our six pedagogy invariants, and our task-target alignment thesis. Every finding should land as
   a DELTA against this.
2. RESEARCH_SLA_GROUNDING.md — our verified secondary-level research grounding (findings F1-F8).
   Do NOT re-verify these in general; DO test, for each one your searches touch, whether it holds,
   inverts, or becomes inapplicable for ages 4-13.
File paths mentioned inside the attachments are internal repository paths — ignore them; the two
attachments are self-contained.

HEADLINE DELIVERABLE — the age-band boundary verdict. Our working hypothesis to attack:
pre-literate 4-6 / emergent-literacy 7-9 / fluent-literacy 10-13. For each of (a) corrective-
feedback type, (b) task shape, (c) modality and interface, (d) session structure and length,
(e) assessment framework: where does the evidence actually draw the lines? If it draws different
lines than our hypothesis — or shows a dimension where banding by age is the wrong frame entirely
(e.g., L1 literacy or proficiency gates matter more than age) — say so explicitly. Also answer:
below which boundary is a structurally DIFFERENT engine required, versus parameter modulation of
the existing one?

Cover these five angles:

Angle 1 — Age effects and input regime. What does instructed-vs-immersion evidence (Barcelona Age
Factor project and successors; East Asian early-EFL studies) say about early-start efficacy at
different input intensities? Deliverables: the approximate input threshold (hours/week) separating
"younger-is-better" regimes from "older-learns-faster" regimes; what this implies for a product
spanning a semi-immersion kindergarten segment AND a low-input academy segment; the development of
metalinguistic awareness across 4-13 and its dependence on L1 literacy (Korean L1 specifically
where evidence exists).

Angle 2 — Corrective feedback and interaction for child L2 learners. Our highest-evidence
secondary-level lever is corrective feedback with prompts/elicitation > recasts (attached findings
F4/F5) — and the foundational Lyster & Ranta 1997 corpus was itself child (grade 4-6) French
immersion. What do age-moderator meta-analyses and child-specific studies actually show for 4-6,
7-9, 10-13: when does elicitation/self-repair become usable; when does metalinguistic feedback
start to work; what is the evidenced feedback posture for pre-literate learners (recast-and-flow?
modeling and repetition? nothing explicit at all?); what is known about children's capacity for
negotiation of meaning (Oliver and successors) and uptake?

Angle 3 — Task shapes and session design for young learners. Task-based instruction adapted for
children (input-based tasks — Shintani; child TBLT studies), TPR, story-based and narrative
approaches, songs/chants/games, pretend-play and role-play with characters or puppets. Which task
families have evidence per band; what replaces our information-gap / opinion-gap / decision-making
set below the age where those work; attention-span and session-length evidence per band; the role
of repetition and routine (vs. novelty) in early-childhood L2; whether our task-target alignment
thesis (see ENGINE_CAPSULE.md, "The design spine") survives — i.e., can a play-shaped task still
be a designed constraint that makes target language necessary, or does early-childhood evidence
favor input-flooding over target-forcing?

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
  naturalistic-bilingual / L1) — do NOT let immersion findings masquerade as low-input-EFL
  findings; the input-regime distinction is load-bearing for this product.
- Where a claim touches one of the six engine invariants or one of F1-F8 (both in the
  attachments), name it and state: holds / inverts / inapplicable — with the band it applies to.
- Grade evidence strength explicitly per finding: meta-analysis / multiple independent studies /
  single study / theory-only. Keep strong and weak evidence visibly separate; prefer meta-analyses
  and child-specific primary studies; East Asian EFL populations are especially valuable; report
  effect sizes and delayed-post-test results where available.

Out of scope — do not spend budget: Korean market sizing, competitor analysis, legal/regulatory
research (compliance design is a separate track; note a regulation only where it directly
constrains pedagogy or architecture, e.g., processing minors' voice data), engine implementation
design, UI design.

Structure the final report as:
1. Headline (one paragraph).
2. Age-band boundary verdict (the headline deliverable, its own section).
3. Confirmed findings (numbered, each with effect sizes, citations, evidence grade, explicit
   caveats, age-band and population tags, and any invariant/F1-F8 verdicts).
4. Refuted or unsupported common beliefs — especially commercially convenient ones (e.g., "start
   at 4 or the window closes", "more correction = more learning", "kids learn effortlessly").
5. Evidence gaps, stated as gaps — do not paper over them with theory presented as findings.
6. Open questions that a deployed product's own telemetry could answer.
7. Implications for the engine, organized per layer/invariant per band.
Include full source citations with links.
```

---

## What happens after the run

1. Archive the report as `docs/Pedagogy Research/young-learners/RESEARCH_YL_GROUNDING.md` and
   distill a verified-claims summary from it (our step — the agent cannot write to the repo).
2. Fold the report into a Track C engine-delta analysis (internal): per age band, which of S1–S5
   survives, which invariants flip, what new layers/render targets are required.
3. Fire Track B (KR market/regulatory) as a separate run — its prompt should be written only after
   A's band verdict, since the viable band determines which market segment and which regulations
   matter most.
4. Only then: product decision on whether/where to enter, weighed against the current school-
   integration priority.
