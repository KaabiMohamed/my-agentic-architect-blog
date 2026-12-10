#!/usr/bin/env bash
# Arrête les trois services Java démarrés par lancer.sh.
cd "$(dirname "$0")"
for f in logs/*.pid; do
  [ -f "$f" ] && kill "$(cat "$f")" 2>/dev/null && rm -f "$f"
done
echo "Services arrêtés. Pour le backend : docker compose down"
