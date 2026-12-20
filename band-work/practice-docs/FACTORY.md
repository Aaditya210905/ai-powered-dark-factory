# Toy Test operating notes

The original four seat instructions are in `mandates/`. The rehearsal exposed two configuration failures before any implementation could land.

| Seat | What happened during practice |
| --- | --- |
| f-coordinator | Antigravity ACP requested account verification again after sign-in and restart. It did not coordinate the implementation. |
| f-architect | Codex took both planning and coordination. It scoped the active specification and sent a requirement matrix and the complete task to the implementer. |
| f-implementer | The pinned Copilot model failed with `provider.no-route`. The running OpenCode session rejected the Auto alias. The session resumed with `opencode/hy4-flash-free`. |
| f-reviewer | OpenCode with `opencode/deepseek-v4.1-flash-free` independently checked the repository, Docker and harness readiness. |

The first human dispatch was at 09:06:45 UTC on 20 December 2026. The architect took the lead after the 09:12:09 UTC dispatch. The first full implementation assignment arrived at 09:15:04 UTC. These retries and interventions belong only to practice.

## Evidence from the rehearsal

| Stage | Revision | Evidence |
| --- | --- | --- |
| 1 | `5dd3a10` | Both isolated runs passed 8 API checks. The reviewer reported 51 independent checks passed. |
| 2 | `9fcd8be` | All 12 shipped checks passed. The reviewer rejected the page because a delayed initial read could overwrite a click result. |
| 2 | `675b099` | The implementer added a sequence check and a regression test. Two cases failed on the old script. All nine passed on the fix and the reviewer approved the new commit. |
| 3 | `5a683de` | All 14 shipped checks passed, including the two burst-concurrency tests. The stage 4 probe failed as expected. |

Antigravity later recovered. The coordinator resumed work and assigned stage 3. The architect's workspace ran out of credits before it could plan stage 4. Planning moved to the coordinator. This is why the clean run uses three seats.

For each stage the implementer commits in this repository and reports the full revision. The reviewer checks the committed revision and runs the official suites in Ubuntu. Review feedback goes back to the implementer for forward fixes. Only an approved folder is copied forward. Preserve every run's separate output under the sibling checks directory.

The room includes authentication links. Keep the original download local for checking and exclude this practice repository and its history from publication. Do not use a CLI message listing in place of the official full-session download.
