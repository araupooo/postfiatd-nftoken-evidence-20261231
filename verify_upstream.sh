#!/usr/bin/env bash
# Usage: bash verify_upstream.sh
set -euo pipefail
PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
URL="https://api.github.com/repos/postfiatorg/postfiatd/commits/${PIN}"
echo "checking ${URL}"
python3 - "${PIN}" "${URL}" <<'PYEOF'
import json, sys, urllib.request
pin, url = sys.argv[1], sys.argv[2]
req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
with urllib.request.urlopen(req, timeout=30) as resp:
    data = json.load(resp)
sha = data.get("sha", "")
print(f"api_sha={sha}")
print(f"pinned_sha={pin}")
if sha != pin:
    print("PIN MISMATCH"); sys.exit(1)
print("PIN OK")
PYEOF
