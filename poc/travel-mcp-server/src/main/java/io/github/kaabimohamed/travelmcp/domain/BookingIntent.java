package io.github.kaabimohamed.travelmcp.domain;

import java.time.Instant;

/**
 * Intention de réserver, indexée par l'idempotency key. C'est la ligne de l'idempotency store :
 * clé, empreinte du payload, état, résultat (PNR) ou code d'échec.
 * Immuable : chaque transition produit une nouvelle instance, ce qui permet un compare-and-set dans le store.
 */
public record BookingIntent(String idempotencyKey, String payloadFingerprint, BookingRequest request,
                            IntentState state, String pnr, ErrorCode failure, Instant createdAt) {

    public static BookingIntent awaitingApproval(BookingRequest request, String fingerprint, Instant now) {
        return new BookingIntent(request.idempotencyKey(), fingerprint, request, IntentState.AWAITING_APPROVAL,
                null, null, now);
    }

    public BookingIntent inProgress() {
        return new BookingIntent(idempotencyKey, payloadFingerprint, request, IntentState.IN_PROGRESS, null, null, createdAt);
    }

    public BookingIntent confirmed(String newPnr) {
        return new BookingIntent(idempotencyKey, payloadFingerprint, request, IntentState.CONFIRMED, newPnr, null, createdAt);
    }

    public BookingIntent failed(ErrorCode code) {
        return new BookingIntent(idempotencyKey, payloadFingerprint, request, IntentState.FAILED, null, code, createdAt);
    }
}
