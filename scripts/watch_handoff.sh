#!/usr/bin/env bash
# Commander wake-up watcher: exits when origin/ws has pending handoff/to_claude files,
# or when the codex-status heartbeat branch has not moved for STALE_MIN minutes.
#   bash scripts/watch_handoff.sh <repo> [poll_s=120] [stale_min=150]
REPO="$1"; POLL="${2:-120}"; STALE_MIN="${3:-150}"
cd "$REPO" || exit 2
last_ws=""; last_hb=""; hb_changed=$(date +%s)
while true; do
  refs=$(timeout 60 git ls-remote origin refs/heads/ws refs/heads/codex-status 2>/dev/null)
  if [ -n "$refs" ]; then
    ws=$(awk '$2=="refs/heads/ws"{print $1}' <<<"$refs")
    hb=$(awk '$2=="refs/heads/codex-status"{print $1}' <<<"$refs")
    if [ "$hb" != "$last_hb" ]; then last_hb="$hb"; hb_changed=$(date +%s); fi
    # astra 1209-C: mark ws seen only after a successful fetch, so a failed fetch cannot hide a handoff
    if [ "$ws" != "$last_ws" ] && timeout 120 git fetch -q origin ws 2>/dev/null; then
      last_ws="$ws"
      pending=$(git ls-tree --name-only origin/ws handoff/to_claude/ 2>/dev/null | grep -v '/\.gitkeep$')
      if [ -n "$pending" ]; then
        echo "HANDOFF $(date '+%F %T') ws=${ws:0:8}"; echo "$pending"; exit 0
      fi
    fi
  fi
  # heartbeat age is checked on failed polls too
  age=$(( ($(date +%s) - hb_changed) / 60 ))
  if [ "$age" -ge "$STALE_MIN" ]; then
    echo "HEARTBEAT_STALE $(date '+%F %T') codex-status unchanged for ${age} min"; exit 0
  fi
  sleep "$POLL"
done
