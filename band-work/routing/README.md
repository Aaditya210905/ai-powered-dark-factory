# OpenCode fallback launcher

Band starts `opencode_acp.py` for the OpenCode implementer and reviewer on this Windows machine. The script runs the installed OpenCode ACP process and forwards the room protocol. It uses the existing OpenCode sign-ins and stores no prompts or credentials. Leave the launcher at the path saved in Band.

| Order | OpenCode model |
| --- | --- |
| Implementer primary | `nebius/deepseek-ai/DeepSeek-V4.1-Flash-1017-fast` |
| Reviewer primary | `opencode/deepseek-v4.1-flash-free` (OpenCode API / DeepSeek V4.1 Flash 1214 Free) |
| 1 | `tokenrouter/deepseek/deepseek-v4.1-flash-1214-free` |
| 2 | `github-copilot/auto` |
| 3 | `openrouter/nvidia/nemotron-3.5-lightning:free` |

The implementer and reviewer share three lock files under `band-work/checks/fallback-slots`. A busy fallback is skipped. A turn releases its slot when it finishes. The operating system also releases the lock when the launcher exits. The presence of a file alone does not indicate a busy slot. Native Codex and Antigravity sessions do not participate.

The launcher recognizes quota errors, HTTP 529 and the provider's "System is overloaded" message. It skips the affected model for the provider's retry interval, defaulting to 60 seconds. A missing backup route advances to the next available slot. Copilot Auto gets a second selection attempt after the account catalog loads. Authentication failures and cancellations go back to Band. After visible output, a permission request or a tool call, a capacity failure also goes back to Band to prevent duplicate edits. Only a new prompt during cooldown can switch models in that case. If all routes are unavailable, the turn fails.

Changing models sends the conversation context to the chosen provider. Keep sensitive data out of rooms. Copilot Auto may consume subscription quota. The short provider checks establish reachability at the time of the check only.

## Reproduction

Run `python -B band-work/routing/test_routing.py -v` from the project root for offline tests. The launcher uses only Python's standard library. It expects the npm installation under `%APPDATA%/npm/node_modules/@opencode/cli/bin/opencode.exe`.

To reproduce on another Windows machine, configure the OpenCode harness with the Python executable as the launch command and the absolute path to `opencode_acp.py` as the first launch argument. For the reviewer only, add `reviewer` as a second argument. Set each primary model as listed above and link the matching mandate. Keep this launcher outside the stage folders. Existing Band room sessions use their original launch settings.
