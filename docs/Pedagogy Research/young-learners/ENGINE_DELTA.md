# Young-Learner Engine Delta — Track C analysis

Status: v1 — 2026-07-05. Internal analysis (no external research; no product decision made here).
Inputs: `RESEARCH_YL_GROUNDING.md` v1 (48 confirmed findings, YLn citations below),
`PEDAGOGY_ENGINE.md` @ HEAD, code @ HEAD (two load-bearing code facts re-verified 2026-07-05:
live STT default `gpt-realtime-whisper` at `backend/routes/chat.py:93`; pilot voice-consent
override at `backend/services/compliance.py:119`).
Owner: Product + Engineering

**Question answered:** per age band, which parts of the current pedagogy engine (invariants,
layers L1–L8, slices S1–S5, surfaces, assessment, compliance) survive as-is, survive with
parameter changes, or break structurally — and what must be built new. This is the engineering
input to the market-entry decision; Track B (KR market/regulatory) is the other input.

**Verdict vocabulary:** SURVIVES (use as-is) · MODULATES (parameter/config change inside the
existing architecture) · BREAKS (structural replacement needed) · NEW (does not exist today).
Bands follow Track A's corrected map: **4-6 is the structural boundary** (literacy/ASR/
perspective-taking gate at ~6-7); **7-9 and 10-13 are one modulation regime** with a graded,
high-variance 8–10 transition — where they differ it is noted inline.

---

## 1. Verdict at a glance

| Component | 4-6 | 7-9 | 10-13 |
|---|---|---|---|
| Inv 1 — meaning before form | SURVIVES (strengthens) | SURVIVES | SURVIVES |
| Inv 2 — one focus per turn | SURVIVES (→ approaches zero explicit foci) | SURVIVES | SURVIVES |
| Inv 3 — self-repair first | **BREAKS** (YL13) | **INVERTS at low proficiency** (YL12, YL26) | MODULATES: proficiency-gated (YL12, YL15) |
| Inv 4 — ASR-confidence gating | Principle SURVIVES; thresholds BREAK (YL27, YL32) + blind to LM-erasure (YL29) | MODULATES: context-conditioned (YL28, YL30, YL31) | MODULATES (near-adult WER ~12-13, YL27; erasure remains) |
| Inv 5 — post-task bundling | **BREAKS** (Track C inference from YL13 metalinguistic limits + YL50 attention — not directly studied) | MODULATES (shorter) | SURVIVES |
| Inv 6 — flow default, uptake exception | SURVIVES (flow-bias maximal) | SURVIVES | SURVIVES |
| L1 task families / library | **BREAKS** → NEW families (YL17, YL42, YL49) | MODULATES + 8-10 scaffold fallback (YL20, YL21) | MODULATES: complexity cap (YL19) |
| L2 compiler (PromptPlan spine) | SURVIVES structurally; compilation rules change | SURVIVES | SURVIVES |
| L3 learner model — proficiency frame | SURVIVES if oral-only (YL55) + proficiency sub-branch (YL41) | SURVIVES | SURVIVES |
| L3/S4.1 — affect model | **BREAKS** → caregiver-report construct (YL51) | MODULATES (adapted self-report from 7; YL56) | SURVIVES |
| L4/S3 coach track — side-channel concept | SURVIVES (voice, in-flow) | SURVIVES | SURVIVES |
| S3.2 chips / S3.1 review / S3.4 Ask — **text** renderings | **BREAKS** (pre-literate) | MODULATES (emergent literacy) | SURVIVES |
| L5 feedback routing matrix | SURVIVES as architecture; route table rewritten | SURVIVES + proficiency dimension | SURVIVES + proficiency dimension |
| L6 — voice-first | SURVIVES | SURVIVES | SURVIVES |
| L6 — text support surface | **BREAKS** → NEW visual/iconic scaffold | MODULATES | SURVIVES |
| L7 teacher debrief | SURVIVES + NEW caregiver surface | SURVIVES | SURVIVES |
| L8 teacher preview / policy-setter | SURVIVES (hagwon/kindergarten teacher is still the policy-setter) | SURVIVES | SURVIVES |
| S2 recycling (production hit-counts) | **BREAKS** → receptive/action evidence (YL42) | SURVIVES | SURVIVES |
| S5 director (drift heuristics) | BREAKS (assumes production volume) — deprioritized | SURVIVES | SURVIVES |
| Assessment (ACTFL-descended, `scoring.py`) | SURVIVES **only oral, interlocutor-mediated** (YL54, YL55) | SURVIVES | SURVIVES |
| STT path (`gpt-realtime-whisper`) | **BREAKS** (erasure + WER; YL27, YL29) | MODULATES (erasure-aware) | MODULATES (erasure-aware) |
| Compliance — voice consent gate | **BREAKS today** (pilot override; must revert) | same | same |
| Gamification / reward mechanics | High-risk: crowd-out + dark-pattern discipline (YL53, YL58) | MODULATES | SURVIVES (YL59, ~10+) |

The task–target alignment spine (DESIGN_LANGUAGE §A) **survives every band** — at 4-6 it changes
form: the designed constraint is enforced through action/pointing responses inside scripted
story/listen-and-do routines rather than through pushed speech (YL42, YL49).

---

## 2. The 7–13 regime — modulation work on the live engine

Everything below is config/parameter/routing work inside the existing architecture. Ordered by
leverage:

**D1 — Proficiency-gated feedback direction (L5 + L2 compilation rules).** The engine's
highest-evidence secondary lever (F5 prompts>recasts) inverts for low-proficiency, low-input EFL
learners: recasts beat explicit correction on both accuracy and WTC (YL12; explicit correction is
available-but-different at 7-8, YL26; metalinguistic transfer is live by Korean grades 4-6, YL15).
The L5 routing matrix already routes on target-type × affect × timing and already has an
affect-override precedent (Rassaei bias-to-recast) — **adding a proficiency×input-regime override
is the same architectural shape**: below a proficiency floor, `feedback_route` compiles to
`recast_first` even for rule-based grammar, and elicitation escalation is suppressed. No new
layer; a compilation-rule change plus routing-table content. This also matters INSIDE the market:
the semi-immersion kindergarten segment (15-25 h/wk) sits in the input regime of the immersion
evidence where prompts win (YL10 — an hours-regime analogy; that corpus is ages 9-12, not 4-7),
while the academy segment (1-5 h/wk) matches the inversion evidence (YL12) — so the gate must
key on learner profile, not on product SKU.

**D2 — Task-complexity cap + 8-10 turbulence fallback (L1).** Keep info-gap/opinion-gap/
decision-making but cap perspective-coordination demands below the secondary baseline even at
10-13 (perspective-tracking still non-adult at 13, YL19), and treat 8-10 as a high-variance zone
(YL20) with the 9/10 reactive→proactive negotiation hinge (YL21): scaffold-fallback behavior
(AI absorbs more of the coordination load) rather than a hard band switch. 1:1 dyadic format is
already our shape and is the favorable one (YL25).

**D3 — Scripted-read / repeat-after sub-task family (L1, new family, small).** Scripted speech is
a ~7-8× ASR-reliability lever vs spontaneous (YL30). A `scripted_practice` task family (model →
repeat → vary) gives young/low-proficiency learners an ASR-reliable warm-up phase inside the
pretask slot, and doubles as the highest-confidence pronunciation-evidence source. Cheap to add
to the task library (§8's versioned in-repo templates).

**D4 — Child ASR posture (Inv 4 thresholds + retry/backoff).** Confidence thresholds become
age/context-conditioned (WER is age-graded ~7-fold, YL27, and environment/task-format move it as
much as age, YL28/YL30/YL31). Add child-specific retry behavior: after a misrecognition children
hyperarticulate and raise pitch, degrading the retry (YL34) — so no identical re-prompting;
reformulate or downshift the expected response instead.

**D5 — Erasure-aware feedback economics (cross-cutting).** Our live STT default is
`gpt-realtime-whisper` (`chat.py:93`) — the LM-smoothed off-the-shelf class that silently erases
44-57% of true learner errors, 38% even fine-tuned (YL29). For adults we chose it precisely
because smoothing reads better; for young learners the tradeoff flips: every downstream error
consumer (error detection, chip gating, recast triggers) is blind to erased errors. Near-term
posture: treat "no error detected" as weak evidence at young bands (esp. in analytics honesty and
teacher debrief caveats — extends the existing LIMITATIONS #7/#8 discipline), and measure our
actual erasure rate (telemetry Q3 in the report) before considering a non-LM (CTC-class) path,
which is outside the current stack. `REALTIME_TRANSCRIPTION_MODEL` env override exists but both
available models are LM-based — the fix is architectural honesty first, model work later.

**D6 — Session shape config (L1 phase model).** Session length/pacing becomes a band parameter
(7-min classroom attention floor vs ~15-min structured 1:1, YL50 — our 1:1 format sits on the
favorable side). Task repetition is a usable session-design lever at ~10+ (YL45, low strength —
and the underlying studies repeated the task shape with fresh content, not literal identical
scenes): recycling scenario *shape* across sessions is already S2-adjacent behavior.

**D7 — Engagement mechanics audit (product, not engine).** Completion-not-minutes predicts gains
at academy-level input (YL44). But tangible/expected rewards crowd out intrinsic motivation MORE
in children (YL53) and manipulative mechanics are near-universal-yet-avoidable in the under-6
app ecosystem (YL58). Rule: progress/completion framing yes; streaks, guilt-tripping characters,
time-pressure mechanics no. Gamification-for-achievement evidence holds ~10+ only (YL59).

**D8 — Teacher scaffolding stays load-bearing (L8/product posture).** For Korean public
elementary (~9-12), unmediated learner-chatbot interaction was explicitly NOT treated as
sufficient (YL39) — the teacher-designed → AI-executed spine is a fit, not a liability, for this
market. Korean low-input starters do not self-converge (YL16), which strengthens the
assignment/recycling posture over free-practice.

**Compliance prerequisite (before ANY minor-focused pilot, 7-13 included):** revert the
`_compute_voice_allowed` pilot override (`compliance.py:119` returns True unconditionally today;
the prior gate is preserved in the comment). Guardian consent must actually gate voice again;
`guardian_packets` substrate already exists. COPPA puts the entire US <13 band, and PIPA the
KR <14 band, in guardian-consent territory — Track B details the KR side.

## 3. The 4-6 program — a different engine, honestly scoped

Not a parameter set. What dies, what replaces it, what's genuinely unsolved:

**Dies:** forced output as the default evidence stream; prompt-first/self-repair elicitation and
all grammar-term feedback (YL13); the info-gap/opinion-gap/decision task set (hard floor ~7,
YL17); every text-rendered coach surface (chips, Ask tab, post-task review panel); WTC/anxiety
self-report (YL51); single-scene 10-25-min session shape; text-mediated assessment items (YL54).

**Replaces it:** input-based `listen_and_do` tasks with action/pointing responses as the evidence
stream (YL42 — receptive+productive gains with zero forced production) and adult-scripted
dialogic-story routines (YL49, d=0.25-0.66) — both preserve task–target alignment in play/story
form; AI as **co-actor/scaffold inside the task** before any peer-style negotiation (YL43);
recast-and-model feedback only; caregiver-reported communicative-participation as the affect
construct (YL51) and a caregiver-facing debrief surface (the engine doc's own "guardian
visibility" precondition); oral-only interlocutor-mediated assessment (SOPA/ELLOPA-style, YL55);
a proficiency-conditioned sub-branch even within 4-6 (benefit tracks baseline proficiency, not
age-in-months, YL41). Guardrail design must separate two constructs: **parasocial attachment**
peaks at 4-6 and declines by 7-9 (YL37) → caregiver-visibility weighting goes to the youngest
band; but **epistemic over-trust** does NOT simply peak at the youngest age — a protective
human-default bias exists at 3 and competence-over-animacy trust strengthens from ~5 (YL35), so
over-trust guardrails may need to *increase* into 7-9, not taper. Counterintuitive note: the AI
may be a *lower*-anxiety interlocutor for shy children (YL52).

**Genuinely unsolved:** ASR. WER up to 35% at 4-6 and "dramatically worse" below ~6-7 (YL27,
YL32), plus the erasure problem (YL29 — studied at ~9-14; extrapolated to 4-6 by mechanism, as
the report itself does), means per-turn error-level feedback may be
architecturally unreachable at this band with current stack — which pushes the 4-6 design toward
comprehension-evidence (action responses, selection taps) where ASR is not in the loop at all.
That is a coherent engine, but it is a **new render target and a new evidence model**, not a
prompt change. Also: no confirmed study covers Korean pre-literate children at low-input EFL in
conversational-AI modality (report's top evidence gap) — a 4-6 build would be inference from
adjacent populations.

## 4. Build-order recommendation

1. **Enter at 7-13 (elementary conversation-academy segment) first.** It is modulation work
   (D1-D8) on a live, production-proven engine; the evidence base is directly on-population
   (YL12, YL16, YL39, YL44); and the compliance work required (consent-gate revert + guardian
   flow) is work we owe the current school product anyway. The 8-10 turbulence is handled as
   scaffold-fallback, not a blocker.
2. **Hold 4-6 as a separately-gated program**, contingent on three things: (a) the Track B
   regulatory read on the kindergarten segment; (b) an ASR feasibility spike on real Korean
   child voices — measure our actual WER + erasure rates (report telemetry Q1/Q3) before
   believing any per-turn feedback design; (c) appetite for a new render target (visual/action
   surface + caregiver surface). Do not let 4-6 ride along implicitly with a 7-13 entry.
3. **Track B prompt should now prioritize**: 학원법/PIPA mechanics for the elementary-academy
   segment first, 영어유치원 legal-status exposure second, competitor scan focused on 7-13
   speaking products. (A's band verdict de-prioritizes the 4-6 segment as the entry wedge.)

**Strategic caveat (unchanged from Track A kickoff):** this document is the engineering input to
the entry decision, not the decision. A 7-13 KR entry still forks buyer, compliance, and GTM from
the current US school-integration priority — that tradeoff is decided by the human, informed by
Track B.

## 5. What this analysis deliberately did not do

No PRD/TECH_SPEC/TASKS changes (no scope decision yet); no implementation specs for D1-D8 (each
is a spec-agent-sized item once entry is decided); no re-litigation of Track A evidence (this doc
inherits its caveats — notably the thin 4-6 low-input-EFL base, the single-study status of
YL42/YL43, and YL45's weak, only-partially-replicated effect).
