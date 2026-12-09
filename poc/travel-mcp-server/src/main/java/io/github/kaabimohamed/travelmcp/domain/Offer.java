package io.github.kaabimohamed.travelmcp.domain;

import java.time.Instant;
import java.util.List;

/** Offre réservable. Elle expire : le prix n'est garanti que jusqu'à {@code expiresAt}. */
public record Offer(String offerId, List<Segment> segments, Cabin cabin, String fareFamily, int passengers,
                    Money totalPrice, Instant expiresAt) {

    public Offer {
        segments = List.copyOf(segments);
    }

    public boolean isExpiredAt(Instant now) {
        return !now.isBefore(expiresAt);
    }

    public Offer withPrice(Money price) {
        return new Offer(offerId, segments, cabin, fareFamily, passengers, price, expiresAt);
    }

    public Offer withExpiresAt(Instant instant) {
        return new Offer(offerId, segments, cabin, fareFamily, passengers, totalPrice, instant);
    }
}
