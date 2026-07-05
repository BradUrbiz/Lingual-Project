# Young-Learner D7 — Engagement-Mechanics Audit

Status: SHIPPED 2026-07-06 (no flag — copy-only; commits a7b9565 impl + 2ff7ef4 docs; ExecPlan `docs/doperpowers/execplans/2026-07-06-pedagogy-yl-engagement-audit.md`)
Evidence: `docs/Pedagogy Research/young-learners/RESEARCH_YL_GROUNDING.md` YL44 / YL53 / YL58 / YL59
Delta analysis: `docs/Pedagogy Research/young-learners/ENGINE_DELTA.md` §2 D7
Roadmap: `docs/Pedagogy Research/young-learners/KOREA_ENTRY_ROADMAP.md` (last open D-series item)

## Purpose

D7 is the product-side (not engine-side) item in the Korea 7-13 backlog: audit every
student-facing engagement mechanic against the Track A rule — **progress/completion framing
yes; streaks, guilt-tripping characters, time-pressure mechanics no** — fix what violates it,
and codify the rule so future work cannot silently reintroduce violations. The evidence:
completion (not minutes logged) predicts gains at academy-level input (YL44); tangible/expected
rewards crowd out intrinsic motivation MORE in children and praise substitutes LESS (YL53);
manipulative mechanics are near-universal in the young-child app ecosystem yet demonstrably
avoidable — a design choice, not a cost (YL58); gamification-for-achievement evidence holds
~10+ only (YL59).

## Audit verdict (2026-07-06, recorded so it is not re-run)

The product is already clean at the *mechanic* level. Verified surfaces and findings:

**Clean (no action):**
- **No live streak/daily-goal mechanic.** No backend streak computation anywhere; the
  student dashboard (`AppLearningPage.tsx`) renders no stats row.
- **No time pressure.** `timeLimitSec` exists only as a hidden backend evidence budget
  (`HIDDEN_ASSIGNMENT_TIME_LIMIT_SEC = 6000`, never rendered); no minigame has a timer or
  countdown; prompt builders contain no urgency language. (D6 already replaced the one
  session-prolonging prompt rule with warm arc-bounded wrap-up.)
- **No guilt-tripping character.** Avatar affect vocabulary is neutral/encouraging/curious/
  corrective/affirming/apologetic — `apologetic` is the tutor apologizing for itself, not
  parasocial pressure on the learner. The YL58 "character gets sad" pattern is absent.
- **No social comparison.** Minigame scores persist per-student only (`saveMinigameAttempt`);
  no leaderboard exists.
- **Already completion-framed:** `GrammarChallenge` ("Challenge Complete") and `ListeningQuiz`
  ("Session Complete") end screens show N/M correct + % accuracy — informational, correct shape.
- **Profile `frequency` field** is a self-declared study-plan fact fed to the legacy free-chat
  prompt, not a streak mechanic.

**Violations / landmines (the work):**
1. **Live copy promises a streak calendar.** `app.progress.comingSoonDesc` (en+ko): "Curriculum
   progress, streak calendar, and learning analytics will appear here" — a public forward
   commitment to a YL53-violating mechanic.
2. **Orphaned reward-mechanic i18n keys.** `app.dashboard.stats.streak` / `.weeklyTime` /
   `.weeklyXP` / `.achievements` exist in en+ko with zero component references — a landmine a
   future session wires up in good faith. Worse, the axis they encode ("Weekly time") is
   exactly the minutes framing YL44 refutes.
3. **Minigame reward grammar.** `WordMatch` shows a "Score: N" chip and a "{score} points"
   end-screen total (+10 currency per match); `FlashcardFlip` shows a "Score: N" chip and a
   "Game Over!" end-screen heading. Points-as-currency is the tangible/expected-reward pattern
   YL53 warns about; "Game Over" is failure-flavored arcade idiom.
4. **Dead notification toggles imply engagement loops that do not exist.** The settings
   notifications tab renders four decorative toggles (email daily summaries, practice
   reminders, teacher notifications, product updates) backed by no notification system —
   local state only, no persistence, no backend. "Daily summaries" and "practice reminders"
   copy implies daily-nudge loops; for a minors-focused product, UI claiming data practices
   that don't exist is an honesty defect in its own right (cf. YL58 deceptive patterns).

## Changes

All frontend copy/key hygiene + documentation. **No flag** — deliberate break from the D1-D6
pattern: flags gate runtime behavior; these are copy-level changes with no engine/prompt
surface. Rollback is `git revert`. Backend untouched.

1. **`app.progress.comingSoonDesc`** (en+ko): drop "streak calendar"; re-frame around
   curriculum progress + learning analytics only.
2. **Delete orphaned keys** `app.dashboard.stats.{streak,weeklyTime,weeklyXP,achievements}`
   from en.json and ko.json together (parity gate stays green). Zero references verified.
3. **Minigame copy softening** (`WordMatch`, `FlashcardFlip` only — the other two are already
   correct): replace "Score: N" chips and "{score} points" with match/correct-count framing
   ("N/M matched", "N/M correct", % accuracy); replace "Game Over!" with completion framing;
   keep the Trophy as completion celebration. Game logic and the `saveMinigameAttempt`
   payload are unchanged. (Amended at ship: WordMatch turned out to have no result-reporting
   path at all, so its display-only `score` state became dead code once the currency displays
   were removed and was deleted with them — see Decision Log.)
   Strings touched by this change get `t()` wiring with en+ko entries (KR 7-13 students are
   the audience of this very fix); a full minigame i18n sweep stays out of scope.
4. **Remove the dead notifications section** (tab + `NOTIFICATION_SETTINGS` + its i18n keys,
   en+ko). Decided under the authority reserved in the approved design ("check the other
   toggles during implementation"): all four are decorative, so removing only one row would
   leave a half-dead section. If a real notification system ships later, it re-enters through
   its own design (and any young-learner reminder loop must clear the guardrail below).
5. **Codify the guardrail** in `frontend/CLAUDE.md` — short "Student-surface engagement
   guardrails (D7, 2026-07-06)" block: completion framing yes; NO streaks/daily goals,
   guilt-tripping or disappointed characters, time-pressure mechanics, reward currencies
   (points/XP/coins), or social comparison on student surfaces; progress stats must use the
   completion axis (tasks/assignments completed), never minutes practiced; pointer to
   RESEARCH_YL_GROUNDING (YL44/53/58/59).
6. **Docs:** KOREA_ENTRY_ROADMAP D7 row → done (audit verdict lives here in this spec).
   No LIMITATIONS entry — nothing ships narrower than spec.

## Acceptance (behavior-phrased)

- Grepping student-facing source and both locale catalogs for streak/XP/achievements
  engagement keys returns nothing; the progress placeholder no longer promises a streak
  calendar in either language.
- Playing WordMatch/FlashcardFlip to completion shows counts and accuracy with a completion
  heading; no "points" currency or "Game Over" appears anywhere in minigame UI; the saved
  attempt payload is byte-identical to before.
- The settings page has no notifications tab; remaining tabs render unchanged.
- en/ko parity gate green; frontend suite + tsc green; backend suite untouched and green.
- `frontend/CLAUDE.md` contains the engagement-guardrails block.

## Decision Log

- **Copy-only softening for minigames** (user decision via question, 2026-07-06) over
  (a) leaving as-is — "+10 points" is genuinely the YL53 currency pattern and the games are
  reachable from the KR 7-13 free-practice surface; (b) age-gating rewards via the D1 gate
  threaded to the frontend — new API surface + frontend branch for a copy-level problem;
  overengineering.
- **No feature flag** over the D1-D6 build-behind-flag pattern: flags exist to gate runtime
  *behavior* with byte-identical-off proofs; copy/key hygiene has no behavior surface and
  gets instant rollback via revert. Recording this so the flag pattern is not cargo-culted.
- **Guardrail codified in `frontend/CLAUDE.md`** (not a lint/test): the failure mode is a
  future session re-wiring orphaned keys or adding streaks in good faith — a conventions
  block at the point of work is the cheapest durable defense. A parity-gated "forbidden key
  pattern" test was considered and rejected as brittle (the mechanic, not the key name, is
  what's forbidden).
- **Remove the whole dead notifications section** over deleting only the "daily summaries"
  row: all four toggles are decorative; a half-dead section is worse than none, and
  fabricated notification claims are an honesty defect for a minors product.
- **Rejected: build a completion-based weekly snapshot now** (approach B). The "yes" side of
  D7 is already served by assignment status + the D6 session arc. Deferred with the axis rule
  recorded: if/when dashboard stats become real, the axis is completions, never minutes.
- **Rejected: full minigame i18n sweep** — real gap (minigame interiors are hardcoded
  English on a KR-localized surface) but a localization concern, not an engagement one;
  only strings D7 touches get wired.
- **Amended at ship: WordMatch's dead `score` state removed** (field, initializer, `+10`
  reducer line), a small departure from "reducers unchanged" above. Discovered during
  implementation: WordMatch has no `onComplete`/save path — the score existed solely to
  render the two removed currency displays. The protected invariant (saved payloads
  unchanged) holds trivially; keeping dead state would violate the simplicity convention.
  Flagged by the exit-gate codex review as spec drift; recorded here rather than silently
  rewriting the approved design.

## Surprises & Discoveries

- The product has *already* walked back a streak dashboard once: the orphaned
  streak/XP/achievements keys are the fossil. Evidence for why the guardrail block matters
  more than the deletions themselves.
- `GrammarChallenge` and `ListeningQuiz` were already fully completion-framed — the reward
  grammar lives only in the two older games (WordMatch, FlashcardFlip).
- All four notification toggles turned out to be decorative — there is no notification
  system at all. The "daily summaries" copy was writing checks nothing cashes.
- The avatar affect vocabulary contains no negative-affect state aimed at the learner —
  the YL58 parasocial-pressure class is structurally absent, not just unused.

## Outcomes & Retrospective

Shipped 2026-07-06, all acceptance met: deleted keys gone from both catalogs with zero
orphaned references (parity gate green; codex independently verified 1279 static `t()` call
sites), WordMatch/FlashcardFlip show counts/accuracy with completion headings and no currency,
settings page has no notifications tab, frontend 461/461 + tsc clean, backend untouched
(1849 OK confidence run). Exit-gate review (codex gpt-5.5 high, fresh thread — auth worked
again this slice): zero code findings; two documentation-drift findings, both resolved (this
spec's reducer wording amended above; ExecPlan progress state committed current). The audit's
lasting product is the verdict record + the CLAUDE.md guardrail — the code diff was small by
design. Lesson: "copy-only" slices still surface real structure (WordMatch's no-save-path
discovery, the fossil streak keys proving the guardrail's necessity).

## Revision Notes

- v1 (2026-07-06): initial spec from in-session brainstorm; design + minigame posture
  approved by user in-session.
- v2 (2026-07-06, at ship): status → SHIPPED; amended the minigame change description and
  Decision Log for the WordMatch dead-score removal (codex exit-gate finding: doc drift);
  Outcomes & Retrospective written.
