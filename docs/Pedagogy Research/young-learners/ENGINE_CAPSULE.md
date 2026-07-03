# Engine Capsule — context for the Young-Learner (4–13) deep-research run

Status: research-run attachment, written 2026-07-04. Distilled from our internal engine
architecture spec (`PEDAGOGY_ENGINE.md` — not attached; this capsule replaces it).
Purpose: this file is an **attachment for a GPT Deep Research run**. The research agent has **no
access to our repository** — this capsule plus the attached `RESEARCH_SLA_GROUNDING.md` are its
only context about us. It gives the *minimum* accurate picture of what Lingual runs today, so
findings land as a **delta against an existing secondary-level engine** — without anchoring the
research on our secondary-level design choices. It is not a spec and must not be treated as one.
Any file paths mentioned inside the attachments are internal repository paths — ignore them.

---

## What Lingual is

An AI platform for **teacher-designed speaking practice, AI-executed at student scale**. The learner
holds a real conversation with a realtime **voice** tutor (or a text tutor); a deterministic backend
**pedagogy engine** compiles teacher intent — target expressions/vocabulary, focus grammar, scenario,
success criteria, feedback policy, language-mix intensity — into the session plan, the tutor's
behavior, and per-turn coaching. The engine is content-source-agnostic and locale-parametric (no
language is hard-coded; current deployments span es/fr/ko/ru/he/tl/en learning targets).

## The current engine in one screen

Six layers + governance: **L1** teaching plan (task families: information-gap / opinion-gap /
decision-making) · **L2** teacher-constraint compiler (the spine: teacher fields → typed targets with
feedback routes) · **L3** learner model (static ACTFL band + heuristic per-target coverage tiers +
readiness/affect heuristic) · **L4** turn decisions (live coach chips, promote-back of repeated
errors, learner-initiated "Ask" help) · **L5** feedback-policy routing (grammar → prompt/elicitation
first, lexical → recast first; mode = fluency_first/balanced/accuracy_first) · **L6** multimodal
surface (voice-first + a **text sidecar**: live chips, Ask tab, post-task review panel) · **L7**
teacher debrief/analytics · **L8** teacher preview of compiled policy.

Build state: S1 (compiler spine) → S2 (cross-session target recycling) → S3 (live coach track) →
S4 (affect heuristic + teacher debrief) are **shipped and live in production**; S5 (mid-session drift
re-steering) is built but activation is evidence-gated.

**Pedagogy invariants** (engine-wide, derived from secondary/adult SLA evidence):
1. Meaning before form.
2. One correction focus per learner turn.
3. Self-repair first — elicit before modeling the answer.
4. ASR-confidence gating — never score a possible mishearing as a learner error.
5. Post-task bundling — non-critical errors accumulate into a short (20–40s) post-task review.
6. Flow by default, uptake by exception — interrupt only for repeated or teacher-target errors.

## The design spine — task–target alignment (from our design language)

The thesis every assignment is built on: *an assignment is a designed constraint on an open-ended
dialogue* — the task must make the target language **necessary, not optional**; a good assignment
is one where succeeding at the task requires using the targets. For secondary learners this
survived verification (task *design* forces the form; task *difficulty* as a grammar-forcer was
refuted — see attached `RESEARCH_SLA_GROUNDING.md` F1/F3). **Open question for this run:** does
this spine survive early-childhood pedagogy, or does the young-learner evidence favor
input-flooding, routine, and play over target-forcing task design?

## Assumptions baked in today that are SECONDARY+ (≈13 and up) — the parts under question

1. **The learner reads.** Coach chips, the Ask tab, the post-task review, captions, and every text
   scaffold assume fluent literacy in both UI language and target language.
2. **The learner has metalinguistic capacity.** "Self-repair first" elicitation, grammar-term
   feedback catalogs, and prompt-first routing for rule-based grammar all assume the learner can
   think *about* language when cued.
3. **Proficiency frame is ACTFL** with an Intermediate-Mid/High fallback; affect uses WTC/anxiety
   constructs from adolescent/adult literature.
4. **Task families assume abstract reasoning** — opinion-gap debate and decision-making negotiation
   are the core shapes; there is no play, story, song, routine, or TPR-shaped task family.
5. **Session shape** is a single ~10–25 minute goal-driven conversation scene with a reflective
   post-task review.
6. **The policy-setter is a schoolteacher** authoring assignments in an LMS-integrated workflow;
   debrief surfaces are teacher-facing.
7. **ASR expectations are tuned to adolescent/adult speech**; confidence gating exists but
   thresholds were never designed for child voices.

Our engine spec itself already fences this off: *"younger-child mode is out of scope until
age-band policy, guardian visibility, and child-ASR thresholds are designed explicitly."* This
research run is step one of exactly that design.

Age is already a **secondary branch** in the learner model (proficiency is primary; age modulates
session length, multimodal density, correction conservativeness, ASR thresholds) — so the
architecture has a slot for age policy; what it lacks is the **evidence** for what the policy should
be, and whether "modulation" is even sufficient below some age boundary (vs. a structurally
different engine).

## What is NOT in question (do not spend research budget here)

- Whether AI conversational tutors advance L2 acquisition at all — already grounded (chatbot
  meta-analysis g≈0.608; see attached `RESEARCH_SLA_GROUNDING.md`, finding F8).
- The secondary-level engine design itself — F1–F8 in the attached `RESEARCH_SLA_GROUNDING.md` are
  verified for that population; the question is which of them **hold, invert, or become
  inapplicable** at 4–13.
- Engine implementation design for young learners — that is a downstream internal task fed by this
  research, not part of it.
