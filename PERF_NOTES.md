# PERF_NOTES.md — GreekΦωνή performance investigation

> Phase 0 baseline. Measure-before-change. All numbers captured 2026-06-04 against the
> running dev backend on `localhost:8000` (single uvicorn process).

## Environment at measurement time

- `GET /api/health` → `llm.provider = lm_studio`, `available = false` (LM Studio not running).
- `.env` is configured for **DeepSeek** (`LLM_PROVIDER=deepseek`, `DEEPSEEK_API_KEY` set,
  `deepseek-v4-flash`). The *running* process resolved to `lm_studio` and is currently down,
  so LLM calls fall back to deterministic banks. **This matters for interpretation:** with the
  intended DeepSeek config reachable, the Home greeting path makes a *real, token-spending*
  network call on every load.

---

## (a) Does Home trigger an LLM call?  — YES (by design), and it blocks on the LLM either way.

On mount, `CurriculumDashboard` (the Home screen) fires **5 backend calls**:

| # | Frontend call | Endpoint | Touches LLM? |
|---|---|---|---|
| 1 | `api.curriculumProgress()` | `GET /curriculum/current/progress` | No (deterministic) |
| 2 | `api.curriculumRecommendations()` | `GET /curriculum/current/recommendations` | No generation, **but calls `get_llm_status()`** |
| 3 | `api.dailyPlan()` | `GET /curriculum/current/daily-plan` | No (day-cached in `daily_plans`) |
| 4 | `api.curriculumSection('overview')` | `GET /curriculum/current/section/overview` | No (early-returns) |
| 5 | `api.homeGreeting()` | `GET /home/greeting` | **YES — calls the LLM every visit** |

`GET /home/greeting` → `pipeline/home.generate_home_question()` → `_call_lm_json(...)`. It is
*designed* to ask the model for a fresh greeting question on **every** Home load
(`backend/main.py:712`, `backend/pipeline/home.py:34`). Today it falls back to a static bank
only because LM Studio is down; with DeepSeek configured it spends tokens on each load.

**This violates invariant #1** (AI must never run on a read/render path). The greeting is the
one true LLM coupling on Home. The other read endpoints are already deterministic.

### Measured endpoint timings (single process, warm DB)

```
GET /curriculum/current/progress          0.21 s
GET /curriculum/current/recommendations   4.22 s   ← slow
GET /curriculum/current/daily-plan        0.20 s
GET /curriculum/current/section/overview  0.21 s
GET /home/greeting                        4.29 s   ← slow
GET /health                               4.23 s   ← slow
```

Because calls 1–5 run in parallel from the client, **wall-clock Home load ≈ 4.3 s**, gated by
the two slow endpoints.

### Root cause of the 4-second cost: `get_llm_status()` probes the down LLM, uncached

`pipeline/llm_client.get_llm_status()` (`llm_client.py:259`) does a live
`requests.get(lm_studio_url + "/v1/models", timeout=2)` **on every call, with no caching**.
With nothing listening on `localhost:1234`, the probe costs ~4 s wall-clock (Windows resolves
`localhost` to both `::1` and `127.0.0.1`, so the 2 s timeout is paid roughly twice).

Endpoints that call `get_llm_status()` pay this tax:
- `/curriculum/current/recommendations` (`curriculum_engine.py:389`)
- `/home/greeting` (inside the LLM attempt before fallback)
- `/health`
- non-`overview` `/section` (`curriculum_engine.py:419`)

Endpoints that **don't** call it (`/progress`, `/daily-plan`, `/section/overview`) return in
~0.2 s — confirming the probe, not aggregation, is the dominant cost.

When the LLM *is* reachable, the probe is fast but `/home/greeting` instead pays a full
generation round-trip + tokens. Either way, **Home is coupled to the LLM/network.**

### Secondary cost: redundant deterministic recomputation

`current_recommendations()` calls `current_progress()` **and** `get_daily_plan()` (which calls
`current_progress()` again on a cold day-cache). The client *also* calls
`curriculumProgress()` separately. Net: `current_progress()` runs ~3× per Home load. Each pass
is cheap (~0.2 s) versus the 4 s probe, but it is pure waste and the exact thing Phase 1's
"compute on write, serve from cache" removes.

---

## (b) Top render cost on hover / multiple-choice tap

> Note: captured by static analysis of component + CSS structure, not a live React Profiler
> trace (no interactive browser session available in this environment). A manual Profiler
> capture would confirm the magnitudes; the structural causes below are definitive.

### What is already correct (not the problem)

- **Hover animation is GPU-safe.** `.il-choice:hover` animates `transform: translateY(-1px)`
  + `border-color`/`background` only — no `width/height/top/left`, no layout thrash
  (`aegean-future.css:399–401`). Step transitions use framer-motion on `x`/`opacity`
  (transforms) — also composited.
- **No network on hover.** Tooltips/audio are not fetched on hover. `getOrFetchTTS()` is
  prefetched for every exercise when the lesson loads (`InteractiveLesson.jsx:189`), and
  `HearInline` only fetches on click.
- **No network on tap.** Multiple-choice checking is **100% client-side** — `check()` →
  `getCurrentCorrect()` compares `picked` to `current.answer` locally
  (`InteractiveLesson.jsx:250–264`). Attempts are aggregated and sent only once at lesson
  completion via `onComplete(word_results)`. So the laggy feel is **not** a round-trip.

### The actual top render cost

1. **Whole-subtree re-render on every interaction.** `picked`, `checked`, `speakScore`,
   `hearts` all live in the top-level `InteractiveLesson` component. A single option tap
   (`setPicked`) re-renders the entire lesson shell: `StepView` re-runs, **all** choice
   buttons re-render, `AnimatePresence` + the active `motion.div` re-evaluate, and `Feedback`
   re-renders. None of `StepView`, the choice buttons, or `HearInline` are wrapped in
   `React.memo`, and `setPicked` is an inline arrow recreated each render. For 4 options this
   is survivable but it is unnecessary work on the interaction hot path and is the single
   biggest structural cost — it scales badly and competes with the framer-motion animation
   frame.

2. **Feedback is gated behind a second tap, not instant.** Tapping an option only highlights
   it (`picked`); the learner must then press a separate **"Check"** button to see
   correct/incorrect. Duolingo-class feel = instant correctness on the tap itself. The data to
   do this is already on the client (`current.answer` / `choices`), so this is purely a UX/
   wiring gap, not a data-availability one.

3. **framer-motion `AnimatePresence mode="wait"`** re-mounts the step `motion.div` on every
   `questionIndex`/`checked` change keyed by `${roundIndex}-${questionIndex}`. Fine for step
   changes, but combined with the unmemoized subtree it means each tap pays mount/unmount +
   full re-render together.

---

## Phase 1 vs Phase 2 — where the wins are

- **Backend (Phase 1) is the big, certain win for the "Home feels slow" complaint:**
  the measured ~4.3 s is dominated by the uncached `get_llm_status()` LLM probe + the
  greeting's LLM coupling. Removing the LLM from the read path and serving a precomputed,
  in-memory snapshot takes Home from ~4.3 s → target <50 ms warm, and eliminates token waste.
- **Frontend (Phase 2) is the win for the "exercises feel laggy" complaint:** the interaction
  is already network-free and GPU-safe on hover, so the gains come from (i) instant on-tap
  feedback and (ii) memoizing options so a tap doesn't re-render the whole lesson. Preload +
  IndexedDB make warm reopen instant.

## Acceptance check (Phase 0)

- [x] (a) Whether Home triggers an LLM call: **Yes** — `GET /home/greeting` calls the LLM on
      every load (token-spending when the provider is reachable), and the read path additionally
      blocks ~4 s on the uncached `get_llm_status()` probe.
- [x] (b) Top render cost on hover/tap: **whole-`InteractiveLesson` re-render on every
      `setPicked`/`check`** (unmemoized `StepView` + choice buttons), plus feedback gated
      behind a second "Check" tap. Hover/tap themselves are already GPU-safe and network-free.

---

## Before numbers (to compare against after each phase)

| Metric | Before |
|---|---|
| Home wall-clock load (parallel calls) | **~4.3 s** |
| `GET /home/greeting` | 4.29 s (LLM-coupled) |
| `GET /curriculum/current/recommendations` | 4.22 s |
| `GET /health` | 4.23 s |
| `GET /curriculum/current/progress` | 0.21 s |
| LLM calls on Home load | **1** (greeting), + uncached status probes |
| MC feedback latency | gated behind 2nd "Check" tap; no round-trip |

---

## Phase 1 — AFTER (backend: deterministic cached snapshot + startup hydration)

**What changed**
- New `pipeline/learner_state.py`: in-memory Home snapshot singleton. Deterministic
  `build_snapshot()` (computes `current_progress` **once**), `hydrate()` at startup,
  `recompute_and_store()` compute-on-write, `get_snapshot()` O(1) memory read.
- New `learner_state` table (`database.py`) — a derived, rebuildable cache over the
  attempt/mastery tables; never authoritative.
- New `GET /api/home` returns the in-memory snapshot directly (level, section cards, weak
  concepts, review-due, due_count, graduation, Study Next, daily plan, greeting).
- Compute-on-write hook in `curriculum_engine.record_attempt()` (the single CEFR write
  chokepoint that media/learn-node/direct attempts all funnel through). Guarded — a snapshot
  failure never breaks attempt persistence; tables stay the source of truth.
- Startup hydration in `main.startup()` → `learner_state.hydrate()`. Single uvicorn worker
  with `--reload`; the startup hook re-warms the snapshot on every reload.
- Greeting is now **fully deterministic** (rotating bank, no LLM) — Home/`reload` spends 0
  tokens. `generate_home_question` (LLM path) is retained only for explicit/optional use and
  is no longer on any read path.
- `get_llm_status()` LM-Studio probe is now **stale-while-revalidate** (background refresh,
  30s TTL) — no request ever blocks on it. This alone removed the 4s tax from
  `/health` and `/recommendations`.

**Measured after**

| Metric | Before | After |
|---|---|---|
| `GET /api/home` handler (in-process, warm) | — | **0.0014 ms/call** (target <50 ms) ✓ |
| `GET /api/home` wall-clock (curl, localhost) | — | 0.21 s (≈ Windows localhost floor) |
| `GET /home/greeting` | 4.29 s (LLM-coupled) | **0.24 s, 0 tokens** ✓ |
| `GET /curriculum/current/recommendations` | 4.22 s | **0.22 s** ✓ |
| LLM calls on Home load | 1 + status probes | **0** ✓ |
| Cold start → first Home read | full recompute | **1.17 ms hydrate, 0 rebuilds** ✓ |
| Attempt write → Home reflects it | re-aggregate on next read | snapshot refreshed on write; reads never recompute ✓ |

> Note: the residual ~0.2 s on curl is a Windows localhost/uvicorn connection floor (every
> non-LLM endpoint shows it). True server-side handler cost for `/api/home` is ~1 µs.

**Tests** — `backend/tests/test_learner_state.py` (5 new): Home GET makes no LLM call;
greeting is deterministic; attempt-write updates the snapshot; startup hydrates from the
persisted snapshot **without** recompute; a stale (prior-day) snapshot is rebuilt. Full
backend suite: **144 passed** (139 prior + 5 new), 0 regressions.

**Deferred to Phase 2** — switching the React `CurriculumDashboard` from its 5 separate calls
to the single `GET /api/home` (lands with the Phase 2 preload/IndexedDB data-layer rework, to
avoid reworking the component + its 6 vitest cases twice). Home is already fast and token-free
today because the underlying endpoints are fixed.

---

## Phase 2 checkpoint - AFTER (frontend: snapshot read + instant MC feedback)

**What changed**
- `api.home()` added and `CurriculumDashboard` switched to the deterministic snapshot.
- Dashboard cache now stores the split snapshot payload (`progress`, recommendations,
  daily plan, greeting, overview section) so remounts stay instant.
- The Home dashboard test asserts that `api.home()` is called once and the old
  `curriculumProgress` / `curriculumRecommendations` / `dailyPlan` fan-out is not called.
- Multiple-choice options now check immediately on tap. The explicit `Check` button remains
  only for `speak` and `recall` exercises.
- `StepView` and `ChoiceButton` are memoized; option clicks use a stable callback, and the
  in-choice `Hear` button stops propagation so hearing a word does not select it.

**Measured / verified after**

| Metric | Before | After |
|---|---|---|
| Home frontend read fan-out | 5 backend calls | **1 snapshot call** (`GET /api/home`) |
| Home LLM calls from frontend | 1 greeting call on mount | **0** |
| MC feedback behavior | pick option, then press `Check` | **feedback appears on option tap** |
| MC network on tap | none | **none** (unchanged, now covered by test) |
| Frontend tests | 27 passed baseline | **28 passed** |
| Backend tests | 144 passed after Phase 1 | **144 passed** |
| Production build | - | **passes** (`npm run build`) |

**Browser verification note**
- The in-app Browser plugin was attempted, but its runtime failed before opening a tab
  (`windows sandbox failed: spawn setup refresh`). I verified with local endpoint timings,
  vitest interaction coverage, and a production Vite build instead.

**Remaining Phase 2 work**
- Add the Zustand + IndexedDB persisted path/node-state cache.
- Prefetch full lesson assets beyond the existing TTS prefetch pattern.
- Virtualize the Learn Path.
- Do a live browser Profiler/network capture once the Browser runtime is available again.
