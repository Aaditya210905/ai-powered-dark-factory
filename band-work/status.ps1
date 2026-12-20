param([ValidateSet('toy', 'exposure')][string]$Track = 'toy', [guid]$Room, [switch]$LocalOnly)

# Read-only. Do not echo room text, provider logs, or sign-in links.
$ErrorActionPreference = 'Stop'
$checks = Join-Path $PSScriptRoot 'checks'
if ($Track -eq 'toy') {
    $repo = Join-Path $PSScriptRoot 'toy-result'
    if (!$Room) { $Room = '914659f1-2c67-4a89-8d0c-aafadfa83ee8' }
} else {
    if (!$Room) { $Room = '765ca3a9-704f-4c10-a774-fb9ce387cc47' }
    $folder = switch ($Room.ToString()) {
        '765ca3a9-704f-4c10-a774-fb9ce387cc47' { 'exposure-run-03' }
        '9bad0a44-91de-46b5-8b80-7457d68664d7' { 'exposure-result' }
        default { throw 'Unknown Exposure room. Check the room-to-repository mapping before monitoring.' }
    }
    $repo = Join-Path $PSScriptRoot $folder
    $checks = Join-Path $checks $folder
}
if (!(Test-Path -LiteralPath "$repo/.git" -PathType Container)) { throw "Missing independent repository in $repo" }
Write-Output "Workspace $repo"
git -C $repo status --short --branch
if ($LASTEXITCODE -ne 0) { throw "Cannot inspect $repo" }
git -C $repo rev-parse --verify --quiet HEAD
if ($LASTEXITCODE -eq 0) { git -C $repo log -6 --format='%h %ci %s' }

function Read-StageReport($Directory, $Name) {
    $report = Join-Path $Directory 'report.json'
    if (!(Test-Path -LiteralPath $report -PathType Leaf)) { return }
    try {
        $data = Get-Content -LiteralPath $report -Raw -Encoding utf8 | ConvertFrom-Json
    } catch {
        Write-Warning "Cannot read report for $Name yet."
        return
    }
    $passed = if ($data.state -eq 'completed') { $data.highest_contiguous }
    [pscustomobject]@{
        Run = $Name
        Mode = $data.mode
        State = $data.state
        Claimed = $data.claimed_stage
        PassedThrough = $passed
        Revision = $data.revision
    }
}

if (Test-Path -LiteralPath $checks -PathType Container) {
    Get-ChildItem -LiteralPath $checks -Directory -Filter "$Track-*" |
        Sort-Object LastWriteTime | ForEach-Object {
            $run = $_
            Read-StageReport $run.FullName $run.Name
            if ($run.Name -like "$Track-verify-*") {
                foreach ($stage in 1..4) {
                    Read-StageReport (Join-Path $run.FullName "isolated/stage-$stage") "$($run.Name)/stage-$stage"
                }
            }
        } | Format-Table -AutoSize
}

if ($LocalOnly) { return }
$page = band room messages $Room --json | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or !$page) { throw 'Band message page unavailable' }
Write-Output 'Latest activity per seat on the current page (UTC)'
$page.messages | Where-Object { $_.sender_type -eq 'Agent' } |
    Group-Object sender_name | ForEach-Object {
        $last = $_.Group | Sort-Object inserted_at | Select-Object -Last 1
        [pscustomobject]@{
            Seat = $_.Name
            LastEvent = $last.inserted_at
            Type = $last.message_type
            Messages = @($_.Group | Where-Object message_type -eq text).Count
            Errors = @($_.Group | Where-Object {
                $_.message_type -eq 'error' -or
                ($_.message_type -eq 'task' -and $_.content -match '^error:') -or
                ($_.message_type -eq 'text' -and $_.content -match 'Verify your account to continue')
            }).Count
        }
    } | Format-Table -AutoSize
