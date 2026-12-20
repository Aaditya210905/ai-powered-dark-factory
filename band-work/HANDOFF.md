# Dark Factory Hackathon — Full Session Handoff

Generated: `2026-12-20 14:28 IST` (`08:58 UTC`)  
Deadline (verified directly from `https://starfieldlabs.ai/ai-hackathons/dark-factory-hackathon`): **`Mon, Dec 21, 2026, 17:00 UTC` (`22:30 IST` / `18:00 GMT+1`)** (~32 hours remaining).

---

## 1. Hackathon Summary (Verified from Live Page + Repo)

- **Event:** Starfield Labs × BAND — *Dark Factory Hackathon* (online, global, teams 1–6, free).
- **Prizes ($3,500 total — both pools open to all valid BAND entries):**
  - BAND prizes (top 3 overall): 1st `$750`, 2nd `$500`, 3rd `$250`
  - Starfield general prizes: 1st `$1,000`, 2nd `$600`, 3rd `$400`
  - Participation certificate for valid submissions.
- **Model policy:** **All models are allowed** (no open-weight-only lock, no disallowed models listed on the page). Open-weight models via API or local are emphasized, not required.
- **License rule:** Submissions must be original and **MIT-compliant**.
- **Required submission items (via Event Hub on Starfield Labs):**
  1. **Project title** (≤ 80 chars)
  2. **Summary** (≤ 280 chars)
  3. **PDF presentation** (1 file, ≤ 50 MB) — factory design, measured cost/time, a bad result caught & recovered, stage reached. (Does not replace `FACTORY.md`.)
  4. **YouTube video link** (≤ 5 min) — MUST show the **actual factory working in the Band Desktop room or Band console** (a handoff between seats + resulting output). Slideshow-only does not count.
  5. **Public GitHub repository** (separate from `starfield-buildathon-2026/`):
     ```text
     your-repo/
       README.md       team, track, and how to read this repo
       FACTORY.md      seats, setup, design choices, failed attempts, costs/time, failure handling
       mandates/       >= 3 .md files named after each Band seat (case/punctuation ignored);
                       each starts with Harness: and Model: (plus Effort:/Provider: recommended)
       room.json       unmodified Band Console "Download full session" (scope: "full")
                       OR room-1.json … room-4.json (one per stage — never mix with room.json)
       usage.json      python -m harness usage <WORKSPACE> --out <repo>/usage.json
       stage-1/        standalone service (Dockerfile, RUN.md, source) — gate 3
       stage-2/..4/    only completed contiguous stages; NO nested .git folders
     ```
- **Optional form fields:** Cover image, Technologies used.

---

## 2. Authoritative Rules & Scoring (`starfield-buildathon-2026/docs/participant-guide.md`)

### Four Disqualifying Gates (fail any one = NOT ranked)
1. **Roster & mandates:** ≥ 3 distinct Band Desktop seats in the room log, each with `mandates/<seat>.md` naming `Harness:` and `Model:`.
2. **Reciprocal `@handle` exchange:** Agent **text** messages (not tool echoes) between ≥ 2 of your own seats addressing each other by `@handle` (`@[[participant-id]]` in export), with a reply in **both directions**.
3. **`stage-1/` clean container:** Builds and serves `/health` from a clean container following `stage-1/RUN.md` (no outbound network at runtime).
4. **Generic mandates & spec-built code:** Mandates contain zero track vocabulary (`challenges/exposure/vocabulary.json` has 62 banned exact tokens — `harness check` checks them). Global `CLAUDE.md`, `AGENTS.md`, or loaded skills count as mandates. Code must be built to the spec, not the shipped tests.

Also fails `harness check`: missing layout files, nested `.git/` inside any `stage-N/`, wrong-track code, or credential-like strings anywhere (including `room.json`).

### Rubric
- **Exposure score — 30%:** 3 held quarters (90–180 simulated days) per stage via `challenges/exposure/test/held.py`. `0` = starting policy loss, grows toward `100` (capped at organizer mark), weighted `N/10` (Stage 1 = 10%, 2 = 20%, 3 = 30%, 4 = 40% → **Stages 3 & 4 = 70%**). Scaled by stage check pass rate (full at 100%, 0 at 50%). Any rule break, >1s request timeout, or `audit()` mismatch scores that quarter `0`.
- **Factory — 25%:** Generic, effective (progress across Stages 1–4 including unshipped tests), reusable (`FACTORY.md` + `mandates/`).
- **Agent Teamwork — 25%:** Distributed work (not 1 seat carrying 90%), meaningful review that changed output, full pasted spec+task in every delegated handoff, code traceable to room & git commits (never amend/rebase/squash!), and **autonomy** (in the submitted run, the dispatch is the ONLY human input — no steering, approvals, hints, reruns, or carried-over memory).
- **App — 20%:** Stage-2 `/dashboard` UI (coherent, presentation-ready, responsive, clear in all specified states, zero external assets, exact `data-testid`s) over maintainable code.
- **Tie-breaker:** Faster delivery time (first to last agent message timestamp in `room.json`).

### Critical Constraints
- **Hand-built code does NOT count.** Every line of `stage-N/` in `band-work/result` must come from Band Desktop seats collaborating in the room.
- **Shipped tests are only 3%–9% of the graded suite:** Stage 1: `3%`, Stage 2: `9%`, Stage 3: `8%`, Stage 4: `6%`. Build to the full specs (`challenges/exposure/spec/stage-1.md`…`stage-4.md`).
- **No overshooting / no peeking ahead:** Never open stage `N+1` spec until stage `N` is complete & frozen. Never modify an earlier stage folder after opening a later spec. A folder that passes 100% of the *next* stage's suite claims nothing.
- **Isolated runtime limits:** 2 vCPU, 3 GiB RAM, 60s startup, **no outbound network at runtime**, 1s/request timeout (10s for `/_test/reset` & `/_test/import`), disk survives ungraceful restarts.
- **Do NOT:** amend/rebase/squash git history, put secrets in any file, cycle multiple accounts on the same provider (ToS risk), or probe undocumented local app services.
- **Note on `usage.json`:** `harness usage` only reads `~/.claude*` and `~/.codex*` JSONL logs. For OpenCode & Antigravity seats, report model, tokens/time, and spend (`$0` free tier) in `FACTORY.md`.

---

## 3. Exposure Track Summary (for Human Reference — do NOT leak into `mandates/`)

- **Stage 1 (`stage-1.md`):** HTTP API only — teams, deployments (`criticality`, `windows`), releases (`MAJOR.MINOR.PATCH`), advisories (`ranges`, `severity`, `likelihood`, `exploited`), scans, exposures & immutable `fix_by` (`+7/+30/+90/+180`), daily patch plans (`slots`, 1/day), `Idempotency-Key` retries (surviving restarts, scoped to caller not token), `POST /tokens`, restart durability, `GET /_test/export` + `POST /_test/import`, `GET /exposures` (paginated), `GET /summary`. Weight: `criticality × severity × (10 if exploited_day <= d else 1) × (5 if d > fix_by else 1)`.
- **Stage 2 (`stage-2.md`):** 4 ecosystems (`plain`, `wren`, `heron`, `crane`) with distinct version syntaxes & equivalence/ordering; shared slot upgrades for non-`plain` packages upgrading to same version; `POST /yanks`; `POST /freezes`; stage-1→2 import; self-hosted `GET /dashboard` with exact `data-testid`s and zero external assets.
- **Stage 3 (`stage-3.md`):** Release `requires` (up to 10, same ecosystem); exposure `via` (top-level packages); atomic multi-package upgrade sets per deployment in plans (rule 3 & updated rule 4); time-travel `as_of` on `/exposures`, `/summary`, `/deployments/{id}`; stage-2→3 import.
- **Stage 4 (`stage-4.md`):** Advisory amendments & withdrawals (`409 withdrawn`); retroactive exploit flags (`since`, `409 before_publication`); moment-based exposure timeline (`fix_by` uses severity on day read); late scans (up to 14 days behind highest `day`); bitemporal `known` + `as_of`; accepted risk (`POST /acceptances`, weight=0 & not overdue while accepted, ignored by rule 4); upgrades teams may fail to execute; stage-3→4 import.

---

## 4. Local Environment (Already Set Up & Verified)

- **OS:** Windows + WSL2 `Ubuntu` (v2), **16 logical CPUs, 23.7 GB RAM, RTX 4050 Laptop GPU**
- **Git:** `2.50.1.windows.1` — global config: `Aaditya210905` / `aadityameghrajani05@gmail.com`
- **Windows Python:** `3.13.5`
- **WSL2 Ubuntu harness venv:** `/mnt/c/Users/aadit/Desktop/projects/dark_factory/starfield-buildathon-2026/.venv`
  - Docker inside WSL2: **`29.5.3`** (Docker Desktop WSL integration enabled + user added to `docker` group) ✅
  - Playwright inside `.venv`: **`1.63.0`** ✅
  - `python -m harness --help`: working ✅
- **WSL2 Harness Command Template (run one check at a time):**
  ```powershell
  wsl -d Ubuntu -- bash -lc "cd /mnt/c/Users/aadit/Desktop/projects/dark_factory/starfield-buildathon-2026 && source .venv/bin/activate && python -m harness run --track <track> --repo /mnt/c/Users/aadit/Desktop/projects/dark_factory/band-work/<repo> --stage <N> --out /mnt/c/Users/aadit/Desktop/projects/dark_factory/band-work/checks/<run-name>"
  ```
- **Installed CLIs:** `opencode v2.6.4`, `codex-cli 0.179.0`, `claude.exe`, `ollama.exe` (`gemma4:e4b` local), `node.exe`, `npm.ps1`.
- **Authenticated OpenCode providers (`opencode auth list`):** `Gemini API key`, `GitHub Copilot`, `Groq`, `Nvidia`, `OpenCode`, `OpenRouter` (user has multiple keys stored — recommended to stick to 1 account per provider, zero rotation).
- **Provider observations:**
  - `opencode/deepseek-v4.1-flash-free`: returned `OK` (reset on 2026-12-20; had capped on 2026-12-19 night).
  - `opencode/hy4-flash-free`: returned `OK` (shares OpenCode free daily cap with `deepseek-v4.1-flash-free`).
  - `github-copilot/auto` (routed to `mai-code-2-flash`): returned `OK` (higher quota than OpenCode free tier).
  - `nvidia/*`: very slow. `groq/*` & `google/*`: RPM limits. `openrouter/*:free`: 50 RPD.
  - `Gemini CLI ACP`: **retired** by Google for individuals ("migrate to Antigravity").
  - `Antigravity ACP`: **✓ Ready**, `Runtime check passed` (`Gemini Hydrogen`).
  - Band Desktop free-tier agent limit is **20 agents** (user deleted 4 old agents to create the 4 fresh `f-*` seats below).

---

## 5. Configured Band Desktop Factory (4 Seats, 4 Separate Quota Pools)

All 4 fresh seats are **created in Band Desktop** with `Personal Registry Access` enabled and `Working directory` currently set to `C:\Users\aadit\Desktop\projects\dark_factory\band-work\toy-result`:

| Seat Handle | Harness | Model | Effort | Provider / Quota Pool | Mandate File |
|---|---|---|---|---|---|
| `f-coordinator` | Antigravity ACP | `Gemini Hydrogen` | `low` | Antigravity | `band-work/mandates-template/f-coordinator.md` |
| `f-architect` | Codex | `gpt-5.6-luna` | `medium` | OpenAI / Codex | `band-work/mandates-template/f-architect.md` |
| `f-implementer` | OpenCode | `github-copilot/mai-code-2-flash` | `medium` | GitHub Copilot (via OpenCode) | `band-work/mandates-template/f-implementer.md` |
| `f-reviewer` | OpenCode | `opencode/deepseek-v4.1-flash-free` | *(verify if shown)* | OpenCode Zen (hosted free tier) | `band-work/mandates-template/f-reviewer.md` |

- **Vocabulary verification:** All 4 files in `band-work/mandates-template/` passed `harness.vocabulary` with **`TOTAL_VOCAB_HITS: 0`** against both `exposure` and `toy`.
- **Important:** Before running the real `exposure` submission, update each seat's `Working directory` in Band Desktop from `band-work\toy-result` to `band-work\result`, create a **fresh room**, verify any saved memory is empty, and copy `mandates-template/*.md` into `band-work/result/mandates/`.

---

## 6. Current Disk State

```text
C:\Users\aadit\Desktop\projects\dark_factory\
  starfield-buildathon-2026\          # official kickoff repo (unmodified; .venv inside)
  band-work\
    checks\                           # empty; for harness run --out dirs
    mandates-template\                # f-coordinator.md, f-architect.md, f-implementer.md, f-reviewer.md (0 vocab hits)
    result\stage-1\                   # empty; reserved for clean exposure dark-factory run (git not initialized yet)
    toy-result\                       # git initialized (branch: main); ready for Toy Test
      mandates\f-*.md                 # copied from mandates-template\
      stage-1\                        # seeded from scaffold\ (app.py, Dockerfile, passwords.py)
      .agents\skills\                 # NOTE: created automatically by agent runtime — check before copying/submitting!
      .gemini\skills\                 # NOTE: check what's inside; loaded skills count as mandates under hackathon rules!
```

---

## 7. Exact Remaining Steps (in Order)

1. **Toy Test room (created by user in Band Desktop, named `Toy Test`, containing `f-coordinator`, `f-architect`, `f-implementer`, `f-reviewer`):**
   - Dispatch this full 4-stage `toy` prompt (tagging `@f-coordinator` via autocomplete):
     ```text
     You are the coordinator for our 4-seat factory. Build all four stages of the toy track in order to verify our full factory loop (plan -> implement -> commit -> independent review -> harness check -> stage copy forward).

     Workspace root: C:\Users\aadit\Desktop\projects\dark_factory
     Result repository: C:\Users\aadit\Desktop\projects\dark_factory\band-work\toy-result
     Specs: C:\Users\aadit\Desktop\projects\dark_factory\starfield-buildathon-2026\challenges\toy\spec\stage-1.md through stage-4.md
     Target folders: stage-1/ (already seeded with scaffold files), then copy stage-1/ to stage-2/ and extend, copy stage-2/ to stage-3/ and extend, copy stage-3/ to stage-4/ and extend. Delete any nested .git directory if copied. Never edit an earlier stage once the next spec is opened. Read each stage's spec only when its stage begins.

     Seats in this room: @f-coordinator, @f-architect, @f-implementer, @f-reviewer.
     Include the complete task, absolute paths, and full current-stage specification in every delegated handoff (do not point seats to message IDs or tell them to read room history). Produce source files, Dockerfile, and RUN.md in each stage folder. Have @f-implementer commit inside the result repository and post the full 40-char commit SHA. Have @f-reviewer independently run the harness check via WSL2 Ubuntu (one check at a time, using a unique --out folder for every run):

     wsl -d Ubuntu -- bash -lc "cd /mnt/c/Users/aadit/Desktop/projects/dark_factory/starfield-buildathon-2026 && source .venv/bin/activate && python -m harness run --track toy --repo /mnt/c/Users/aadit/Desktop/projects/dark_factory/band-work/toy-result --stage <N> --out /mnt/c/Users/aadit/Desktop/projects/dark_factory/band-work/checks/toy-s<N>-01"

     For stage 4, run the final check with --mode isolated too. Stop after Stage 4 is verified and report the final outcome, commit SHA per stage, and any issues caught or recovered. Do not ask the human for input or approval.
     ```
2. **Audit Toy Test result:**
   - Download `Toy Test` full session from Band Console → `toy-result/room.json`, run `python -m harness check ../band-work/toy-result --track toy` and `python -m harness run --track toy --repo ../band-work/toy-result --all --mode isolated` (in WSL2).
   - Inspect `.agents/skills/` and `.gemini/skills/` to confirm no non-generic skills are auto-loaded.
   - Measure quota usage and fix any handoff/mandate friction before `exposure`.
3. **Prepare clean `exposure` dark-factory run:**
   - `git -C band-work/result init -b main` and copy final `mandates-template/*.md` → `band-work/result/mandates/`. (Do NOT copy `scaffold/` into `result/`.)
   - Update all 4 Band seats' `Working directory` to `C:\Users\aadit\Desktop\projects\dark_factory\band-work\result` and ensure empty memory.
   - Create a **brand-new room** (e.g. `Exposure`) and add all 4 seats.
   - Start **screen recording** (Band Desktop room/console) for the ≤ 5-min YouTube demo video.
   - Send ONE clean dispatch prompt tagging `@f-coordinator` pointing to `starfield-buildathon-2026\challenges\exposure\spec\stage-1.md` through `stage-4.md`, with Result repository `C:\Users\aadit\Desktop\projects\dark_factory\band-work\result`, the WSL2 `harness run --track exposure` command (and `--mode isolated` for final stage checks), and **zero steering after dispatch**.
4. **Package & verify submission on a fresh clone:**
   - Download full session from Band Console unchanged → `band-work/result/room.json` (scan for secrets; rotate & `[REDACTED]` only real leaks).
   - Run `python -m harness usage /mnt/c/Users/aadit/Desktop/projects/dark_factory/band-work/result --out /mnt/c/Users/aadit/Desktop/projects/dark_factory/band-work/result/usage.json` (note: OpenCode & Antigravity aren't auto-parsed, so document them + `$0` free tier in `FACTORY.md`).
   - Write `README.md`, `FACTORY.md`, and MIT `LICENSE`. Keep git history completely intact (no amend/rebase/squash).
   - Push to a **public GitHub repo**.
   - Clone fresh into a new folder and run:
     - `python -m harness check <clone> --track exposure`
     - `python -m harness run --track exposure --repo <clone> --all --mode isolated`
     - Manual `RUN.md` walkthrough + test `/dashboard` in browser.
5. **Finalize & submit before `Mon, Dec 21, 2026, 17:00 UTC` (`22:30 IST`):**
   - Upload ≤ 5-min YouTube video showing the Band Desktop room working, seat handoff, and resulting app.
   - Export PDF presentation (≤ 50 MB: factory design, costs/time, a bad result caught, stage reached).
   - Submit title (≤ 80 chars), summary (≤ 280 chars), public GitHub URL, YouTube URL, PDF in Starfield Event Hub.
