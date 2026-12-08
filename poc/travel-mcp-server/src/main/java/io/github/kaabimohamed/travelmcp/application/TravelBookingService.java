package io.github.kaabimohamed.travelmcp.application;

import io.github.kaabimohamed.travelmcp.domain.BookingIntent;
import io.github.kaabimohamed.travelmcp.domain.BookingRequest;
import io.github.kaabimohamed.travelmcp.domain.BookingResult;
import io.github.kaabimohamed.travelmcp.domain.ErrorCode;
import io.github.kaabimohamed.travelmcp.domain.Offer;
import io.github.kaabimohamed.travelmcp.domain.RepriceQuote;
import io.github.kaabimohamed.travelmcp.domain.RepriceResult;
import io.github.kaabimohamed.travelmcp.domain.RepriceStatus;
import io.github.kaabimohamed.travelmcp.domain.SearchCriteria;
import io.github.kaabimohamed.travelmcp.domain.ToolException;
import io.github.kaabimohamed.travelmcp.port.ApprovalService;
import io.github.kaabimohamed.travelmcp.port.IdempotencyStore;
import io.github.kaabimohamed.travelmcp.port.OfferProvider;

import java.time.Clock;
import java.time.Duration;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.Executor;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;

/**
 * Cœur applicatif des trois outils. Aucune dépendance à Spring ni à MCP : l'adaptateur MCP ne fait que traduire.
 */
public final class TravelBookingService {

    private final OfferProvider offers;
    private final IdempotencyStore intents;
    private final ApprovalService approvals;
    private final Clock clock;
    private final Executor executor;
    private final Duration bookingTimeout;

    public TravelBookingService(OfferProvider offers, IdempotencyStore intents, ApprovalService approvals,
                                Clock clock, Executor executor, Duration bookingTimeout) {
        this.offers = offers;
        this.intents = intents;
        this.approvals = approvals;
        this.clock = clock;
        this.executor = executor;
        this.bookingTimeout = bookingTimeout;
    }

    // ---------------------------------------------------------------- search_offers (lecture seule)

    public List<Offer> searchOffers(SearchCriteria criteria) {
        List<Offer> found = offers.search(criteria);
        if (found.isEmpty()) {
            throw new ToolException(ErrorCode.NO_AVAILABILITY,
                    "Aucune offre de " + criteria.origin() + " vers " + criteria.destination() + " le " + criteria.departureDate());
        }
        return found.stream().limit(criteria.maxResults()).toList();
    }

    // ---------------------------------------------------------------- reprice_offer (lecture seule)

    public RepriceResult repriceOffer(String offerId) {
        if (offerId == null || offerId.isBlank()) {
            throw ToolException.invalid("offerId est obligatoire");
        }
        RepriceQuote quote = offers.reprice(offerId)
                .orElseThrow(() -> new ToolException(ErrorCode.OFFER_NOT_FOUND, "Offre inconnue : " + offerId));
        Offer offer = quote.offer();
        RepriceStatus status;
        if (offer.isExpiredAt(clock.instant())) {
            status = RepriceStatus.EXPIRED;
        } else if (!offer.totalPrice().sameAs(quote.previousPrice())) {
            // Un prix qui change est un résultat, pas une erreur : l'agent doit consulter le voyageur.
            status = RepriceStatus.PRICE_CHANGED;
        } else {
            status = RepriceStatus.CONFIRMED;
        }
        return new RepriceResult(status, offer.offerId(), offer.totalPrice(), quote.previousPrice(), offer.expiresAt(), null);
    }

    // ---------------------------------------------------------------- create_booking (écriture irréversible)

    public BookingResult createBooking(BookingRequest request) {
        String fingerprint = PayloadFingerprint.of(request);

        // 1. Clé déjà connue : on renvoie l'état connu, sans rien rejouer.
        var known = intents.find(request.idempotencyKey());
        if (known.isPresent()) {
            return resume(known.get(), fingerprint);
        }

        // 2. Nouvelle intention : revalider le prix avant de solliciter le voyageur.
        Offer current = currentOffer(request.offerId());
        if (!current.totalPrice().sameAs(request.expectedPrice())) {
            throw new ToolException(ErrorCode.PRICE_CHANGED, "Prix attendu " + request.expectedPrice().canonical()
                    + ", prix actuel " + current.totalPrice().canonical());
        }

        // 3. Insertion atomique : si un appel concurrent a gagné, on reprend son état.
        BookingIntent intent = BookingIntent.awaitingApproval(request, fingerprint, clock.instant());
        var winner = intents.insertIfAbsent(intent);
        if (winner.isPresent()) {
            return resume(winner.get(), fingerprint);
        }

        // 4. Demande d'approval hors du modèle, liée à (clé, empreinte).
        approvals.requestApproval(request.idempotencyKey(), fingerprint, summary(request, current));
        return BookingResult.pendingApproval(intent);
    }

    private BookingResult resume(BookingIntent intent, String fingerprint) {
        if (!intent.payloadFingerprint().equals(fingerprint)) {
            throw new ToolException(ErrorCode.IDEMPOTENCY_CONFLICT,
                    "La clé " + intent.idempotencyKey() + " a déjà servi pour un autre payload");
        }
        return switch (intent.state()) {
            case AWAITING_APPROVAL -> onApproval(intent);
            case IN_PROGRESS -> BookingResult.inProgress(intent);
            case CONFIRMED -> BookingResult.confirmed(intent);
            case FAILED -> throw new ToolException(intent.failure(),
                    "Échec déjà enregistré pour la clé " + intent.idempotencyKey());
        };
    }

    private BookingResult onApproval(BookingIntent intent) {
        return switch (approvals.statusOf(intent.idempotencyKey(), intent.payloadFingerprint())) {
            case PENDING -> BookingResult.pendingApproval(intent);
            case DENIED -> fail(intent, ErrorCode.APPROVAL_DENIED);
            case EXPIRED -> fail(intent, ErrorCode.APPROVAL_EXPIRED);
            case APPROVED -> execute(intent);
        };
    }

    private BookingResult fail(BookingIntent intent, ErrorCode code) {
        BookingIntent failed = intent.failed(code);
        if (!intents.replace(intent, failed)) {
            return resume(reload(intent), intent.payloadFingerprint());
        }
        throw new ToolException(code, "Intention " + intent.idempotencyKey() + " close : " + code);
    }

    /**
     * Exécute la réservation une seule fois. Le passage AWAITING_APPROVAL → IN_PROGRESS est un compare-and-set :
     * un seul appel démarre la réservation. Au-delà du timeout de l'outil, on rend la main en IN_PROGRESS.
     * En production, ce rôle revient à l'orchestrator (workflow Temporal avec workflowId = idempotency key).
     */
    private BookingResult execute(BookingIntent approved) {
        BookingIntent running = approved.inProgress();
        if (!intents.replace(approved, running)) {
            return resume(reload(approved), approved.payloadFingerprint());
        }
        CompletableFuture<BookingIntent> outcome = CompletableFuture
                .supplyAsync(() -> offers.book(running.request()), executor)
                .handle((pnr, error) -> {
                    BookingIntent end = error == null ? running.confirmed(pnr) : running.failed(codeOf(error));
                    intents.replace(running, end);
                    return end;
                });
        try {
            BookingIntent end = outcome.get(bookingTimeout.toMillis(), TimeUnit.MILLISECONDS);
            return resume(end, running.payloadFingerprint());
        } catch (TimeoutException e) {
            return BookingResult.inProgress(running);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            return BookingResult.inProgress(running);
        } catch (ExecutionException e) {
            throw new IllegalStateException("Erreur inattendue pendant la réservation", e.getCause());
        }
    }

    private Offer currentOffer(String offerId) {
        Offer offer = offers.reprice(offerId)
                .orElseThrow(() -> new ToolException(ErrorCode.OFFER_NOT_FOUND, "Offre inconnue : " + offerId))
                .offer();
        if (offer.isExpiredAt(clock.instant())) {
            throw new ToolException(ErrorCode.OFFER_EXPIRED, "Offre expirée : " + offerId);
        }
        return offer;
    }

    private BookingIntent reload(BookingIntent intent) {
        return intents.find(intent.idempotencyKey()).orElseThrow();
    }

    private static ErrorCode codeOf(Throwable error) {
        Throwable cause = error instanceof CompletionException && error.getCause() != null ? error.getCause() : error;
        return cause instanceof ToolException te ? te.code() : ErrorCode.BOOKING_FAILED;
    }

    private static String summary(BookingRequest request, Offer offer) {
        var first = offer.segments().get(0);
        return "Réserver " + first.from() + " → " + first.to() + " le " + first.date() + " (" + offer.fareFamily()
                + ") pour " + request.passengerIds().size() + " passager(s), " + request.expectedPrice().canonical();
    }
}
