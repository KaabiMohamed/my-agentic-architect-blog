#!/usr/bin/env bash
# Envoie des réservations à booking-service : environ 4 par demi-seconde pendant DUREE secondes,
# puis affiche le nombre de réponses par code HTTP (200 confirmée, 409 prix modifié, 500 erreur).
set -u
DUREE=${1:-120}
URL=${BOOKING_URL:-http://localhost:8081/bookings}
codes=$(mktemp)
fin=$((SECONDS + DUREE))
while [ $SECONDS -lt $fin ]; do
  for _ in 1 2 3 4; do
    offre="OF-$((RANDOM % 50))"
    curl -s -o /dev/null -w '%{http_code}\n' -X POST "$URL" \
      -H 'Content-Type: application/json' \
      -d "{\"offerId\":\"$offre\",\"expectedPrice\":420}" >> "$codes" &
  done
  wait
  sleep 0.5
done
echo "Réponses par code HTTP :"
sort "$codes" | uniq -c
rm -f "$codes"
