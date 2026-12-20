# Dark Factory run notes

## Exposure 03 dispatch

**Dark Factory - Exposure 03** (`765ca3a9-704f-4c10-a774-fb9ce387cc47`) uses `band-work/exposure-run-03` at setup commit `425d058`. All three agents were connected when the single kickoff was sent at 01:26:31 IST on December 21. Message `551b33a6-1f38-403a-a8fc-e2129e281082` matched the archived `exposure-dispatch-03.txt` after Band converted the coordinator mention. Never resend it. Keep monitoring read-only.

The coordinator uses Antigravity and reads its mandate at kickoff. The implementer and reviewer use OpenCode with their linked repository mandates and the [shared fallback launcher](routing/README.md). The reviewer uses OpenCode's own free DeepSeek 1214. TokenRouter is the first backup. Only this new reviewer's room session received explicit automatic approval, including shell requests. The reviewer template keeps its default approval policy. Check the saved session setting before dispatch and never extend this exception to another room without authorization.

From the project root, run `powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\band-work\status.ps1 -Track exposure`. Add `-LocalOnly` to skip Band. Reports are under `band-work/checks/exposure-run-03/`. Hourly issue checks now target Exposure 03 through December 21 at 22:30 IST or the final report. Band warned that some costs may appear unattributed. Preserve independent time and provider usage evidence.

## Earlier attempts

Preserve the December 20 checkout and the interrupted December 21 room `9bad0a44-91de-46b5-8b80-7457d68664d7`. The latter used `band-work/exposure-result` and `exposure-dispatch-next.txt`. It had manual approvals. Its stage commit `e59d03d` is separate from the new checkout. Do not replay either earlier dispatch. Pass the December 21 interrupted room ID to `status.ps1 -Track exposure -Room` to inspect that run.

Use these notes alongside the original HANDOFF.md. The event's participant guide in the kickoff directory is authoritative. Never give these notes or the earlier handoff to a competing seat. The earlier handoff contains future requirements.

## Repository boundaries

The original checkout tracked the practice scaffold in its parent repository. The live practice repository is now `band-work/toy-result`, with setup commit `04e941c`. Its edits can also appear in the parent status because the original files were already tracked there. Avoid staging the parent wholesale.

The separate `band-work/result` checkout belongs to the interrupted run. Only the Band implementer writes or commits stage content in the new repository. Keep practice, helper scripts, the kickoff package, check outputs and local runtime files out of the public repository.

## Rehearsal

Toy Test is the existing private room. Google verification interrupted the Antigravity coordinator. The architect took the lead and the OpenCode implementation route changed to Hy4. The original dispatch file documents the initial attempt. Never replay it into a running room. Never publish the Toy Test transcript because it contains sign-in links.

From the project root in PowerShell, run `& .\band-work\status.ps1` for a read-only summary. A current page is only a recent sample. A room listing cannot replace the official export. Read a report only once its state is completed. Require a matching full revision and a separate reviewer verdict before freezing a folder.

## Interrupted run

Exposure room `af184e30-d677-4c5e-a1ec-f06823e6d04a` was dispatched on December 20 at 14:07:05 UTC (19:37 IST). The owner account sent message `309e5396-91e0-42ee-bbde-1616cdb9cc22` to the coordinator. The room owner is the coordinator and the human is a member. All three seats reported ready in fresh Antigravity sessions using `gemini-4-hydrogen` in the result checkout at `ea3a2ec`.

The file `exposure-dispatch.txt` is an archive of the single dispatch. Do not resend it. The earlier Toy stage 4 re-review remains pending after the practice provider hit its daily limit. The original stage 4 report covers `e474d2f`. The later fix `a661f49` is unverified.

## After the new run

After completion download the full session from the Band console. Preserve its bytes and inspect it locally for secrets before staging it. From the kickoff directory on Windows run `python -X utf8 -m harness usage ../band-work/exposure-run-03 --out ../band-work/exposure-run-03/usage.json`. Check the listed sessions and exclude unrelated ones. Antigravity and OpenCode are outside this collector's coverage. Record their actual time and spend separately.

Once the room has finished and all container checks have stopped, run `wsl.exe -d Ubuntu -- bash band-work/verify.sh toy` or `wsl.exe -d Ubuntu -- bash band-work/verify.sh exposure` from the project root. The script clones committed files into a unique checks directory. Supply the public Git URL as the second argument after publication to verify the remote revision. A clean run still requires a manual RUN.md walkthrough and browser review.
