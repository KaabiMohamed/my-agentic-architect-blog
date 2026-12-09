package io.github.kaabimohamed.travelmcp.adapter.out.memory;

import io.github.kaabimohamed.travelmcp.domain.BookingIntent;
import io.github.kaabimohamed.travelmcp.port.IdempotencyStore;

import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentMap;

/**
 * Idempotency store en mémoire. {@code putIfAbsent} et {@code replace(k, old, new)} de ConcurrentHashMap
 * jouent le rôle de la contrainte d'unicité et du UPDATE ... WHERE state = ? d'une table Postgres.
 * Pas de durée de rétention : en production, chaque ligne porte une date d'expiration.
 */
public class InMemoryIdempotencyStore implements IdempotencyStore {

    private final ConcurrentMap<String, BookingIntent> intents = new ConcurrentHashMap<>();

    @Override
    public Optional<BookingIntent> find(String idempotencyKey) {
        return Optional.ofNullable(intents.get(idempotencyKey));
    }

    @Override
    public Optional<BookingIntent> insertIfAbsent(BookingIntent intent) {
        return Optional.ofNullable(intents.putIfAbsent(intent.idempotencyKey(), intent));
    }

    @Override
    public boolean replace(BookingIntent expected, BookingIntent updated) {
        return intents.replace(expected.idempotencyKey(), expected, updated);
    }

    public int size() {
        return intents.size();
    }
}
