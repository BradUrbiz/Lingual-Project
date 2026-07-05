# Young-Learner D7 — Engagement-Mechanics Audit Fixes (frontend copy/key hygiene + guardrail)

This ExecPlan is a living document. The sections `Progress`, `Surprises & Discoveries`, `Decision Log`, and `Outcomes & Retrospective` must be kept up to date as work proceeds. It is maintained in accordance with the PLANS.md vendored in the doperpowers plugin (`skills/execspec/references/PLANS.md`); that file is not checked into this repo, so this document is fully self-contained.

Approved design: `docs/doperpowers/specs/2026-07-06-pedagogy-yl-engagement-audit-design.md` (committed b932d57). The spec's audit verdict and Decision Log are authoritative; this plan operationalizes them.

## Purpose / Big Picture

Lingual is entering the Korean 7-13 (elementary conversation-academy) market. The research grounding for that market (`docs/Pedagogy Research/young-learners/RESEARCH_YL_GROUNDING.md`, findings YL44/YL53/YL58/YL59) establishes a product rule for student-facing engagement mechanics: **completion/progress framing yes; streaks, guilt-tripping characters, time-pressure mechanics, reward currencies no.** Tangible/expected rewards crowd out intrinsic motivation MORE in children (YL53); manipulative mechanics are near-universal in the young-child app ecosystem yet avoidable (YL58); completion — not minutes — predicts gains (YL44).

A full audit (recorded in the spec above) found the product already clean at the mechanic level — no live streaks, no timers, no guilt characters, no leaderboards. What remains are copy-level violations and landmines. After this change: the student progress placeholder no longer promises a "streak calendar"; four orphaned streak/XP/achievements locale keys that a future session could wire up in good faith are gone; the two older minigames stop displaying a "points" reward currency and a "Game Over!" failure heading (they show counts and accuracy, like the two newer games already do); a settings tab of four decorative notification toggles — backed by no notification system at all, one of which literally promises "Nudge me if I haven't practiced by 8 PM" — is removed; and `frontend/CLAUDE.md` gains a guardrail block so the rule survives future sessions.

To see it working: run the frontend test suite (all green, including the en/ko i18n parity gate), then grep the locale catalogs for the deleted keys (no hits), and play WordMatch or FlashcardFlip to the end screen (counts + accuracy, no "points", no "Game Over").

## Progress

- [x] (2026-07-05 19:20Z) Audit complete; design + spec approved by user; spec committed b932d57.
- [x] (2026-07-05 19:30Z) ExecPlan authored.
- [x] (2026-07-05 19:35Z) Milestone 1: locale catalog hygiene (en.json + ko.json; 15 keys deleted, 1 reworded, 3 added, per file) — first attempt via json.dump destroyed blank-line grouping (128-line diff), reverted and redone line-wise (20-line diff per file).
- [x] (2026-07-05 19:37Z) Milestone 2: notifications tab/component/const removed from AppSettingsPage + test mock cleaned; parity gate 2/2 green.
- [x] (2026-07-05 19:40Z) Milestone 3: WordMatch (score chip deleted, points → pairs-matched, dead score state removed) + FlashcardFlip ("Game Over!" → All done!, Score chip → N/M correct), touched strings t()-wired.
- [x] (2026-07-05 19:42Z) Milestone 4: frontend/CLAUDE.md guardrail block + roadmap D7 row DONE + D-series-complete note.
- [x] (2026-07-05 19:45Z) Milestone 5: tsc -b clean; frontend 87 files / 461 passed (baseline exactly); grep acceptance no hits (en+ko); backend confidence run 1849 OK / 15 skipped; commits a7b9565 (impl) + 2ff7ef4 (docs).
- [x] (2026-07-05 20:10Z) Exit gate: codex review ran successfully this slice (gpt-5.5 high, fresh thread; auth restored, no Opus fallback needed). Verdict: zero code findings; i18n parity independently PASS (1279 static call sites checked); two doc-drift findings (spec's "reducers unchanged" wording vs the WordMatch dead-score removal; committed-vs-working-tree ExecPlan checklist state) — both resolved in the closing docs commit. Codex's sandbox could not execute vitest (EPERM on .vite-temp); the local run above (461/461) is the authoritative suite evidence; codex ran both tsc projects clean as its substitute. Spec Outcomes written; pushed.

## Surprises & Discoveries

- The product already walked back a streak dashboard once: `app.dashboard.stats.{streak,weeklyTime,weeklyXP,achievements}` exist in both locale files with zero component references. The guardrail block matters more than the deletions.
- The ENTIRE `app.progress.*` block (17 keys, "Learning Progress" page) is also orphaned — no component references any of it. The "streak calendar" promise never actually rendered. We fix its copy anyway (landmine, not live bug) and leave the rest of the block for whenever that page ships.
- `GrammarChallenge` and `ListeningQuiz` end screens were already completion-framed ("Challenge Complete" / "Session Complete", N/M + % accuracy). Only the two older games carry reward grammar.
- All four notification toggles are decorative — local `defaultChecked` state, no persistence, no backend notification system. The "Study Reminders" copy ("Nudge me if I haven't practiced by 8 PM") is a textbook YL58 guilt-nudge, promised but unimplemented.
- WordMatch never reports results at all — it has no `onComplete` prop (only GrammarChallenge and ListeningQuiz feed `saveMinigameAttempt`). Its `score` state existed purely to render the two currency displays; removing the displays made it dead code, so it was removed too (see Decision Log). The spec's "saved payload unchanged" acceptance holds trivially: `AppGamesPage.tsx` is untouched.
  Evidence: grep for `onComplete` across `frontend/src/components/minigames/` hits only GrammarChallenge.tsx and ListeningQuiz.tsx; WordMatchProps is `{ wordPairs, dir, onClose }`.

## Decision Log

- Decision: No feature flag for this slice (breaks the D1-D6 build-behind-flag pattern).
  Rationale: flags gate runtime behavior with byte-identical-off proofs; this is copy/key hygiene with no engine or prompt surface. Rollback is `git revert`. Recorded so the flag pattern is not cargo-culted.
  Date/Author: 2026-07-06 / session (spec-approved).
- Decision: Minigames get copy-only softening; game logic, reducers, and the `saveMinigameAttempt` payload (including `score`) are untouched.
  Rationale: user decision via in-session question; the score field is analytics-only once the UI stops rendering it as currency. Age-gating rewards via the D1 proficiency gate was rejected as overengineering.
  Date/Author: 2026-07-06 / user.
- Decision: Remove the whole dead notifications section (tab + all four toggles + keys), not just the "daily summaries" row.
  Rationale: all four toggles verified decorative (no backend); a half-dead section is worse than none; fabricated notification claims are an honesty defect for a minors product. Authority reserved in the approved design ("check the other toggles during implementation").
  Date/Author: 2026-07-06 / session (within delegated authority).
- Decision: `app.progress.comingSoonDesc` is reworded in place (both locales), not deleted; the four `app.dashboard.stats.*` keys are deleted.
  Rationale: comingSoonDesc describes a legitimate future page and merely needs the "streak calendar" clause dropped — fixing the value means the copy is already correct if the page ships. The stats keys encode forbidden mechanics (streak/XP/achievements) and one wrong-axis stat ("Weekly time", the minutes framing YL44 refutes); they must not survive to be wired.
  Date/Author: 2026-07-06 / session.
- Decision: Execute in-place on `main`, not in a git worktree.
  Rationale: the worktree default exists to prevent concurrent-edit clashes; this is a single-threaded slice, and the user's uncommitted working-tree files (`ChatInput.tsx`, `AppChatPage.tsx`, `AppChatPage.avatar.test.tsx` — pre-existing, never to be committed by us) do not overlap any file this plan touches. A frontend worktree would cost an `npm ci` for zero isolation benefit.
  Date/Author: 2026-07-06 / session.
- Decision: No new component tests for the end screens; validation = existing suites + parity gate + grep acceptance.
  Rationale: string-presence tests on celebratory copy are brittle and the mechanic (not the wording) is what's forbidden; the guardrail block is the durable defense. The full suite still proves no regression.
  Date/Author: 2026-07-06 / session.
- Decision: WordMatch's in-game "Score: N" chip is deleted outright rather than reworded.
  Rationale: the adjacent "N/M matched" chip already conveys the same progress informationally; two chips saying the same thing in different grammars is the only reason the score chip existed.
  Date/Author: 2026-07-06 / session.
- Decision: WordMatch's `score` state field, initializer, and `+10` reducer line were removed (a small departure from "reducers unchanged" in the spec).
  Rationale: discovered mid-implementation that WordMatch has no result-reporting path (no `onComplete`), so once both display sites were gone the score was dead state feeding nothing — keeping it would contradict the repo's simplicity convention. The spec's intent ("saveMinigameAttempt payload unchanged") is untouched because WordMatch never fed that payload.
  Date/Author: 2026-07-06 / session.
- Decision: locale catalogs edited line-wise (Python line filter), not via JSON round-trip.
  Rationale: `json.dump` destroyed the files' blank-line section grouping — a 128-deletion diff for a 34-line change; reverted before commit and redone preserving formatting (20-line diffs).
  Date/Author: 2026-07-06 / session.

## Outcomes & Retrospective

Shipped to spec with one recorded amendment (WordMatch dead-score removal). Final state:
15 keys deleted + 3 added per locale catalog, one promise reworded, notifications tab gone,
two games reframed, guardrail codified. Validation: parity 2/2, frontend 87 files / 461
passed (baseline exactly), tsc -b clean, grep acceptance zero hits in both languages,
backend confidence 1849 OK / 15 skipped. Exit-gate codex review: zero code findings, two
doc-drift findings fixed before push. Two process lessons this slice: (1) the pre-filled
Progress/Outcomes anti-pattern from the D5 retro was nearly repeated in this very plan's
first draft — caught before the first commit; the discipline is real, not learned-once.
(2) JSON round-tripping locale catalogs destroys their blank-line grouping — line-wise
edits are the house method for `en.json`/`ko.json` surgery. Compared against the original
purpose: the D-series is now complete (D1-D7 shipped, D8 was already the product's shape);
what remains for the Korea 7-13 entry is KR voice dogfood burn-in and the separately-gated
4-6 feasibility decision.

## Context and Orientation

The frontend is a React 19 + Vite single-page app in `frontend/`; all commands below run from `frontend/` unless stated. UI strings use a light i18n layer: `frontend/src/contexts/LanguageContext.tsx` exports `useLanguage()` returning `{ t }` where `t(key)` looks the key up in `frontend/src/i18n/en.json` or `ko.json` by the active UI language. The app-wide provider wraps every page, so any component may call the hook. The house convention is `t('some.key') || 'English fallback'` — the English string stays inline as the fallback (and tests mock `t` as `() => ''` so fallbacks render). Placeholders are done with `.replace('{n}', …)` on the translated string. `frontend/src/i18n/i18n.parity.test.ts` enforces (a) en.json and ko.json have identical key sets and (b) every statically-referenced `t('…')` key exists in en.json — so key deletions must happen in both files and must not leave call sites behind, and new `t()` calls must add keys to both files.

The four minigames live in `frontend/src/components/minigames/` (`WordMatch.tsx`, `FlashcardFlip.tsx`, `GrammarChallenge.tsx`, `ListeningQuiz.tsx`), rendered as modals by `frontend/src/pages/AppGamesPage.tsx`, which saves results via `saveMinigameAttempt` (payload includes a numeric `score`; do not change the payload). The student settings page is `frontend/src/pages/AppSettingsPage.tsx`; its `NOTIFICATION_SETTINGS` const (near the top) drives a "notifications" tab listed in the `tabs` array (~line 394) and rendered as a `TabsContent` block (~line 559). Its test is `frontend/src/pages/AppSettingsPage.test.tsx` (mocks a key dictionary; asserts only on the password tab, so removing the notifications tab is safe — just drop the now-unused mock entry).

"D7" is the last item in the Korea 7-13 build roadmap `docs/Pedagogy Research/young-learners/KOREA_ENTRY_ROADMAP.md`.

## Plan of Work

Milestone 1 — locale catalogs. In `frontend/src/i18n/en.json`: change `app.progress.comingSoonDesc` to `"Curriculum progress and learning analytics will appear here"`; delete the four keys `app.dashboard.stats.streak`, `app.dashboard.stats.weeklyTime`, `app.dashboard.stats.weeklyXP`, `app.dashboard.stats.achievements`; delete the eleven notification keys `app.settings.tabs.notifications` and `app.settings.notifications.{title,subtitle,email.title,email.desc,reminders.title,reminders.desc,teacher.title,teacher.desc,updates.title,updates.desc}`; add three new keys next to the other `app.games.*` entries: `app.games.result.allDone` = `"All done!"`, `app.games.result.correctChip` = `"{n}/{m} correct"`, `app.games.wordMatch.pairsMatched` = `"{n} pairs matched"`. Mirror every one of these operations in `ko.json`: `app.progress.comingSoonDesc` → `"커리큘럼 진행과 학습 분석이 곧 제공됩니다"`, same deletions, and `app.games.result.allDone` = `"다 했어요!"`, `app.games.result.correctChip` = `"{n}/{m} 정답"`, `app.games.wordMatch.pairsMatched` = `"{n}쌍 연결 완료"`.

Milestone 2 — settings page. In `frontend/src/pages/AppSettingsPage.tsx`: delete the `NOTIFICATION_SETTINGS` const; remove the `{ value: 'notifications', … }` entry from the tabs array; delete the entire `<TabsContent value="notifications">…</TabsContent>` block; remove the `Bell` icon import if now unused (check other uses first). In `AppSettingsPage.test.tsx`, remove the `'app.settings.tabs.notifications'` mock dictionary entry.

Milestone 3 — minigames. In `frontend/src/components/minigames/WordMatch.tsx`: add `import { useLanguage } from '@/contexts/LanguageContext';` and `const { t } = useLanguage();`; delete the in-game "Score: {score}" chip `div` entirely (the adjacent "{matched}/{total} matched" chip stays); in the game-over block replace the `{score} points` paragraph with the pairs-matched count using `(t('app.games.wordMatch.pairsMatched') || '{n} pairs matched').replace('{n}', String(wordPairs.length))`. The `score` state, reducer, and result payload stay untouched. In `FlashcardFlip.tsx`: same import/hook; replace the `Game Over!` heading text with `t('app.games.result.allDone') || 'All done!'`; replace the in-game `Score: {score}` chip text with `(t('app.games.result.correctChip') || '{n}/{m} correct').replace('{n}', String(score)).replace('{m}', String(flashcards.length))`. Its end-screen `{score}/{flashcards.length}` + `% accuracy` display already has the right shape — leave it. Do not touch `GrammarChallenge.tsx` or `ListeningQuiz.tsx` (already completion-framed).

Milestone 4 — docs. In `frontend/CLAUDE.md` under `## Conventions`, add a short block titled "Student-surface engagement guardrails (D7, 2026-07-06)": completion/progress framing yes; NO streaks/daily goals, guilt-tripping or disappointed characters, time-pressure mechanics, reward currencies (points/XP/coins/gems), or social comparison on student surfaces; progress stats use the completion axis (tasks/assignments completed), never minutes practiced; minigame scores render informationally (N/M, accuracy) and the saved `score` field is analytics-only; do not re-add the deleted `app.dashboard.stats.*` keys; evidence pointer `docs/Pedagogy Research/young-learners/RESEARCH_YL_GROUNDING.md` (YL44/YL53/YL58/YL59). In `docs/Pedagogy Research/young-learners/KOREA_ENTRY_ROADMAP.md`, set the D7 row to done with a pointer to the spec. At finish, update the spec's Status line, `Outcomes & Retrospective`, and Revision Notes.

Milestone 5 — validate, commit, exit gate. Commands below; then the final whole-branch review (codex if its auth is restored, else Claude Opus 4.8 high per standing rule), then merge bookkeeping (work is on `main` directly; "merge" = push).

## Concrete Steps

All from the repo root `/Users/new/Documents/GitHub/Lingual-U/Lingual-Project` unless noted. The user's pre-existing uncommitted files (`frontend/src/components/chat/ChatInput.tsx`, `frontend/src/pages/AppChatPage.tsx`, `frontend/src/pages/AppChatPage.avatar.test.tsx`, deleted `ChatInput.test.tsx`) must never be staged — stage files explicitly by path, never `git add -A`.

Parity gate quickly after Milestone 1:

    cd frontend && npm run test -- --run src/i18n/i18n.parity.test.ts

Expect: 2 passed. If it reports keys `missingInKo`/`missingInEn`, the two catalogs drifted — fix the asymmetric edit. If it reports a missing statically-referenced key, a call site still references a deleted key (expected offender: `t('app.settings.tabs.notifications')` until Milestone 2 lands — run the gate again after M2).

Full validation after Milestone 4:

    cd frontend && npx tsc -b && npm run test -- --run

Expect: tsc silent; vitest all files passed with a total at or above the current baseline of 461 passed. Note the frontend suite occasionally flakes on unrelated files under parallel load; re-run the failing file in isolation before treating a failure as a regression. Backend is untouched; a confidence run is optional:

    python3 -m unittest discover -s backend/tests -p "test_*.py" 2>&1 | tail -3

Expect: OK with the 1849-test baseline (15 skipped).

Grep acceptance (repo root):

    grep -rn "dashboard.stats\|settings.notifications\|streak calendar" frontend/src --include="*.tsx" --include="*.ts" --include="*.json" | grep -v ".test."

Expect: no hits (the ko.json streak-calendar phrase is Korean, verify `연속 학습 캘린더` is gone too).

Commit in two pieces (implementation, then docs), messages in the repo's `type(scope): summary` style, no attribution trailers, then push:

    git add frontend/src/i18n/en.json frontend/src/i18n/ko.json frontend/src/pages/AppSettingsPage.tsx frontend/src/pages/AppSettingsPage.test.tsx frontend/src/components/minigames/WordMatch.tsx frontend/src/components/minigames/FlashcardFlip.tsx
    git commit -m "fix(games): drop reward-currency framing and dead notification toggles (YL D7)"
    git add frontend/CLAUDE.md "docs/Pedagogy Research/young-learners/KOREA_ENTRY_ROADMAP.md" docs/doperpowers/specs/2026-07-06-pedagogy-yl-engagement-audit-design.md docs/doperpowers/execplans/2026-07-06-pedagogy-yl-engagement-audit.md
    git commit -m "docs(pedagogy): codify student-surface engagement guardrails; close D7"
    git push origin main

## Validation and Acceptance

Acceptance is behavioral, from the spec: (1) grepping student-facing source and both locale catalogs for the streak/XP/achievements keys and the streak-calendar promise returns nothing, in either language; (2) playing WordMatch to completion shows "Excellent! / All words matched! / N pairs matched" with no "points"; playing FlashcardFlip to completion shows "All done!" with N/M and % accuracy, and its in-game chip reads "N/M correct"; the saved attempt payload is unchanged (verify by reading the `saveMinigameAttempt` call in `AppGamesPage.tsx` — untouched file); (3) the settings page renders account/password/privacy/devices tabs and no notifications tab; (4) parity gate and full frontend suite green, tsc clean; (5) `frontend/CLAUDE.md` contains the guardrail block. A live smoke via the playwright-cli skill against the local dev server is optional but recommended if any end-screen change feels risky; the games are reachable from the student dashboard's Free Practice cards (test student: teststudent@testing.com / lingual123).

## Idempotence and Recovery

Every step is a plain-text edit, safe to re-run; the grep gates tell you the current state. If a locale edit half-lands, the parity test names the exact asymmetric keys. Rollback of the whole slice is `git revert` of the two commits (no flag, no migration, no backend surface). If the frontend suite fails on a file this plan did not touch, re-run that file in isolation before investigating (known flake pattern under load).

## Artifacts and Notes

Current strings being changed (verified 2026-07-06), for before/after comparison:

    en.json 332-335: "app.dashboard.stats.streak": "Streak" / "Weekly time" / "Weekly XP" / "Achievements"   → deleted
    en.json 466: "…, streak calendar, and learning analytics will appear here"                              → clause dropped
    en.json 564-573: app.settings.notifications.* incl. "Nudge me if I haven't practiced by 8 PM"           → deleted
    WordMatch.tsx ~181: <span…>Score: {score}</span>   (chip)                                               → chip deleted
    WordMatch.tsx ~200: {score} points                  (end screen)                                        → "{n} pairs matched"
    FlashcardFlip.tsx ~118: Game Over!                  (end-screen heading)                                → "All done!" via t()
    FlashcardFlip.tsx ~167: Score: {score}              (chip)                                              → "{n}/{m} correct" via t()

## Interfaces and Dependencies

No new dependencies, no API/type changes. The only interface touched is the i18n catalog contract enforced by `frontend/src/i18n/i18n.parity.test.ts` (en/ko identical key sets; statically-referenced keys exist). The `useLanguage()` hook from `frontend/src/contexts/LanguageContext.tsx` is consumed by two more components (`WordMatch`, `FlashcardFlip`) with its existing signature `{ t: (key: string) => string }`.

## Revision Notes

- v1 (2026-07-06): authored from the approved spec after in-session grill (brainstorm + spec review). First draft pre-filled Progress/Outcomes with anticipated results — the exact anti-pattern the D5 retro warned about — caught and reset to actual state before the first commit. Progress boxes are filled only at real stopping points.
- v2 (2026-07-06, at close): milestones 1-5 + exit gate checked with actuals; Surprises (WordMatch no-save-path, json.dump formatting) and Decision Log (dead-score removal, line-wise locale edits) updated mid-flight; Outcomes written after the codex review. Reason: PLANS.md living-document contract.
