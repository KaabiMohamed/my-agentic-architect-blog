package io.github.kaabimohamed.travelmcp.port;

import io.github.kaabimohamed.travelmcp.domain.BookingIntent;

import java.util.Optional;

/**
 * Port de l'idempotency store. En production : une table Postgres avec une contrainte d'unicité sur la clé.
 */
public interface IdempotencyStore {

    Optional<BookingIntent> find(String idempotencyKey);

    /**
     * Insère l'intention si la clé est libre. Renvoie l'intention déjà présente sinon (vide si l'insertion a eu lieu).
     * Atomique : deux appels concurrents avec la même clé ne créent qu'une intention.
     */
    Optional<BookingIntent> insertIfAbsent(BookingIntent intent);

    /** Compare-and-set : remplace {@code expected} par {@code updated} seulement si l'état stocké est encore {@code expected}. */
    boolean replace(BookingIntent expected, BookingIntent updated);
}
