#!/usr/bin/env bash
# Run in Ubuntu after Band finishes. Keep all evidence outside the submission.
set -euo pipefail
work=$(cd "$(dirname "$0")" && pwd)
checks="$work/checks"
case "${1:-}" in
  toy) repo="$work/toy-result" ;;
  exposure) repo="$work/exposure-run-03"; checks="$checks/exposure-run-03" ;;
  *) echo "Usage: bash verify.sh toy|exposure [published Git URL]" >&2; exit 2 ;;
esac
cd "$work/../starfield-buildathon-2026"
python=.venv/bin/python
mkdir -p "$checks"
exec 9>"$work/checks/verify.lock"
flock -n 9 || { echo "Another verification is active." >&2; exit 1; }
if [[ "$(git -C "$repo" rev-parse --show-toplevel)" != "$repo" ]]; then
  echo "Expected a separate result repository in $repo." >&2
  exit 1
fi
head=$(git -C "$repo" rev-parse HEAD)
if [[ -n "$(git -C "$repo" status --porcelain --untracked-files=normal)" ]]; then
  echo "Warning: the clone below verifies only committed files at $head." >&2
fi
run=$(mktemp -d "$checks/$1-verify-XXXXXXXX")
echo "Evidence directory: $run"
git clone --no-local -- "${2:-$repo}" "$run/clone"
test "$(git -C "$run/clone" rev-parse HEAD)" = "$head" || {
  echo "Clone and local HEAD differ. Check the remote and branch." >&2
  exit 1
}
echo "Verifying $head"
result=0
"$python" -m harness check "$run/clone" --track "$1" 2>&1 | tee "$run/layout.log" || result=1
"$python" -m harness run --repo "$run/clone" --track "$1" --all --mode isolated \
  --out "$run/isolated" 2>&1 | tee "$run/isolated.log" || result=1
"$python" - "$run/isolated/summary.json" <<'PY'
import json, sys
from pathlib import Path
summary = json.loads(Path(sys.argv[1]).read_text())
folders = summary["folders"]
if summary["track"] == "toy" and set(folders) != set("1234"):
    sys.exit("The full rehearsal requires four committed folders")
for n in range(1, max(map(int, folders), default=1) + 1):
    folder = folders.get(str(n), {})
    if not folder.get("claimed") or folder.get("highest_contiguous") != n:
        sys.exit(f"Stage {n} missing, unclaimed or has failing shipped checks")
print(f"All shipped suites passed through stage {len(folders)}.")
PY
exit "$result"
