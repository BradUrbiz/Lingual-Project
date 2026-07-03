# Lingual — Modernization Assessment

*Generated 2026-07-03 by `/modernize-assess` (single-system mode; target = repo root — no `legacy/` directory exists).*
*Measurement tool: `scc` (installed via Homebrew for this run). Excluded from all counts: `node_modules`, `CubismSdkForWeb-5-r.4` (vendored), `static/` (build output), `coverage_html`, `archive/`, `tmp/`, `__pycache__`, `frontend/src/dataconnect-generated` (generated).*

## Executive Summary

Lingual is a ~116 KSLOC AI-powered speaking-practice platform for schools (Flask 3.1 / Python 3.11 backend, React 19 / Vite 7 SPA, Firestore + Cloud SQL dual persistence, OpenAI realtime voice, Canvas/LTI integration). The stack is fully current — there is no version-uplift or replatforming case — and test investment is unusually strong (42 KSLOC of tests, ≈58% of production volume). The risks are concentrated, not systemic: three god modules on the highest-velocity surfaces (`database.py`, `practice_analytics.py`, `curriculum_admin.py`), a production-observability gap (113 route-level failures logged via `print()` with no severity), and — despite an otherwise sound security posture — one genuine access-control bug: an un-rate-limited, non-org-scoped class join-code endpoint that lets any authenticated user brute-force their way into another school's class and auto-obtain voice access alongside minors. Recommendation: **Refactor in place** — fix the join-code bug promptly, then targeted decomposition and hardening; no transformation program is warranted.

## System Inventory

### Code volume (scc, code languages)

| Language | Files | Code SLOC | Complexity |
|---|---:|---:|---:|
| Python | 279 | 63,234 | 5,955 |
| TypeScript | 305 | 50,458 | 4,080 |
| JavaScript | 7 | 502 | 126 |
| Shell/BASH | 14 | 551 | 101 |
| Other code (Jinja, CSS, YAML, Docker, Make, …) | ~25 | ~1,180 | ~80 |
| **Code total** | **~630** | **115,924** | **10,342** |
| Markdown (docs) | 153 | 59,829 | — |
| JSON (config/locale/curriculum) | 44 | 32,482 | — |

Test share: backend tests **31,729 SLOC** (146 files — ≈50% of all Python), frontend tests **10,555 SLOC** (87 files). Production code ≈ **73.6 KSLOC**.

### Highest-complexity files (scc, cyclomatic)

| File | Code SLOC | Complexity |
|---|---:|---:|
| `backend/services/assignment_resolver.py` | 1,221 | 284 |
| `backend/routes/curriculum_admin.py` | 993 | 245 |
| `backend/routes/teacher.py` | 795 | 244 |
| `backend/services/practice_analytics.py` | 3,131 | 219 |
| `backend/routes/admin.py` | 603 | 174 |
| `scripts/validate_curriculum_package.py` | 272 | 150 |
| `backend/routes/school_requests.py` | 440 | 137 |
| `backend/avatar_chat.py` | 670 | 131 |
| `backend/routes/lingual_admin.py` | 691 | 125 |
| `backend/routes/chat.py` | 940 | 111 |

### Technology fingerprint

| Layer | Technology | Evidence |
|---|---|---|
| Backend | Python 3.11, Flask 3.1.2, gunicorn 23, flask-sock/simple-websocket | `Dockerfile` (`python:3.11-slim`), `requirements.txt` |
| AI | openai 2.9.0 — realtime voice (`gpt-realtime-mini` + whisper STT), text `gpt-5.4-mini` (with drift, see Debt #4) | `backend/routes/chat.py`, `backend/avatar_chat.py` |
| Frontend | React 19.2, Vite 7.2, TypeScript 5.9, Tailwind 4.1, react-router 7, firebase JS 12.8; built by Node 20 | `frontend/package.json`, `Dockerfile` (`node:20-slim`) |
| Data | Firestore (system of record for beta) + Cloud SQL PostgreSQL (school-domain SoR per ADR-0001; PG-authoritative reads, PG-sole analytics writes, dual-write rollback bridge) | `database.py`, `backend/db/` (SQLAlchemy 2 + Alembic), `firestore.rules` |
| Auth | Firebase Auth (ID token → Flask session), LTI 1.3 (PyLTI1p3) | `backend/routes/auth.py`, `backend/routes/lti.py` |
| Integrations | Canvas LMS (AES-256-GCM-encrypted PATs), Resend transactional email via Firestore outbox → Cloud Functions | `backend/services/canvas/`, `backend/services/outbox.py`, `functions/main.py` |
| Build/deploy | Docker multi-stage, Cloud Build (`cloudbuild.yaml`, manual submit), Cloud Run | `Dockerfile`, `cloudbuild.yaml` |
| Tests | unittest (backend), Vitest (frontend), Firestore-emulator rules tests (Java), shell E2E + voice-injection harness | `Makefile`, `firebase-tests/`, `e2e/` |

Dependency freshness is good across the board (Flask 3.1.2, React 19.2, Vite 7, TS 5.9, Tailwind 4 are all current-generation as of mid-2026); manifests are pinned or tightly ranged. One stale manifest *comment* misdescribes the architecture (Debt #6).

## Architecture-at-a-Glance

Thirteen domains; diagram in [`ARCHITECTURE.mmd`](./ARCHITECTURE.mmd).

| Domain | Purpose | Key files |
|---|---|---|
| App Bootstrap & Shared Data Layer | Flask app factory, env validation, DI (`RouteDeps`), Firestore CRUD for every collection, ACTFL scoring | `main.py`, `database.py` (216 functions), `scoring.py`, `backend/route_deps.py` |
| Auth & Identity | Firebase ID token → Flask session, email verification, `login_required` | `backend/routes/auth.py`, `backend/services/email_verification.py` |
| AI Tutor Practice Runtime | Text/voice/avatar chat, assessment, pronunciation, games; assignment-aware prompt resolution | `backend/routes/chat.py`, `backend/avatar_chat.py`, `backend/services/assignment_resolver.py` |
| Pedagogy Engine | Feature-gated coaching layers S1–S5 + L7/L8 (~14 flags); pure-logic modules with an enforced import boundary | `backend/services/pedagogy/` (30 files) + impure `*_service.py` orchestrators |
| Curriculum, Assignments & Analytics | Assignment CRUD, learning-event ingestion, class/assignment/student analytics, teacher debriefs | `backend/routes/curriculum_admin.py`, `backend/services/practice_analytics.py` |
| School & Org Management | Org/class/membership/enrollment CRUD, join codes, roster/compliance surfaces | `backend/routes/schools.py`, `backend/routes/teacher.py` |
| Admin, Onboarding Requests & Audit | Compliance/deletion dashboards, org-creation and teacher-join request workflows, audit trail | `backend/routes/admin.py`, `backend/routes/lingual_admin.py`, `backend/routes/school_requests.py` |
| Compliance & Guardian | Voice-consent gating (fail-closed), guardian packets, disclosure logs, deletion lifecycle | `backend/services/compliance.py`, `backend/services/guardian_packets.py` |
| External LMS Integrations | Canvas PAT connect/sync (roster **decoupled** from enrollments), LTI 1.3 launch/deep-link/grades | `backend/routes/integrations.py`, `backend/services/canvas/`, `backend/routes/lti.py` |
| Postgres Migration Layer | `ReadRouter` 3-state flags, dual-write shims, SQLAlchemy models, Alembic | `backend/db/` |
| Async Notifications | Firestore outbox → separately-deployed Cloud Functions → Resend | `backend/services/outbox.py`, `functions/main.py` |
| Frontend SPA | Role-based routing/guards, typed per-blueprint API modules, realtime voice hooks, en/ko i18n | `frontend/src/App.tsx`, `frontend/src/api/`, `frontend/src/pages/` (60 pages) |
| Platform Ops & Test Infra | `firestore.rules`, shell E2E + voice harness, operator scripts, deploy pipeline | `e2e/`, `scripts/`, `cloudbuild.yaml` |

Structural notes from the deep-read:

- **No broken imports or orphaned modules** were found (several `backend/db/repository/*` modules look orphaned on naive grep but are lazily imported inside `backend/db/read_router.py` methods).
- **Outbox contract is duplicated by design** between `backend/services/outbox.py` and `functions/main.py:340-370` (separate deploy trees cannot share code; docstring documents the sync obligation). Two independently-maintained copies of one document contract — a coupling risk to keep on the radar.
- **Defense-in-depth gap (informational):** `practice_sessions`, `learning_events`, `canvas_roster_entries`, and `guardian_consent_packets` have no explicit `firestore.rules` match blocks — they fall to the deny-all catch-all, so client-SDK access is blocked (correct), but *all* access control for them lives exclusively in Flask route handlers.

## Production Runtime Profile

**No per-route latency telemetry was available to this assessment.** The system runs on Cloud Run (request-level metrics exist in Cloud Monitoring) and behind Cloudflare (zone-level analytics), but neither provides p50/p95/p99 per job/route without a dedicated extraction pass, and no APM/observability MCP was connected. Gap noted per assessment protocol; the highest-variance surfaces are *likely* the OpenAI realtime voice path and analytics aggregation, but that is inference, not telemetry. A follow-up worth doing: enable Cloud Run request-log-based latency metrics per route prefix (`/api/chat`, `/api/teacher`, `/api/analytics`) — the `print()`-logging debt (Debt #1) currently undermines log-based alerting on exactly these paths.

## Technical Debt (top 10, ranked by remediation value)

1. **Route-level failures logged via `print()` — 113 sites vs 16 `logger.*` across `backend/routes/`.** No severity, no stack trace → breaks severity-based alerting in Cloud Run. Same files already mix the correct pattern (`backend/routes/curriculum_admin.py:220` uses `logger.exception`; `:269` uses `print`). Evidence: `backend/routes/admin.py:132,168,192,…`, `backend/routes/teacher.py:276,291,…`, `backend/routes/auth.py:246,275`. Fix: mechanical sweep to `logger.exception(...)` + a flake8-print lint gate.
2. **`database.py` god module: 4,503 lines, 216 functions, 1 class — and only 3 `except` clauses.** No generic `@app.errorhandler(Exception)` exists (`main.py:169` registers only `DbUnavailableError`), so an uncaught Firestore error likely returns a bare non-JSON 500 instead of the `{success:false}` envelope the frontend expects (inferred, not runtime-confirmed). Fix: split by collection family into repository modules; add a JSON-preserving catch-all error handler.
3. **`backend/services/practice_analytics.py`: 3,283 lines, 65 functions, 300+-line functions** (`apply_learning_event_to_session` at 1745–2033; `build_assignment_analytics_payload` at 2640–2966). This is the module the pedagogy engine keeps growing — every new slice adds branches to teacher-facing analytics. Fix: extract signal-detection / summary-normalization / payload-builders into a `practice_analytics/` package.
4. **LLM model drift — six call sites off the `gpt-5.4-mini-2026-03-17` standard:** `gpt-4o-mini` at `backend/routes/games.py:128` and `backend/services/canvas/practice_generator.py:78`; `gpt-5.3-chat-latest` at `backend/avatar_chat.py:500`, `backend/routes/chat.py:892,1025,1048`. Different features silently get different model quality/pricing. Fix: one shared constant.
5. **Dead code:** `ai.py` (4-line second `Flask(__name__)` at repo root, never imported) and deprecated `chat_history: []` still allocated on every new user doc (`database.py:675`, documented deprecated at `:42`). Fix: delete both (confirm no migration reads `chat_history` presence).
6. **`requirements.txt:12-13` comment misdescribes the architecture** — says Postgres is an "inert skeleton" and "runtime is still Firestore," which predates the completed migration (PG-authoritative reads, PG-sole analytics writes). First thing a new backend engineer reads. Fix: update or point at `backend/CLAUDE.md`.
7. **Stray artifacts committed at repo root:** `Agentic Workflow.png` (711 KB), `login-page.yaml` (Playwright accessibility snapshot), `plan4-merge-smoke-pending.png`. Sibling dumps are correctly gitignored; these three slipped the glob patterns. Fix: `git rm` (or move to `docs/`), widen `.gitignore` to `*.yaml`/ad-hoc `*.png` at root.
8. **Frontend god-components on the top-priority teacher surfaces:** `TeacherDashboardPage.tsx` (1,673 lines), `AppChatPage.tsx` (1,480), `TeacherAssignmentBuilderPage.tsx` (1,469), `AssignmentPracticeWorkspace.tsx` (1,431) — data-fetching + modal state + rendering in single components on the highest-velocity surfaces. Fix: extract section components + data hooks, starting with the builder page.
9. **`backend/routes/curriculum_admin.py` is an emerging god-route** (1,143 lines) orchestrating assignment CRUD + session/event ingestion + 10+ pedagogy services in one blueprint — and it's where new pedagogy cutovers land. Fix: split into `assignment_crud` / `practice_session` / `pedagogy_orchestration` sub-blueprints under the same URL prefixes.
10. **Firebase web-client config literal duplicated** in `frontend/src/config/firebase.ts:6-11` and `infra/ws-control/main.py:115-117` (public-safe key `AIza****`, but unmanaged duplication — rotation would silently strand one copy). Fix: low priority; single env-driven source if touched.

*Explicitly not debt:* the Firestore+Postgres dual-write seam (intentional rollback bridge, internally consistent) and the `PEDAGOGY_ENGINE_*` flag matrix (actively tracked, evidence-gated cutovers).

## Security Findings

The security posture is **fundamentally sound** — the auditor verified a long list of controls done right (see "Verified sound" below) and found **no hardcoded credentials in tracked source, no SQL injection, no XSS, no command injection, no auth-decorator gaps, and no secrets in git history.** The findings are one genuine access-control bug plus dependency-CVE hygiene. Credential inventory is in `SECRETS.local.md` (gitignored; not for sharing) — it confirms the only committed credential-shaped string is a public-safe Firebase web key.

| Severity | CWE | Finding | Location | Note |
|---|---|---|---|---|
| **High** | CWE-307 | **Class join-by-code has no rate limiting and the lookup is not org-scoped** — any authenticated user can brute-force the ~30-bit join-code space (32^6 ≈ 1.07B) to self-enroll into *any* school's class. A successful guess auto-creates membership + enrollment **and calls `auto_grant_voice_consent_for_pilot(...)`**, granting the attacker voice-session access alongside real enrolled minors with no guardian-consent step. | `backend/routes/schools.py:258-321`, `database.py:1916-1930` | The one finding to fix promptly. Add throttling (Flask-Limiter per-uid + global) and consider lengthening/lockout on repeated misses. |
| Medium | CWE-1427 | **Canvas item title/description flows into the OpenAI prompt undelimited** — third-party content (editable by anyone with Canvas edit rights) is concatenated verbatim as prompt material that becomes tutor system-prompt content. Partially mitigated by the mandatory teacher-review-before-publish step. | `backend/services/canvas/practice_generator.py:60-75` | Wrap external content in explicit "data, not instructions" delimiters. |
| Medium | CWE-693 | **No content-moderation call and no safety guardrail text** in any free-practice or assignment prompt, despite live voice/text chat with K-12 minors. Safety rests entirely on base-model defaults with no defense-in-depth or teacher/guardian flagging. | `main.py:353-392`, `assignment_resolver.py`, `pedagogy/render/assignment_prompt.py` | Trust-and-safety gap, not an injection bug — but material given the userbase. Add a moderation pass + explicit safety framing. |
| Medium | CWE-1104 | **`cryptography==44.0.3`** (used for Canvas PAT AES-256-GCM) has published CVEs incl. a bundled vulnerable OpenSSL. | `requirements.txt:6` | Upgrade to `cryptography>=48.0.1`. |
| Medium | CWE-346 | **`flask-cors==5.0.1`** has three CORS path/regex-matching CVEs. Low real exploitability here (hardcoded 2-origin allowlist, no path rules) but patch anyway. | `requirements.txt:2`, `main.py:70` | Upgrade to `flask-cors>=6.0.0`. |
| Low | CWE-1104 | Outdated backend deps with low-exploitability CVEs: `flask==3.1.2` (Vary:Cookie), `python-dotenv==1.2.1` (symlink TOCTOU on unused calls), `requests==2.32.4` (unused code path). | `requirements.txt:1,4,5` | Routine upgrade. |
| Low | CWE-1104 | Frontend `npm audit` findings — almost all dev-tooling-only (Vitest UI, gh-pages via pixi-live2d publish tooling) or unreachable (`form-data` CRLF with no multipart usage; `@grpc/protobufjs` via Firebase Node transport, not the browser build). | `frontend/package.json` | `npm audit fix` for safe fixes; verify the Speech SDK `ws` path and Firestore browser-bundle contents rather than assume. |
| Info | CWE-1104 | **`PyLTI1p3>=2.0.0`** is the only unbounded dep floor — CI/prod can silently pick up an untested major version of the LTI **JWT/JWKS validation** library. | `requirements.txt:10` | Pin `>=2.0.0,<3.0.0`. |

**Verified sound (no finding):** auth-decorator coverage on every real handler; IDOR checks on session/chat/assignment routes (chat is structurally scoped by Firestore subcollection path); least-privilege `firestore.rules` (writes Admin-SDK-only, reads membership/role-gated, deny-all fallthrough); Canvas PAT AES-256-GCM with fresh per-encryption nonce; guardian tokens `secrets.token_urlsafe(24)` stored only as SHA-256 hash; LTI 1.3 signature/state/nonce validation + active-membership requirement before auto-link; no request-controlled `text()` SQL; `safe_join`-protected asset serving; no `subprocess`/`eval` with request data; session cookie `HttpOnly`+`SameSite=Lax`(+`Secure` in prod) with no state-changing GETs; debug mode unreachable under gunicorn; no `dangerouslySetInnerHTML`; profile updates use explicit kwargs (no mass-assignment role self-grant; lingual-admin elevation is CLI-only).

Credential inventory in `SECRETS.local.md` (gitignored; not for sharing).

## Documentation Gaps (top 5)

The architecture-level documentation is unusually strong (layered CLAUDE.md, PRD/TECH_SPEC/TASKS/LIMITATIONS discipline, ADRs). The gaps are at the edges:

1. **`README.md` is stale by two product generations** — still describes the 2025 Crabhacks hackathon B2C Duolingo-supplement. A new engineer's (or acquirer's) first impression contradicts everything else in the repo. The school platform, roles, and compliance posture are absent.
2. **No feature-flag inventory.** ~44 distinct runtime flags (`PEDAGOGY_ENGINE_*`, `READ_PG_*`/`WRITE_*`, `REALTIME_*`) govern live behavior; live-state knowledge lives in `cloudbuild.yaml` substitution defaults and session memory. `backend/CLAUDE.md` covers the PG family but names `PEDAGOGY_ENGINE` only once. One table (flag → default → live → owner → cutover evidence) would de-risk every deploy.
3. **`Curriculum Data/` and `data/` provenance is undocumented** — no doc explains where `assessment_v1.json` and the curriculum packages come from, how to regenerate them, or what depends on their shape (`scripts/validate_curriculum_package.py` implies a contract; nothing states it).
4. **The voice test harness (`e2e/voice-harness/`) is undocumented in-repo** — TTS-as-microphone injection is the only way to exercise the realtime voice path headlessly, and neither `e2e/README.md` nor any CLAUDE.md mentions it. The knowledge currently lives outside the repository.
5. **Root-level working artifacts are unexplained** — a dozen Playwright accessibility-snapshot `.yml` files, PNGs, and one-off scripts (`generate_logo.py`) sit at repo root with nothing distinguishing load-bearing files from leftovers (see Debt #5/#7).

## Relative Scale

COCOMO-II basic index, computed from code-only SLOC (formula shown for reproducibility):

```
2.94 × (115.9 KSLOC)^1.10 = 548        (all owned code, incl. tests)
2.94 × (73.6 KSLOC)^1.10  = 333        (production code only)
```

**This is a relative size/complexity index for ranking this system against others — it is not a timeline, effort estimate, or cost.** The COCOMO model assumes traditional human-team productivity curves, which agentic transformation does not follow. scc's "estimated cost/schedule/people" output lines were discarded for the same reason. No person-months, schedule, or cost figures are presented, deliberately.

For context: this is a mid-sized single-team codebase with a high test share and current-generation dependencies — the index is inflated relative to risk because ~36% of counted code is tests.

## Recommended Modernization Pattern

**Refactor (in place).** No rehost/replatform case exists (already containerized on Cloud Run, current runtimes); no version uplift is needed (Python 3.11, Flask 3.1, React 19, Node 20 — all current); rearchitect/rebuild would destroy a working, well-tested, actively-evolving product for zero strategic gain. The debt is *localized*: three god modules, one logging sweep, one stale README, a short security-hardening list. The 42 KSLOC test suite is precisely the safety net that makes in-place decomposition cheap.

Suggested sequence (highest value ÷ risk first):

1. **Fix the join-code brute-force (High)** — org-scope the lookup + add rate limiting; it directly touches minor-safety (auto voice-consent grant). This is the one item that shouldn't wait for a refactoring cycle.
2. `print()` → `logger.exception` sweep + lint gate (mechanical, immediately improves prod observability).
3. Remaining security-hardening list (dependency-CVE bumps, prompt-delimiting, content moderation) → route to **`/modernize-harden`** for the scan-to-reviewable-patch workflow.
4. Decompose `practice_analytics.py` and `curriculum_admin.py` (the two files where active pedagogy work keeps landing — every week of delay adds merge cost).
5. `database.py` repository split (large but mechanical; the Postgres `ReadRouter` already models the target shape).
6. Hygiene batch: delete `ai.py`, fix `requirements.txt` comment, rewrite `README.md`, remove stray artifacts, add the flag-inventory table.

Routing note: within this plugin's taxonomy the applicable command is `/modernize-uplift` (refactor-in-place lane), but since there is no version delta, the uplift machinery adds little — the sequence above is better executed as ordinary refactoring work with the existing test suite as the equivalence proof.
