# Young-Learner (4-13) Engine — SLA Grounding (research synthesis)

**Status:** v1 — deep-research run 2026-07-04 (mixed Sonnet/Opus pipeline; 5 angles; 73 raw claims → 60 deduped → 48 confirmed / 12 killed / 0 unverified via 3-vote adversarial verification).

**Scope.** This document grounds engine design for children ages 4–13 practicing a foreign language through conversational AI, with the primary population being Korean children learning English in (a) English-medium/semi-immersion kindergartens (~15–25 h/week, ages 4–7) and (b) conversation-focused elementary academies (~1–5 h/week, ages 7–13). It exists to test — not confirm — the working age-band hypothesis **pre-literate 4-6 / emergent-literacy 7-9 / fluent-literacy 10-13**, and to flag where the secondary-level engine (validated ~13+) holds, inverts, or becomes inapplicable below 13. Every finding carries an age-band tag, a population tag, and an engine-relevance verdict. The **input-regime distinction is load-bearing throughout**: immersion (15–25 h/week ambient) and low-input instructed-EFL (1–5 h/week) findings are never merged, because the product spans both and they diverge sharply. Out of scope: market sizing, competitors, legal/regulatory (noted only where it constrains pedagogy or voice-data architecture), engine implementation, UI.

---

> **Headline.** No maturational grammar-learning cliff exists anywhere in 4–13 (c01, c02), so the pedagogically meaningful boundaries are NOT about learning capacity — they are about **literacy onset, perspective-taking maturity, ASR reliability, and which assessment/affect construct is even measurable**. Those four axes do not step at the same age, and two of them (feedback strategy, task shape) gate on **L1-literacy and proficiency, not chronological age**. The hypothesized 4-6/7-9/10-13 split survives as a coarse convenience but is contradicted in detail: the field's own assessment boundaries sit at **8/9 and 12/13** (c08), the collaborative-task transition zone is a **turbulent 8–10** rather than a clean 9/10 line (c20), and the single sharpest, most operational break is at **~6-7 for ASR and literacy** (c27, c32, c54) — below which a structurally different engine (input-based comprehension tasks, no forced output, non-metalinguistic feedback, caregiver-mediated assessment) is required, not a parameter tweak.

---

## THE AGE-BAND BOUNDARY VERDICT

The 4-6/7-9/10-13 hypothesis **partially survives as an operational convenience but is wrong on the details that matter**. Where the evidence actually draws lines:

**(a) Corrective-feedback type.** The break is a **proficiency/literacy gate, not an age line**. "Prompts/elicitation beat recasts" is child-sourced but comes entirely from **immersion** populations (c10 Lyster & Ranta 9–12; c11 NZ ESOL) — it must NOT be exported to low-input EFL children unexamined. In genuinely low-input EFL, the direction **inverts**: recasts beat explicit correction on both accuracy and willingness-to-communicate for young pre-intermediate learners (c12, mean age 10). At very low proficiency (c26, age 7–8), negotiation volume collapses regardless of age and children spontaneously use explicit peer correction — showing explicit feedback is *differently deployed*, not developmentally unavailable. Metalinguistic/grammar-term feedback presupposes explicit metalinguistic reflection that is **not reliably online before ~5 and still consolidating through 7** (c13), and by grades 4–6 Korean children's L1 metalinguistic awareness demonstrably transfers into L2 (c15). Verdict: **a self-repair-first / prompt-first policy is only safe above a proficiency floor, and below ~age 7 grammar-term feedback is structurally premature.**

**(b) Task shape.** Hard cognitive floor at **~age 7** for genuinely peer/partner-coordinated tasks: info-gap/opinion-gap/jigsaw are "too demanding for children younger than 7" (c17), full perspective-tracking is still developing through adolescence and is non-adult even at 13 (c19), and the collaborative-capacity zone across **8–10 is non-monotonic and turbulent** (c20) — with a qualitative reactive-repair → proactive-prevention shift landing at the **9/10 hinge** (c21). Below 7, replace info-gap with **input-based "listen-and-do"/TPR comprehension tasks** (c42) and scripted dialogic-reading routines (c49), and have the AI occupy a co-actor/scaffold role before any peer-style task (c43). Children 8–13 *can* sustain negotiation-for-meaning (c24, c25), but 1:1 dyadic > group format (c25).

**(c) Modality/interface.** The sharpest single boundary in the whole range is **ASR reliability at ~6-7**. Child ASR word-error-rate is ~7-fold worse at the youngest end (up to 35% at 4–6 vs ~5% adult), stabilizing ~10 and reaching near-adult only ~12–13 (c27); kindergarten (~5-6) ASR is "dramatically worse" than 1st grade (c32). Reliability is also strongly **context-conditioned, not age-indexed alone**: acoustic environment (c28, c31) and task format (scripted-read vs spontaneous is ~7–8× WER, c30) move error as much as age. And a distinct false-negative failure mode: off-the-shelf ASR's internal language model **silently erases 44–57% of real learner errors** before the transcript exists; even a bespoke fine-tuned model still erases ~38% (c29). Post-misrecognition, children hyperarticulate/raise pitch (c34), potentially degrading the retry.

**(d) Session structure/length.** Under-evidenced but directionally clear. Classroom sustained attention for ~6-7-year-olds ran to only **7 min** (c50), well below the ~18-min assumption — but in a structured/engaging 1:1 setting children as young as 3.5 sustained ~15 min without decline (c50, Ruff & Lawson), so the ceiling is condition-driven, not a hard developmental cap. For the 4-6 band, session design must be play/story-shaped and short; repetition/routine over novelty is a productive lever at the top of the range (c45, age 10, low-strength).

**(e) Assessment framework.** ACTFL-descended proficiency framing **holds down to ~age 4 IF administration is entirely oral and interlocutor-mediated** (c55 SOPA/ELLOPA PK-8). But the WTC/anxiety self-report affect model is **structurally inapplicable at 4-6**: the field replaces it with caregiver-reported behavioral "communicative participation" measured by a *different informant and construct* (c51). A child-adapted anxiety scale is validated only **down to age 7** (c56), leaving 4-6 with no self-report affect instrument. Large-scale assessment systems structurally **remove text-mediated domains below ~6** (c54, WIDA K = Listening+Speaking only, explicitly because of pre-literacy).

**Where age is the wrong frame.** Feedback type (proficiency + L1-metalinguistic-onset gate), task viability (perspective-taking + proficiency gate), and ASR policy (acoustic-context + task-format gate) all cut across chronological age. The one dimension that IS a genuine developmental gate is **literacy**, and it clusters the youngest boundary tightly at ~6-7.

**Below which boundary a structurally DIFFERENT engine is required.** The **~6-7 / pre-literacy line** (not the hypothesized 6/7 exactly, but close and cognitively real per c13's literacy-conditional inflection). Below it: no forced output, input-based comprehension tasks not info-gap, non-metalinguistic feedback, AI-as-co-actor, caregiver-mediated assessment, and a fundamentally different ASR-confidence posture. Between ~7 and ~13, parameter modulation (feedback direction by proficiency, task complexity below secondary baseline, ASR-gating by acoustic context) suffices — **the 7-9/10-13 internal split is soft**, better described as a graded 8–10 transition zone than a hard line.

---

## Confirmed findings

### Maturational capacity (boundary conditions)

**YL1.** In ~669,498 English speakers, ability to reach native-like grammar was preserved essentially undiminished until **~age 17.4**, then declined; held for easy and hard syntax. `7-9,10-13` · mixed · decline onset 17.4, flat before. **Engine:** no grammar-capacity cliff in 4–13 → age bands cannot rest on capacity decline. *Hartshorne, Tenenbaum & Pinker (2018), Cognition. Verifier dropped the 4-6 tag: the dataset excluded respondents under current age 7, so 4-6 is extrapolation, not coverage.*

**YL2.** Piecewise reanalysis of two immigrant ultimate-attainment datasets (Russian→English n=76; →Hebrew n=62) found **no consistent breakpoint** — optimal cutoff ~16 in one, ~6 in the other; roughly linear decline in both. `4-6,7-9,10-13` · naturalistic-bilingual. **Engine:** no single age cutoff replicates → adopt boundaries on pedagogical/practical grounds, not a discovered capacity discontinuity. *Vanhove (2013), PLOS ONE (reanalysis of DeKeyser et al. 2010).*

### Input regime dominates age of onset

**YL3.** Meta-analysis (46 samples): age-of-onset advantage **negligible in foreign-language/low-input contexts** (d=.09, k=6; r=.02, k=4) but **medium-large in second-language/naturalistic contexts** (d=.68, k=20; r=−.55, k=16). `7-9,10-13` · mixed. **Engine:** input-intensity regime gates age policy at least as strongly as chronological age. *Qureshi (2016), System.*

**YL4.** Barcelona Age Factor (instructed EFL, N≈2000, onset 8/11/14/18+, tested at 200/416/726 h): **older starters outperformed the age-8 group at every matched-hour checkpoint**; age-8 caught up only on oral reception/phonetic discrimination; largest gaps on cloze/explicit-grammar, smallest on listening. Early starters never surpassed late starters at matched hours. `7-9,10-13` · instructed-EFL. **Engine:** in low-input FL, older-learns-faster; catch-up is skill-specific → no uniform age cutoff across skill types. *Muñoz ed. (2006).*

**YL5.** Across Muñoz's BAF synthesis, an early-start long-term advantage appears **only under immersion-level input**; under ~3×50min/week school FL older starters learn faster per hour. The 2014 companion (N=160 adults, mean start age 7.67, ~2,988 instructed h) found current-contact and hours-abroad outweighed starting age as predictors of oral performance. `4-6,7-9,10-13` · instructed-EFL. **Engine:** most explicit input-intensity threshold separating younger-is-better from older-learns-faster. *Muñoz (2014), Applied Linguistics 35(4). One verifier flagged the "companion analysis" as a mis-split of the same paper (real N=160, mean testing age 22.76); treat the input-threshold thesis as solid, the second-dataset framing as loose.*

**YL6.** Canadian French immersion: early total immersion > one-year late immersion long-term, but **two-year late immersion closes most of the gap**; immersion students reach L1-English parity within 1–2 years (no L1 cost). `4-6,10-13` · immersion. **Engine:** within a high-input regime, cumulative intensity — not age-of-entry 5 vs 12-13 — predicts outcome → for semi-immersion kindergarten, sustained weekly hours may matter more than exact entry age within 4-7. *Genesee (verifiers correct year to 1981, not 1989); the English-parity clause draws on the wider immersion-literacy literature, not this single paper.*

### The field's own age-band boundaries

**YL8.** Standard YL-assessment reference (Hasselgreen & Caudwell) proposes bands **younger 5/6–8/9, older 8/9–12/13, teens 12/13–17**, from developmental capability; Cambridge YLE independently floors at ~age 7 (Starters/Movers/Flyers), no tier below. `4-6,7-9,10-13` · instructed-EFL/ESL. **Engine:** the field's own boundaries sit at **8/9 and 12/13** — a full ~2 years later than a proposed 6/7 floor, and cutting through a proposed 7-9/10-13 split. Directly attacks the working hypothesis. *Hasselgreen & Caudwell (2016), British Council monograph; Cambridge YLE guidance.*

### Corrective feedback — IMMERSION populations (do not export to low-input EFL)

**YL10.** Lyster & Ranta corpus (18.3 h, 4 French immersion classes, grades 4–6, ~9–12): recasts most frequent (55%) but **least likely to yield learner repair**; the other five move types (elicitation 14%, clarification 11%, metalinguistic, explicit correction, repetition) elicited far more repair. `7-9,10-13` · **immersion**. **Engine:** the literal source of "prompts beat recasts" — CHILD data, but immersion (15–25 h/week), structurally like semi-immersion kindergarten, NOT the 1–5 h/week academy. Do not license prompt-first design for low-input EFL children from this. *Lyster & Ranta (1997), SSLA.*

**YL11.** NZ primary ESOL (6 classes, 8.1 h): teachers strongly preferred recasts + explicit correction, near-absent prompts; phonological errors → high repair regardless of type, grammatical errors → mostly recasts, mostly no repair. `7-9,10-13` · naturalistic-ESL (immersion-adjacent). **Engine:** ecological-validity gap — real child-facing teachers rarely use prompts; grammar recasts mostly fail → prompt-first design has thin real-classroom precedent. *Choi & Li (2012), RELC Journal.*

### Corrective feedback — LOW-INPUT EFL (the academy analog; direction inverts)

**YL12.** Young EFL institute learners (mean 10.32, ~2y prior, Iran, n=37, 19 sessions): **recast group gained on grammar uptake (t=−3.967, p<.01) while explicit-correction group did not**; between-group favored recasts (t=2.180, p<.05). Recast WTC rose (112.87→122.27), explicit fell; recast WTC > explicit (t=2.090, p<.05). `10-13` · instructed-EFL. **Engine:** **INVERTS** prompts/explicit>recasts for the exact academy learner type — dial toward recast-and-flow on accuracy AND affect grounds. *Ghahari & Piruznejad (verifiers correct year to 2016; small n; age tag narrowed toward 10-13 as only mean reported).*

**YL26.** 8 pairs Spanish EFL children (7–8), very low proficiency: negotiated meaning far less than older/higher-proficiency populations but used varied strategies; resorted to L1 occasionally and **used explicit peer correction quite often**. `7-9` · instructed-EFL. **Engine:** explicit correction is not cognitively unavailable at 7-8, just differently deployed; negotiation volume scales down sharply at very low proficiency regardless of age. *Lázaro-Ibarrola & Azpilicueta (2015), IJES.*

### Metalinguistic development & transfer

**YL13.** 160 Italian L1 children (5–8), six metalinguistic tasks: all improved with age (p<.001), single factor 66% variance (r=.71 with age); transition from implicit/epilinguistic before ~5 to explicit metalinguistic reflection consolidating 5–7, **steeper 5-6→6-7 (attributed to literacy-instruction onset, not maturation alone)**. `4-6,7-9` · L1. **Engine:** explicit metalinguistic reflection (presupposed by self-repair-first elicitation and grammar-term feedback) is unreliable before ~5, still consolidating through 7 → partially confirms a 4-6/7-9 inflection, but gradual and **literacy-conditional, not a hard 6/7 cutoff**. *Cer, PMC9025780 (2022). Transfer the literacy-onset mechanism, not the Italian age numbers, to Hangul timing.*

**YL15.** 287 Korean students grades 4–6 (~9–12): Korean L1 phonological + morphological (not orthographic) awareness significantly predicted English spelling after controlling English vocabulary. `10-13` · instructed-EFL. **Engine:** by grades 4–6 Korean children's L1 metalinguistic awareness is actively transferring into L2 → evidence FOR metalinguistic-based feedback at 10-13 for this exact population, though shown for spelling, not oral self-repair. *Yeon (2017), Dyslexia.*

### Korean low-input baseline

**YL16.** Korean public-school EFL panel (GEPS, N=3,530, grades 4–9): formal instruction accumulates only ~**730 h over 10 years (~1.4 h/week)** — genuinely low-input; the grade-4 (~age 10) achievement gap **persisted/did not converge** through grade 9, higher-achievers accelerating from grade 6. `10-13` (extends to ~15) · instructed-EFL. **Engine:** quantifies the academy/public-school weekly reality; early gaps at ~10 do not self-correct → engine should not assume low-proficiency 10-13 starters converge unaided. *Ryu & Lee (2024), English Teaching 79(1). Verifiers split on "widened" vs "persisted" (source says persisted); the 730h figure is a background citation to Lee 2003/2008, not derived from this panel — use as baseline, not as this study's own measurement.*

### Task shape — the age-7 floor and the 9/10 hinge

**YL17.** Partner-perspective-coordination tasks (info-gap/jigsaw core) are "**too demanding for children younger than 7**"; below 7 children treat the activity as individual, not joint. `4-6,7-9` · instructed-EFL. **Engine:** hard cognitive floor on info-gap/opinion-gap/decision-making task families below ~7 → split 4-6 out of the standard task set. *Kos review (2024) citing Pinter (2005) + Leman & Oldham (2005); corroborating study's joint-coordination shift shown at 9, so the floor may sit inside 7-9.*

**YL19.** Eye-tracking director task (info-gap paradigm): children (9–13) and adolescents (14–17.9) made significantly more perspective-tracking errors than adults (19–29) — full ToM referential communication still developing through adolescence. `10-13` · other. **Engine:** even at the top of 10-13, real-time perspective-tracking is non-adult → keep opinion-gap/decision-task complexity below the secondary (13+) baseline. *Symeonidou & Dumontheil (2016), JECP.*

**YL20.** Narrative synthesis of child-TBLT (Basque/Spanish + multi-country EFL, ~8–12): **non-monotonic collaboration across 8–10** — collaborative at 8-9, non-collaborative at 9-10 (hypothesized peer-pressure), collaborative again 11-12; 10–12 more consistently strong (moderate verbal capacity, self-reflection, metalinguistic awareness). `7-9,10-13` · instructed-EFL. **Engine:** ATTACKS a clean 7-9/10-13 line — treat **8–10 as a high-variance zone** (more scaffolding fallback), not a settled band. *Kos review (2024). Core age-pattern data is Butler & Zeng (Chinese EFL); peer-pressure hypothesis is Basque.*

**YL21.** 80 Spanish EFL children (8-9 vs 10-11), collaborative task: younger children negotiated mainly to **repair** breakdowns after they occurred; older children showed greater concern for interlocutor needs, shifting toward **preventing** them. `7-9,10-13` · instructed-EFL. **Engine:** qualitative reactive→proactive negotiation shift lands across the **9/10 hinge** → meaningful pedagogical inflection for interaction-design maturity. *Hidalgo (2019), IRAL. Tested ages 8-9/10-11; don't extrapolate above ~11.*

### Negotiation-for-meaning is available to children 8–13

**YL24.** 96 age/gender-matched child dyads (8–13), ESL: primary-school L2 learners successfully negotiated meaning with varied strategies; differed from adults not categorically but in proportional strategy use. `7-9,10-13` · immersion/ESL. **Engine:** children as young as 8 CAN sustain negotiation-for-meaning enough to benefit → licenses interactive (not only recast-and-flow) design 7-13, at least in naturalistic-exposure contexts. *Oliver (1998), MLJ. Dyads were mixed NS-NNS/NNS-NNS/NS-NS, not all NS-NNS.*

**YL25.** 20 ESL classrooms + 32 dyads (children 6–12): age AND interactional context (whole-class vs pairwork) significantly affected feedback/negotiation; **dyadic/pairwork elicited more negotiation than classroom**. `7-9,10-13` · naturalistic-ESL. **Engine:** 1:1 dyadic format (analogous to the tutor) is well-suited to elicit negotiation from children 6–12, more than group/classroom. *Oliver (2000), Language Learning 50. Child dyads were 8–12; classroom sample 6–12.*

### ASR reliability — the operational modality boundary

**YL27.** Child ASR WER is steeply age-graded: adult ~5%, all-children 11–18%, ages 6–10 15–21%, **kindergarten (4-6) up to 35%** (~30pp gap), stabilizing ~10, near-adult only ~12–13. `4-6,7-9,10-13` · mixed. **Engine:** single most decision-relevant ASR-gating finding — ~7-fold miscalibration across 4–13 → materially different ASR-confidence policy at minimum between 4-6 and 10-13. *The Learning Agency synthesis (2024) of Shivakumar 2020, Kathania 2022, Johnson 2022.*

**YL28.** Children ~12–15: WER **78% in real classroom acoustics vs 54% in quiet lab** (~24pp from environment alone). `10-13` · mixed. **Engine:** acoustic conditions degrade ASR as much as the age-developmental component → gating cannot condition on age alone. *Southwell et al. (2022), EDM. The 78/54 figures are cited from Pugh et al. 2021 within the paper (age 12-15), not this paper's own 5th-8th-grade dataset.*

**YL29.** Off-the-shelf ASR (Whisper Large/-v3, Wav2Vec2 XLSR/Base) silently "corrects" real young-EFL errors: **error-preservation only 0.44–0.57 for pretrained models (44–57% of true errors erased)**; a bespoke CTC model fine-tuned on 85 h of these learners (Swiss, grades 4–6, ~9–14) still erases 38%. `7-9,10-13` · instructed-EFL. **Engine:** a false-NEGATIVE failure mode confidence-gating alone doesn't name — the pipeline manufactures "no error" transcripts for coachable turns; no feedback strategy can act on an erased error → a young-learner engine likely needs a non-LM-smoothed (CTC) path or an explicit assumption that a large fraction of true errors are invisible. *Error-preserving ASR, arXiv 2406.03235 (2024). Verifiers corrected the pretrained range to 0.44–0.57 (0.61 was a chrF misattribution).*

**YL30.** Non-native children (Telugu L1, India, 7–12): fine-tuned ASR hit **2.01% WER on scripted-read vs 15.51% on spontaneous** (~7–8×). `7-9,10-13` · instructed-EFL. **Engine:** ASR reliability is task-format-dependent, not only age/population — open-ended conversation sits at the worst end → scripted/repeat-after sub-tasks are a pure ASR-reliability lever at younger/lower-proficiency bands. *Radha & Bansal (2022), PMC9601443.*

**YL31.** Fine-tuned Whisper large-v2: **9.4% WER on clean single-speaker native-English child speech (grades 3–5) vs 54.0% noisy multi-speaker classroom / 38.7% small-group** (~5–6×). `7-9,10-13` · L1. **Engine:** the reliability floor is context-conditioned, not a single age number; a 1:1 clean-mic tutor is near the favorable end (gating tractable) — but native-English data likely OVERSTATES reliability for Korean EFL. *Southwell et al. (2024), ICASSP.*

**YL32.** ASR for kindergarten (~5-6) native-English children is "**dramatically worse**" than 1st grade (~6-7), from higher within-age articulatory variability; kindergarten-trained models underperform 1st-grade-trained-then-adapted models. `4-6,7-9` · L1. **Engine:** ASR reliability drops sharply below ~6-7 independent of any language factor → treat 4-6 as structurally different on the confidence-gating axis. *Yeung & Alwan (2018), Interspeech. Directional; no exact WER; 1st-grade cohort is a boundary case ~6-7.*

**YL34.** Children (7–12, mean 9.55, n=49) produced higher pitch/longer duration to a smart speaker than a human, more than adults (device pitch effect 0.08, 100% posterior >0); after a misrecognition they **raised pitch further** (interaction 0.03, 99% >0), attributed to expectation of being misunderstood. `7-9,10-13` · L1. **Engine:** a misrecognition measurably changes the child's next acoustic signal (higher/hyperarticulated), which could further degrade the retry → child-specific retry/backoff, not identical re-prompting. *Cohn et al. (2024), PMC11227501. The child-specific effect is cleanest on pitch; children's device duration increase was actually smaller than adults'.*

### Anthropomorphism, trust, parasocial risk

**YL35.** Selective-trust: **3-year-olds trusted an inaccurate robot LESS than an inaccurate human** (gave the human benefit of the doubt); by ~5 children weighted demonstrated competence over animacy, distrusting both comparably; no age difference when both were reliable. `4-6` · L1. **Engine:** complicates "youngest = most AI-over-trusting" — a protective human-default bias exists at 3; competence-over-animacy weighting (willingness to trust a confident AI) strengthens from ~5 → over-trust guardrails may need to increase 4-6→7-9, not decrease. *Li & Yow (2024), Child Development. Sample was 3–5; "and older" is extrapolation beyond age 5.*

**YL36.** 5-6-year-olds **preferred to ASK a smart speaker over a human but did not TRUST its answers more** — preference/engagement and epistemic trust dissociated. `4-6` · L1. **Engine:** a child's engagement with the tutor at 4-6 is not a proxy for elevated epistemic trust/over-reliance. *Wojcik et al. (2021), Cognitive Development.*

**YL37.** Parent-report survey (n=58–70 families, ages 3–10, mean 5.54): three parasocial dimensions (attachment, personification, social realism); **younger children significantly more likely to personify the agent and believe its social/emotional realism**. `4-6,7-9` · L1. **Engine:** parasocial-attachment risk highest and age-graded at 4-6 (declining, not absent, by 7-9) → weight guardian-visibility/co-use design toward the youngest band. *Hoffman, Owen & Calvert (2021), HBE. Parent-report; domain-general home use.*

**YL38.** Primary-school children (6–11): most **overestimated conversational-assistant intelligence** and were uncertain about its feelings (inferring "happy" when it sings, "sulking" when silent), with emotion-attribution more pronounced in younger children. `7-9,10-13` · L1. **Engine:** anthropomorphic misconception is not confined to 4-6 — it persists through 11 → over-trust risk is a gradient across 4–13, not a clean 4-6/7-9 step. *Andries & Robertson (2023), arXiv 2305.05597. Actual range 6–11.*

### Korean-specific & AI-scaffolding evidence

**YL39.** Design-research study, Korean public elementary (curriculum begins grade 3, ~9–12): voice AI-chatbot speaking activities positively influenced motivation/attitudes, but the derived design principles **explicitly required teacher-provided scaffolding "tailored to learners' levels and characteristics"** — unmediated learner-chatbot interaction was not treated as sufficient. `10-13` · instructed-EFL. **Engine:** teacher-mediated scaffolding is load-bearing, not optional, even at 10-12 for this exact population. *Han & Lee (2024), Humanities & Social Sciences Communications. One verifier flags the motivation claim as drawn from this DDR paper's literature review, not its own learner data — treat the scaffolding requirement as the firm result.*

**YL41.** 148 Beijing kindergarteners (mean 70 months, ~5.8, L1 Chinese): chatbot dialogic reading produced comprehension/word-learning gains **comparable to a human partner**, but benefit was **moderated by baseline language proficiency, not age or reading ability** (higher-skill children benefited more). `4-6` · L1. **Engine:** the 4-6 band is not homogeneous w.r.t. AI-scaffold benefit — proficiency, not age-in-months, determined help → any 4-6 policy may need a proficiency-conditioned sub-branch. *Cheng et al. (2024), JECP. L1 Chinese, not L2.*

### Task families viable for the youngest band (no forced output)

**YL42.** Input-based "listen-and-do" tasks (no production required), 15 absolute-beginner 6-year-old Japanese EFL learners, 9 reps over 5 weeks: measurable receptive+productive vocabulary gains (24 nouns+12 adj) and incidental plural-*s*. `4-6` · instructed-EFL. **Engine:** the concrete task family that replaces info-gap for 4-6 — TPR-style comprehension tasks; task-target alignment preserved without production, enforced via the child's action/pointing response. *Shintani (2012), LTR. Naturalistic negotiation emerged despite zero production requirement.*

**YL43.** With beginners ~age 6, tasks should be executed **jointly with the teacher first, then peer-only** — not genuinely peer-based info-gap from the outset. `4-6` · instructed-EFL. **Engine:** for 4-6 the AI itself may need the co-actor/scaffold role inside the task before any peer-style negotiation — a session-design implication distinct from a single-scene format built for older learners. *Shintani (2014) via Kos review. Single research program, non-replicated.*

**YL49.** Cluster-RCT, ~464 dual-language-learner children (3–5), 123 Norwegian preschools: a **structured adult-scripted shared-book-reading** intervention (target vocabulary via planned prompts) produced significant L2 gains, **d=0.25–0.66**. `4-6` · naturalistic-bilingual. **Engine:** a scripted story routine with adult-directed prompts IS a designed constraint making target vocabulary necessary — evidence FOR a play/story-shaped analogue of **task-target alignment at 4-6, without production or reading**, not evidence to abandon alignment for input-flooding. *Grøver et al. (2020), Child Development. DLLs with ambient community exposure — dose differs from a 1–5 h/week academy.*

### Session length & attention

**YL50.** One Indonesian grade-1 class (~6-7): longest sustained on-task attention **7 min**, below the ~18-min assumption. Ruff & Lawson free-play longitudinal: focused attention increased with age 1→~4.5; by ages 2 and 3.5 no within-session decline over 15 min; older children sustained focus more on constructive/problem-solving activity. `4-6,7-9` · other. **Engine:** real classroom sustained attention can run under half the assumed minimum, but a structured/engaging 1:1 setting supports ~15 min without decline from ~3.5 → the 7-min ceiling reflects classroom conditions, not a hard cap on 1:1 conversational format. *Asprilia (2020) + Ruff & Lawson (1990). Verifiers correct the Ruff range to ages 1–4.5, not "to 6y2m."*

**YL45.** Pinter's task-repetition work with 10-year-old Hungarian EFL learners: across repeated attempts of the SAME communication task, increased pace, more total words, more accuracy, more confidence, reduced L1 use. `10-13` · instructed-EFL. **Engine:** supports repetition/routine over novelty as a session-design lever at the top of the range — recycling the same scenario can drive within-child gains. *Pinter (2005/2007). LOW strength; verifiers note the replication (Sample & Michel) found fluency-gain significant but accuracy-gain NOT — treat effect direction as suggestive; tasks used fresh content each rep, not literal identical scenes.*

### Low-input dosage & engagement (academy-comparable)

**YL44.** 16-week RCT, 148 Japanese EFL children 7-8, home app ~14 min/day: gains vs controls on app-test **d=1.11** and standardized Eiken Junior **d=0.56**; **activities/levels completed predicted gains better than raw time-on-task**. `7-9` · instructed-EFL. **Engine:** measurable L2 gains achievable at low weekly input (~1.7 h/week, academy-comparable) at 7-9 PROVIDED engagement/completion (not minutes logged) is high. *Age of Learning / Cambridge SSLA (2023). App is non-conversational — extrapolation to conversational AI is partial.*

### Assessment & affect constructs at the youngest band

**YL51.** The FOCUS© (validated caregiver-report, ages 3–6) deliberately measures **"communicative participation"** (joining conversation/play/social exchange) rather than self-report WTC/anxiety; correlates with Vineland-II Communication (r=.53) and Socialization (r=.67), both p<.001. `4-6` · other. **Engine:** at 4-6 the field replaces self-report WTC/anxiety with caregiver-reported behavioral participation — a **WTC/anxiety affect model is structurally inapplicable at 4-6**, measured by a different informant and construct entirely. *Cunningham et al. (2013), PMC3736218. Clinical population; extrapolation to healthy L2 learners reasonable but unverified.*

**YL52.** 28 preschoolers (4.0–5.83, 10 shy) learning vocabulary from a NAO robot: shy children showed fewer positive affective reactions and lower immediate-test scores (p=.06), but **the gap disappeared at delayed post-test**; shyness positively predicted learning gains once receptive language was controlled (B=0.005, p=.04). `4-6` · other. **Engine:** shyness suppresses observable affect/turn-taking with an agent but did NOT durably suppress learning — an AI voice tutor may be a **lower-anxiety modality** for shy 4-6 children, opposite to assuming AI speaking practice is riskier for them. *Frontiers Robotics & AI (2021). Native-language novel-word paradigm, not L2; small shy n=10.*

**YL56.** The Children's Foreign Language Anxiety Scale (CFLAS, built because the adult FLCAS was developmentally inappropriate) was validated on **n=470 Turkish EFL learners ages 7–12**, Cronbach's α=.85 overall (subscales .84/.85/.86). `7-9,10-13` (to ~12) · instructed-EFL. **Engine:** a child-adapted anxiety construct IS validated **down to age 7 — but the floor is 7**, leaving 4-6 without an adapted-instrument evidence base. *Aydın et al. (2017), JLLS. Verifiers correct n to 470 (not 494) and overall α to .85; range 7–12, not 13.*

### Assessment frameworks (ACTFL, WIDA, oral-only)

**YL54.** The WIDA Screener for Kindergarten administers **only Listening and Speaking** (omitting Reading/Writing) for most kindergarten-entry students, because most have not yet had formal literacy instruction. `4-6` · mixed. **Engine:** a large operating US proficiency system structurally REMOVES text-mediated domains at the youngest band → treat literacy-dependence as a hard gate, not a gradient, at 4-6. *WIDA/CDE Quick Guide. One verifier notes the causal "because pre-literacy" rationale is stated in WIDA's broader materials rather than this specific page.*

**YL55.** The SOPA/ELLOPA family (merged PK-8) is a paired oral interview on an ACTFL-derived scale with published high inter-rater reliability across grades/languages; SOPA levels correlated strongly with FLOSEM (self-assessment correlation comparatively low). `4-6,7-9,10-13` · mixed. **Engine:** an ACTFL-descended proficiency scale has validated reach down to ~age 4 **when administration is entirely oral, interlocutor-mediated, no text** → the ACTFL construct can hold at 4-6 if the engine's turn-level interaction is oral and interlocutor-mediated. *CAL SOPA validation. Verifiers flag the 2002 validation sample as grades 2–6 and rate reliability "moderate"; the PK-8 oral-only reach draws on the current merged-instrument scope + this validation together.*

### Gamification & motivation

**YL53.** Meta-analysis (128 experiments): tangible/expected rewards significantly undermine free-choice intrinsic motivation (engagement-contingent **d=−0.40**, completion −0.36, performance −0.28); tangible rewards were **MORE detrimental for children than college students**, and verbal/positive-feedback rewards **LESS enhancing for children**. `4-6,7-9,10-13` · other. **Engine:** age moderates toward greater risk — points/badges/prizes crowd out intrinsic motivation more in children, and praise is a weaker substitute → gamification does not transfer uniformly across ages. *Deci, Koestner & Ryan (1999). Children-vs-college contrast is coarse; within-4-13 gradient untested.*

**YL59.** Meta-analysis (15 Asian-school quasi-experiments, n=1,093, elementary→tertiary, 10/15 English-subject): gamification significantly and positively affected achievement overall, and **school level was NOT a significant moderator**. `10-13` (also 7-9) · instructed-EFL. **Engine:** no evidence gamification's achievement benefit differs by school level ~10 and up — but only 3/15 studies elementary, none tested oral/speaking or ages below ~7-8, so read as "holds ~10+," not evidence for 4-9. *Diaz & Estoque-Loñez (2024), IJEMST. Verifier notes an elementary study reached grade 2 (~7-8).*

### Manipulative-design harms (documented, age-specific)

**YL58.** Content analysis of 133 apps used by 160 children (3–5): **98.8% encountered ≥1 manipulative "dark pattern"** (navigation constraints 45.9%, parasocial/nagging pressure 24.8%, time-pressure 17.3%, deceptive ads 31.6%), yet an educational-brand comparator (PBS KIDS) showed **zero** manipulative features besides autoplay. `4-6` · other. **Engine:** the clearest quantified "documented harms" for 4-6 — manipulative engagement mechanics (streak/guilt/social-pressure, analogous to "characters that get sad") are near-universal in this age group's ecosystem, but near-zero manipulative design is achievable → it is a design choice, not an inherent cost of engaging young children. *Radesky et al. (2022), JAMA Pediatrics. Sample 3–5, mean 4.0; not language-specific but directly transferable to any character/reward mechanic.*

### Song-based instruction (evidence-quality caution)

**YL48.** Systematic review of 60 song-based L2/FL intervention studies (preschool→secondary, 23 countries): **most made positive causal claims, but a majority were not methodologically designed to support them** (only 3/60 "strong," 14 "moderate," 43 limited). `4-6,7-9,10-13` · mixed. **Engine:** songs/chants are a theory-favored-but-not-rigorously-confirmed lever — do not elevate to confirmed-lever status; the related large-effect song meta-analysis (killed as conflated, see below) does not license it. *Hamilton, Schulz, Chalmers & Murphy (2024), System.*

---

## Refuted or unsupported common beliefs

- **"Start by age 4 or the window closes."** No maturational grammar cliff exists in 4–13 (YL1); no age cutoff replicates across datasets (YL2); early-start long-term advantage requires immersion-level input, and under low-input FL older starters learn faster per hour (YL3–YL5). For the low-input academy segment, earlier is not automatically better.
- **"Prompts/self-repair-first feedback is universally superior for children."** True only in immersion child data (YL10–YL11); in low-input EFL it INVERTS — recasts beat explicit correction on accuracy and WTC (YL12). *Killed:* c40 (agent-vs-human dialogic RCT) had a fabricated speech-quality comparison; c14 (naturalistic recast "60% before 2;6") mis-stated age range (actually 2–4) and inflated the rate (~48%, not 60%, and declining with age).
- **"Clean 4-6/7-9/10-13 age bands map developmental capability."** The field's own boundaries are 8/9 and 12/13 (YL8); collaboration across 8–10 is non-monotonic (YL20). *Killed:* c18 mislocated the perspective-taking jump at age 7 when the source puts the significant jump at 7→8.
- **"Info-gap/opinion-gap tasks work down to preschool if simplified."** Hard floor at ~7 (YL17); perspective-tracking non-adult even at 13 (YL19). Info-gap task viability is a cognitive gate, not a difficulty dial.
- **"CLIL/immersion negotiation findings transfer to low-input EFL."** *Killed:* c22, c23 conflated distinct García Mayo studies, fabricated findings (motivation, collaborative patterns, attention-to-form never measured) and inverted the setting effect (mainstream EFL actually negotiated MORE than CLIL in the real data).
- **"Age of onset costs little in immersion except a bit of listening."** *Killed:* c07 — the Pfenninger CLIL study measured only oral/written production; the cited "age-5 listening-comprehension advantage" does not exist in the source.
- **"WTC/anxiety self-report is a usable affect signal for young children."** Structurally inapplicable at 4-6 (YL51); adapted anxiety scale floors at 7 (YL56). *Killed:* c57 mis-cited an adult (mean age 27) validation as a Korean grade-5-6 study.
- **"Songs produce a reliable large vocabulary effect across ages."** The rigorous review says most song-study causal claims are under-powered (YL48). *Killed:* c47 conflated a real 28-study meta-analysis with an unrelated adult (18–20) dosing study, and the meta-analysis's own moderator favored adults over children.
- **"TPR has a strong, significant vocabulary effect for young learners."** *Killed:* c46 misread a non-significant/heterogeneity interval as spanning zero AND mis-tagged an adult-heavy sample as 4-9; the pooled effect is actually significant but driven by teen/adult studies.
- **"Voice assistants understand young children's speech most of the time / three-assistant robustness."** *Killed:* c33 overstated a single Amazon-Echo study as "three commercial voice assistants." The real, confirmed ASR picture is far worse (YL27–YL32).
- **"Story-retell scoring reliability + kindergarten narrative→later-reading prediction come from one validated instrument."** *Killed:* c60 spliced an online-task validity study with an unrelated predictive-validity study and extended it into a 7-9 band the source never studied.
- **"The GSE Young Learners ceiling is capped because higher skills are outside under-15 cognitive reach."** *Killed:* c09 — that quoted rationale is fabricated; the cited document explicitly declines to ground its ceiling in cognitive age and calls the age-cognition link under-researched.

---

## Evidence gaps

- **The 4-6 band is under-evidenced for the exact product context (low-input EFL, Korean).** Nearly all confirmed 4-6 evidence is L1 (YL13, YL35–YL37), naturalistic-bilingual/DLL with ambient exposure (YL49), or clinical (YL51), or single small instructed-EFL studies (YL42, YL43). No confirmed study covers Korean pre-literate children in ~1–5 h/week English at the conversational-AI modality. Treat 4-6 low-input-EFL design as **inference from adjacent populations, not direct evidence.**
- **The Korean-specific conversational-AI evidence is thin:** one design-research paper at 10-12 (YL39) and one L1-Chinese kindergarten dialogic-reading RCT (YL41). No confirmed Korean-EFL speaking-practice efficacy study across any band.
- **Delayed post-test / durability data is sparse.** Only YL44 (app, 7-8, Eiken Junior d=0.56) and YL52 (shy-child gap closes at delayed test) give retention evidence within the confirmed set.
- **Voice-modality ASR for Korean-accented child English specifically is absent** — YL27–YL32 span native-English, Telugu-L1, Swiss-EFL, but not Korean L1. WEPR/error-preservation for Korean child English is unmeasured.
- **The 8–10 transition zone is described qualitatively (YL20, YL21) but not quantified** for AI-tutor task design.
- **Session-length evidence is weak** (YL50 rests on one single-class observation plus a 1990 free-play study, neither L2 nor AI).
- **Killed claims that may be real if re-sourced** (flag honestly, do not silently drop): c07 (Pfenninger CLIL — real study, listening finding fabricated), c22/c23/c40/c46/c47/c57/c60 (real underlying studies, mis-attributed or overstated). If the product needs these findings, they require fresh, correctly-attributed sourcing before use. **No claims sit in the UNVERIFIED bucket — all were adjudicated.**

---

## Open questions our telemetry could answer

1. **Where does the ASR-reliability elbow actually fall for Korean child English by age?** Per-turn ASR confidence + human-verified error-preservation, bucketed by age, would locate the 4-6/7-9 modality boundary for our real population (tests YL27/YL29/YL32 in-context).
2. **Does the recasts-vs-prompts inversion (YL12) hold in our low-input EFL learners?** A/B feedback-direction by proficiency band, measured on uptake AND session-continuation/WTC proxies.
3. **What fraction of coachable learner errors never reach our transcript** (the YL29 false-negative rate) on our actual ASR path, by age? This decides whether a CTC/non-smoothed path is needed for young learners.
4. **Real sustained-attention/session-length curves** by age in our 1:1 format (tests whether the YL50 7-min classroom ceiling vs 15-min structured-1:1 result reproduces).
5. **Does completion (not minutes) predict gains** in our data (YL44), and does that hold below age 7?
6. **Post-misrecognition acoustic drift** (YL34) — does a naive identical re-prompt lower the next-turn recognition rate for our young users, justifying child-specific backoff?
7. **Proficiency-conditioned benefit at 4-6** (YL41) — do higher-baseline young learners benefit more from AI scaffolding, requiring a proficiency sub-branch?
8. **Parasocial/over-trust signals** by age (YL35–YL38) — engagement-vs-reliance dissociation in our telemetry, to calibrate guardian-visibility weighting toward the youngest band.

---

## Implications for the engine — per band, and which capsule assumptions break

The seven secondary-level (~13+) capsule assumptions under question, and where each breaks:

| # | Secondary-level assumption | 4-6 | 7-9 | 10-13 |
|---|---|---|---|---|
| A1 | Self-repair-first / prompt-first corrective feedback | **BREAKS** (grammar-term feedback premature; YL13) | **INVERTS** at low proficiency (recasts win; YL12, YL26) | **HOLDS conditionally** (metalinguistic transfer live; YL15) — but inverts at low proficiency (YL12) |
| A2 | Metalinguistic / grammar-term feedback is intelligible | **BREAKS** (reflection not online <5, consolidating to 7; YL13) | **PARTIAL** (consolidating; literacy-conditional) | **HOLDS** (YL15) |
| A3 | Info-gap / opinion-gap / decision task families are viable | **BREAKS** (hard floor ~7; YL17) — replace with input-based/dialogic (YL42, YL49) | **HIGH-VARIANCE** 8–10 (YL20); repair→prevention hinge at 9/10 (YL21) | **HOLDS below secondary complexity** (perspective-tracking non-adult; YL19) |
| A4 | WTC/anxiety self-report affect model | **BREAKS / INAPPLICABLE** (caregiver-reported participation instead; YL51) | **HOLDS from 7** (adapted scale floors at 7; YL56) | **HOLDS** (YL56) |
| A5 | ASR reliable enough for uniform confidence-gating | **BREAKS** (WER up to 35%; dramatically worse; YL27, YL32) — different policy required | **PARTIAL / context-gated** (acoustic + task-format; YL28–YL31) | **HOLDS best** (near-adult ~12-13; YL27) but still LM-erasure risk (YL29) |
| A6 | Single session-length / single-scene format (~10–25 min) | **BREAKS** (short, play/story-shaped; 7-min classroom ceiling; co-actor role; YL43, YL50) | HOLDS, shortened | HOLDS; repetition-over-novelty lever (YL45) |
| A7 | ACTFL-based proficiency assessment framing | **HOLDS only if fully oral/interlocutor-mediated** (YL55); text domains removed (YL54) | HOLDS | HOLDS |

**Per-band engine posture:**

**4-6 (pre-literate) — a structurally DIFFERENT engine, not a parameter set.** Assumptions A1, A2, A3, A4, A5, A6 all break. No forced output; input-based "listen-and-do"/TPR and adult-scripted dialogic-story routines carry task-target alignment via action/pointing responses, not speech (YL42, YL49 — the alignment thesis SURVIVES here in play/story form, DESIGN_LANGUAGE §A holds). Feedback: recast-and-model, no grammar terms. ASR: fundamentally different confidence posture, likely non-metalinguistic and heavily scaffolded; assume a large fraction of errors are invisible. Affect: caregiver-reported participation, not self-report WTC. Assessment: oral-only, interlocutor-mediated. Over-trust/parasocial guardrails weighted heaviest here (YL35, YL37), with the counterintuitive note that shy children may find the AI *lower*-anxiety (YL52). Manipulative-mechanic discipline is a documented-harm requirement (YL58).

**7-9 (emergent-literacy) — mostly parameter modulation, but the feedback DIRECTION is proficiency-gated.** Prompt-first is NOT safe by default at low proficiency (A1 inverts, YL12/YL26); metalinguistic feedback is consolidating, not reliable. Info-gap enters a high-variance zone (YL20) — keep scaffolding fallback, favor 1:1 dyadic negotiation (YL25). ASR is context-gated (YL28–YL31), scripted sub-tasks as a reliability lever (YL30). Affect model becomes available (YL56). Measurable gains at academy-level weekly input if completion is high (YL44).

**10-13 (fluent-literacy) — closest to the secondary engine, with three live caveats.** Metalinguistic feedback transfers (YL15) and gamification-benefit holds (YL59), but (i) perspective-tracking is still non-adult → keep opinion-gap complexity below the 13+ baseline (YL19); (ii) low-proficiency Korean starters do not self-converge (YL16) and the recast-inversion may still apply at low proficiency (YL12); (iii) ASR is best but LM-erasure still hides ~38% of errors even fine-tuned (YL29). Teacher-mediated scaffolding remains load-bearing for this exact Korean population (YL39). Repetition-over-novelty is a usable lever (YL45).

**The internal 7-9/10-13 line is soft** — better modeled as a graded 8–10 transition than a hard cutover. **The 4-6 vs 7+ line is the real structural boundary**, and it is a literacy/ASR/perspective-taking gate landing at ~6-7, not the hypothesized clean 6/7 age line.

**F-finding cross-checks (secondary-level F1–F8 at 4–13):** the task-target alignment thesis (DESIGN_LANGUAGE §A) **holds across all bands** but changes form at 4-6 (scripted story/action constraint replaces info-gap; YL42, YL49). Where secondary findings assumed self-repair elicitation, adult-style negotiation maturity, or self-report affect, those **invert or become inapplicable below ~7** (YL12, YL17, YL19, YL51) — every secondary F-finding predicated on explicit metalinguistic monitoring, peer-perspective coordination, or WTC self-report should be treated as **not established below the ~6-7 literacy/perspective gate** and **proficiency-gated (not age-gated) between 7 and 13.**

---

## Sources

- https://www.sciencedirect.com/science/article/abs/pii/S0010027718300994 (Hartshorne, Tenenbaum & Pinker 2018, Cognition)
- https://pmc.ncbi.nlm.nih.gov/articles/PMC3723803/ (Vanhove 2013, PLOS ONE)
- https://www.sciencedirect.com/science/article/abs/pii/S0346251X16300471 (Qureshi 2016, System)
- https://www.researchgate.net/publication/292251866_The_effects_of_age_on_foreign_language_learning_The_BAF_project (Muñoz ed. 2006, BAF)
- https://academic.oup.com/applij/article-abstract/35/4/463/2887866 (Muñoz 2014, Applied Linguistics)
- https://www.researchgate.net/profile/Fred-Genesee/publication/232600201_A_comparison_of_early_and_late_second_language_learning (Genesee 1981)
- https://www.equinoxpub.com/home/assessing-the-language-of-young-learners/ (Hasselgreen & Caudwell 2016)
- https://eric.ed.gov/?id=EJ539354 (Lyster & Ranta 1997, SSLA)
- https://journals.sagepub.com/doi/abs/10.1177/0033688212463274 (Choi & Li 2012, RELC)
- https://ilt.atu.ac.ir/article_8058.html (Ghahari & Piruznejad 2016, ILT)
- https://pmc.ncbi.nlm.nih.gov/articles/PMC9025780/ (metalinguistic development, 2022)
- https://onlinelibrary.wiley.com/doi/abs/10.1002/dys.1547 (Yeon 2017, Dyslexia)
- https://doi.org/10.15858/engtea.79.1.202403.69 (Ryu & Lee 2024, English Teaching)
- https://tesl-ej.org/wordpress/issues/volume28/ej110/ej110a2/ (Kos 2024, TESL-EJ young-learner collaboration review)
- https://www.sciencedirect.com/science/article/pii/S0022096515002805 (Symeonidou & Dumontheil 2016, JECP)
- https://www.degruyterbrill.com/document/doi/10.1515/iral-2018-0206/html (Hidalgo 2019, IRAL)
- https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1540-4781.1998.tb01215.x (Oliver 1998, MLJ)
- https://onlinelibrary.wiley.com/doi/abs/10.1111/0023-8333.00113 (Oliver 2000, Language Learning)
- https://files.eric.ed.gov/fulltext/EJ1072181.pdf (Lázaro-Ibarrola & Azpilicueta 2015, IJES)
- https://the-learning-agency.com/guides-resources/closing-the-child-speech-recognition-gap-evidence-limitations-and-paths-forward/ (child ASR synthesis 2024)
- https://educationaldatamining.org/edm2022/proceedings/2022.EDM-long-papers.26/index.html (Southwell et al. 2022, EDM)
- https://arxiv.org/abs/2406.03235 (Error-preserving ASR, 2024)
- https://pmc.ncbi.nlm.nih.gov/articles/PMC9601443/ (Radha & Bansal 2022)
- https://www.colorado.edu/research/ai-institute/sites/default/files/attached-files/childasr_icassp24_camera-ready_0.pdf (Southwell et al. 2024, ICASSP)
- https://par.nsf.gov/biblio/10099068-difficulties-automatic-speech-recognition-kindergarten-aged-children (Yeung & Alwan 2018, Interspeech)
- https://pmc.ncbi.nlm.nih.gov/articles/PMC11227501/ (Cohn et al. 2024)
- https://srcd.onlinelibrary.wiley.com/doi/abs/10.1111/cdev.14048 (Li & Yow 2024, Child Development)
- https://www.sciencedirect.com/science/article/abs/pii/S2212868921000933 (Wojcik et al. 2021, Cognitive Development)
- https://onlinelibrary.wiley.com/doi/10.1002/hbe2.271 (Hoffman, Owen & Calvert 2021, HBE)
- https://arxiv.org/abs/2305.05597 (Andries & Robertson 2023)
- https://www.nature.com/articles/s41599-024-02646-w (Han & Lee 2024, HSSC)
- https://pubmed.ncbi.nlm.nih.gov/38184956/ (Cheng et al. 2024, JECP — chatbot dialogic reading)
- https://journals.sagepub.com/doi/abs/10.1177/1362168811431378 (Shintani 2012, LTR)
- https://www.researchgate.net/publication/301916864 (task-repetition CAF, Sample & Michel; cited re: Pinter task repetition)
- https://www.cambridge.org/core/journals/studies-in-second-language-acquisition/article/l2-learning-outcomes-of-a-researchbased-digital-app-for-japanese-children/584348D430CB3F5D148A3379CD795F04 (Cambridge SSLA 2023)
- https://www.sciencedirect.com/science/article/pii/S0346251X24001325 (Hamilton et al. 2024, System — songs review)
- https://onlinelibrary.wiley.com/doi/10.1111/cdev.13348 (Grøver et al. 2020, Child Development)
- https://www.researchgate.net/publication/353923125_First_Grader's_Attention_Span_During_In-Class_Activity (Asprilia 2020 + Ruff & Lawson 1990)
- https://pmc.ncbi.nlm.nih.gov/articles/PMC3736218/ (Cunningham et al. 2013, FOCUS© validation)
- https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2021.676123/full (shy preschoolers + NAO robot, 2021)
- https://www.selfdeterminationtheory.org/SDT/documents/2001_DeciKoestnerRyan.pdf (Deci, Koestner & Ryan 1999 meta-analysis)
- https://www.cde.state.co.us/cde_english/screenerforkindergartenquickguide (WIDA Screener for Kindergarten)
- https://files.eric.ed.gov/fulltext/ED465287.pdf (SOPA validation, CAL 2002)
- https://files.eric.ed.gov/fulltext/EJ1159174.pdf (Aydın et al. 2017, CFLAS)
- https://pmc.ncbi.nlm.nih.gov/articles/PMC9206186/ (Radesky et al. 2022, JAMA Pediatrics — manipulative design)
- https://files.eric.ed.gov/fulltext/EJ1452851.pdf (Diaz & Estoque-Loñez 2024, IJEMST — gamification meta-analysis)
