package io.github.kaabimohamed.travelmcp.adapter.out.memory;

import io.github.kaabimohamed.travelmcp.domain.BookingRequest;
import io.github.kaabimohamed.travelmcp.domain.Cabin;
import io.github.kaabimohamed.travelmcp.domain.ErrorCode;
import io.github.kaabimohamed.travelmcp.domain.Money;
import io.github.kaabimohamed.travelmcp.domain.Offer;
import io.github.kaabimohamed.travelmcp.domain.RepriceQuote;
import io.github.kaabimohamed.travelmcp.domain.SearchCriteria;
import io.github.kaabimohamed.travelmcp.domain.Segment;
import io.github.kaabimohamed.travelmcp.domain.ToolException;
import io.github.kaabimohamed.travelmcp.port.OfferProvider;

import java.math.BigDecimal;
import java.security.SecureRandom;
import java.time.Clock;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentMap;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * Fournisseur d'offres simulé, à la place d'un agrégateur GDS / NDC. Prix déterministes, durée de vie des offres
 * configurable, et des points d'injection pour les tests : changement de prix, expiration, lenteur de réservation.
 */
public class SimulatedOfferProvider implements OfferProvider {

    public static final String DECLINED_PAYMENT_METHOD = "pm_declined";

    private static final Set<String> AIRPORTS = Set.of(
            "CDG", "ORY", "NCE", "LYS", "MRS", "TLS", "BOD", "JFK", "LHR", "MAD", "BCN", "FCO", "AMS", "FRA", "LIS", "YUL");
    private static final List<String> FARE_FAMILIES = List.of("LIGHT", "STANDARD", "FLEX");
    private static final Map<Cabin, BigDecimal> CABIN_FACTOR = Map.of(
            Cabin.ECONOMY, BigDecimal.ONE, Cabin.PREMIUM, new BigDecimal("1.6"),
            Cabin.BUSINESS, new BigDecimal("3"), Cabin.FIRST, new BigDecimal("5"));
    private static final String PNR_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";

    /** Offre côté fournisseur : prix courant et dernier prix annoncé à l'agent. */
    private record Stored(Offer offer, Money quotedPrice) {
    }

    private final ConcurrentMap<String, Stored> offers = new ConcurrentHashMap<>();
    private final AtomicInteger bookingsCreated = new AtomicInteger();
    private final SecureRandom random = new SecureRandom();
    private final Clock clock;
    private final Duration offerTtl;
    private volatile Duration bookingDelay = Duration.ZERO;

    public SimulatedOfferProvider(Clock clock, Duration offerTtl) {
        this.clock = clock;
        this.offerTtl = offerTtl;
    }

    @Override
    public List<Offer> search(SearchCriteria c) {
        for (String code : List.of(c.origin(), c.destination())) {
            if (!AIRPORTS.contains(code)) {
                throw new ToolException(ErrorCode.INVALID_AIRPORT, "Aéroport inconnu du fournisseur simulé : " + code);
            }
        }
        if (c.origin().equals(c.destination())) {
            return List.of();
        }
        int base = 80 + Math.floorMod((c.origin() + c.destination() + c.departureDate()).hashCode(), 320);
        int flight = 1000 + Math.floorMod((c.origin() + c.destination()).hashCode(), 8000);
        List<Offer> result = new ArrayList<>();
        for (int i = 0; i < FARE_FAMILIES.size(); i++) {
            List<Segment> segments = new ArrayList<>();
            segments.add(new Segment("AF" + flight, c.origin(), c.destination(), c.departureDate()));
            if (c.returnDate() != null) {
                segments.add(new Segment("AF" + (flight + 1), c.destination(), c.origin(), c.returnDate()));
            }
            BigDecimal unit = BigDecimal.valueOf(base + 45L * i).multiply(CABIN_FACTOR.get(c.cabin()))
                    .multiply(BigDecimal.valueOf(segments.size()));
            Money total = new Money(unit.multiply(BigDecimal.valueOf(c.passengers())).setScale(2), "EUR");
            Offer offer = new Offer("off_" + UUID.randomUUID().toString().substring(0, 8), segments, c.cabin(),
                    FARE_FAMILIES.get(i), c.passengers(), total, clock.instant().plus(offerTtl));
            offers.put(offer.offerId(), new Stored(offer, total));
            result.add(offer);
        }
        return result;
    }

    @Override
    public Optional<RepriceQuote> reprice(String offerId) {
        // Atomique : on lit le dernier prix annoncé, puis le prix courant devient le prix annoncé.
        Money[] previous = new Money[1];
        Stored stored = offers.computeIfPresent(offerId, (id, s) -> {
            previous[0] = s.quotedPrice();
            return new Stored(s.offer(), s.offer().totalPrice());
        });
        return Optional.ofNullable(stored).map(s -> new RepriceQuote(s.offer(), previous[0]));
    }

    @Override
    public String book(BookingRequest request) {
        Stored stored = offers.get(request.offerId());
        if (stored == null) {
            throw new ToolException(ErrorCode.OFFER_NOT_FOUND, "Offre inconnue : " + request.offerId());
        }
        if (stored.offer().isExpiredAt(clock.instant())) {
            throw new ToolException(ErrorCode.OFFER_EXPIRED, "Offre expirée : " + request.offerId());
        }
        if (!stored.offer().totalPrice().sameAs(request.expectedPrice())) {
            throw new ToolException(ErrorCode.PRICE_CHANGED, "Le prix a changé depuis l'approval");
        }
        if (DECLINED_PAYMENT_METHOD.equals(request.paymentMethodId())) {
            throw new ToolException(ErrorCode.PAYMENT_DECLINED, "Paiement refusé par le PSP simulé");
        }
        pause(bookingDelay);
        bookingsCreated.incrementAndGet();
        return newPnr();
    }

    // ------------------------------------------------------------ points d'injection pour les tests et la démo

    public void changePrice(String offerId, Money newPrice) {
        offers.computeIfPresent(offerId, (id, s) -> new Stored(s.offer().withPrice(newPrice), s.quotedPrice()));
    }

    public void expire(String offerId) {
        offers.computeIfPresent(offerId, (id, s) -> new Stored(s.offer().withExpiresAt(clock.instant()), s.quotedPrice()));
    }

    public void setBookingDelay(Duration delay) {
        this.bookingDelay = delay;
    }

    public int bookingsCreated() {
        return bookingsCreated.get();
    }

    private String newPnr() {
        StringBuilder pnr = new StringBuilder(6);
        for (int i = 0; i < 6; i++) {
            pnr.append(PNR_ALPHABET.charAt(random.nextInt(PNR_ALPHABET.length())));
        }
        return pnr.toString();
    }

    private static void pause(Duration delay) {
        if (delay.isZero()) {
            return;
        }
        try {
            Thread.sleep(delay);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new ToolException(ErrorCode.UPSTREAM_TIMEOUT, "Réservation interrompue");
        }
    }
}
