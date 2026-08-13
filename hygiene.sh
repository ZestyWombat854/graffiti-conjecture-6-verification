#!/usr/bin/env bash
# hygiene.sh — scan this bundle for escape hatches and portability hazards.
#
# Word-bounded, case-sensitive. Checks, per the producing run's playbook:
#   1. placeholder/stub markers and dynamic execution in the checker
#      (eval, exec, __import__, TODO, FIXME, XXX);
#   2. network imports — the checker must run fully offline
#      (urllib, requests, socket, http);
#   3. hardcoded absolute paths from any producing machine (/Users/, /home/).
#
# Exclusions, and why:
#   - hygiene.sh itself: names the words it scans for (mention, not use);
#   - README.md and CLAIMS.md: discuss the scan and quote the checker's
#     documentation (mention, not use);
#   - source/*.pdf: opaque third-party binaries, pinned by hash in
#     PROVENANCE.md — not code, not scanned for words.
#
# Exit 0 iff every count is 0.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

fail=0
scan() {
  local label="$1"; shift
  local hits
  hits=$(grep -rnEw "$1" code/ results/ requirements.txt 2>/dev/null || true)
  if [ -n "$hits" ]; then
    echo "FAIL [$label]:"; echo "$hits"; fail=1
  else
    echo "ok   [$label]: 0 occurrences"
  fi
}

scan "dynamic-exec/stubs" 'eval|exec|__import__|TODO|FIXME|XXX'
scan "network-imports"    'urllib|requests|socket|http'
hits=$(grep -rn "/Users/\|/home/" code/ results/ source/PROVENANCE.md README.md CLAIMS.md 2>/dev/null || true)
if [ -n "$hits" ]; then echo "FAIL [absolute-paths]:"; echo "$hits"; fail=1; else echo "ok   [absolute-paths]: 0 occurrences"; fi

if [ "$fail" -eq 0 ]; then echo "== HYGIENE CLEAN =="; else echo "== NOT CLEAN =="; exit 1; fi
