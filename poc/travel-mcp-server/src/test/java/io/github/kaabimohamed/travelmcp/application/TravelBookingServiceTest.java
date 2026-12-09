package io.github.kaabimohamed.travelmcp.application;

import io.github.kaabimohamed.travelmcp.MutableClock;
import io.github.kaabimohamed.travelmcp.adapter.out.memory.InMemoryIdempotencyStore;
import io.github.kaabimohamed.travelmcp.adapter.out.memory.SimulatedApprovalService;
import io.github.kaabimohamed.travelmcp.adapter.out.memory.SimulatedOfferProvider;
import io.github.kaabimohamed.travelmcp.domain.BookingRequest;
import io.github.kaabimohamed.travelmcp.domain.BookingResult;
import io.github.kaabimohamed.travelmcp.domain.BookingStatus;
import io.github.kaabimohamed.travelmcp.domain.Cabin;
import io.github.kaabimohamed.travelmcp.domain.ErrorCode;
import io.github.kaabimohamed.travelmcp.domain.Money;
import io.github.kaabimohamed.travelmcp.domain.Offer;
import io.github.kaabimohamed.travelmcp.domain.RepriceResult;
import io.github.kaabimohamed.travelmcp.domain.RepriceStatus;
import io.github.kaabimohamed.travelmcp.domain.SearchCriteria;
import io.github.kaabimohamed.travelmcp.domain.ToolException;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.function.Executable;

import java.math.BigDecimal;
import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.Callable;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.stream.Collectors;

import static org.assertj.core.api.Assertions.assertThat;
import static org.junit.jupiter.api.Assertions.assertThrows;

class TravelBookingServiceTest {

    private static final LocalDate DEPARTURE = LocalDate.of(2027, 3, 12);

    private MutableClock clock;
    private SimulatedOfferProvider provider;
    private InMemoryIdempotencyStore store;
    private SimulatedApprovalService approvals;
    private ExecutorService executor;
    private TravelBookingService service;

    @BeforeEach
    void setUp() {
        clock = new MutableClock(Instant.parse("2027-01-15T09:00:00Z"));
        provider = new SimulatedOfferProvider(clock, Duration.ofMinutes(15));
        store = new InMemoryIdempotencyStore();
        approvals = new SimulatedApprovalService(clock, Duration.ofMinutes(15));
        executor = Executors.newVirtualThreadPerTaskExecutor();
        service = new TravelBookingService(provider, store, approvals, clock, executor, Duration.ofSeconds(5));
    }

    @AfterEach
    void tearDown() {
        executor.close();
    }

    // ------------------------------------------------------------------ helpers

    private Offer anOffer() {
        return service.searchOffers(new SearchCriteria("CDG", "JFK", DEPARTURE, null, 1, Cabin.ECONOMY, 5)).get(0);
    }

    private static BookingRequest bookingOf(Offer offer, String key) {
        return new BookingRequest(offer.offerId(), offer.totalPrice(), List.of("pax_1"), "pm_visa_1", key);
    }

    private static String newKey() {
        return UUID.randomUUID().toString();
    }

    private static ToolException assertToolError(ErrorCode expected, Executable call) {
        ToolException error = assertThrows(ToolException.class, call);
        assertThat(error.code()).isEqualTo(expected);
        return error;
    }

    // ------------------------------------------------------------------ search_offers

    @Nested
    @DisplayName("search_offers")
    class Search {

        @Test
        void renvoie_au_plus_maxResults_offres_avec_expiresAt() {
            var offers = service.searchOffers(new SearchCriteria("CDG", "JFK", DEPARTURE, null, 2, Cabin.ECONOMY, 2));
            assertThat(offers).hasSize(2).allSatisfy(o -> assertThat(o.expiresAt()).isAfter(clock.instant()));
        }

        @Test
        void aeroport_inconnu_donne_INVALID_AIRPORT_non_retryable() {
            var error = assertToolError(ErrorCode.INVALID_AIRPORT, () -> service.searchOffers(
                    new SearchCriteria("CDG", "XXX", DEPARTURE, null, 1, Cabin.ECONOMY, 5)));
            assertThat(error.code().retryable()).isFalse();
        }

        @Test
        void code_IATA_mal_forme_est_rejete_par_la_validation_serveur() {
            assertToolError(ErrorCode.INVALID_ARGUMENT,
                    () -> new SearchCriteria("Paris", "JFK", DEPARTURE, null, 1, Cabin.ECONOMY, 5));
        }
    }

    // ------------------------------------------------------------------ reprice_offer

    @Nested
    @DisplayName("reprice_offer")
    class Reprice {

        @Test
        void prix_inchange_donne_CONFIRMED() {
            Offer offer = anOffer();
            assertThat(service.repriceOffer(offer.offerId()).status()).isEqualTo(RepriceStatus.CONFIRMED);
        }

        @Test
        void prix_modifie_sort_en_status_PRICE_CHANGED_et_non_en_erreur() {
            Offer offer = anOffer();
            Money newPrice = new Money(offer.totalPrice().amount().add(new BigDecimal("37")), "EUR");
            provider.changePrice(offer.offerId(), newPrice);

            RepriceResult result = service.repriceOffer(offer.offerId());

            assertThat(result.status()).isEqualTo(RepriceStatus.PRICE_CHANGED);
            assertThat(result.price()).isEqualTo(newPrice);
            assertThat(result.previousPrice()).isEqualTo(offer.totalPrice());
            // Le nouveau prix a été présenté : une seconde revalidation le confirme.
            assertThat(service.repriceOffer(offer.offerId()).status()).isEqualTo(RepriceStatus.CONFIRMED);
        }

        @Test
        void offre_expiree_donne_EXPIRED() {
            Offer offer = anOffer();
            clock.advance(Duration.ofMinutes(16));
            assertThat(service.repriceOffer(offer.offerId()).status()).isEqualTo(RepriceStatus.EXPIRED);
        }

        @Test
        void offre_inconnue_donne_OFFER_NOT_FOUND() {
            assertToolError(ErrorCode.OFFER_NOT_FOUND, () -> service.repriceOffer("off_inconnue"));
        }
    }

    // ------------------------------------------------------------------ create_booking

    @Nested
    @DisplayName("create_booking")
    class CreateBooking {

        @Test
        void premier_appel_renvoie_PENDING_APPROVAL_sans_rien_reserver() {
            Offer offer = anOffer();

            BookingResult result = service.createBooking(bookingOf(offer, newKey()));

            assertThat(result.status()).isEqualTo(BookingStatus.PENDING_APPROVAL);
            assertThat(result.pnr()).isNull();
            assertThat(approvals.requestCount()).isEqualTo(1);
            assertThat(provider.bookingsCreated()).isZero();
        }

        @Test
        void rappel_avant_approval_reste_PENDING_APPROVAL_sans_nouvelle_demande() {
            Offer offer = anOffer();
            String key = newKey();
            service.createBooking(bookingOf(offer, key));

            assertThat(service.createBooking(bookingOf(offer, key)).status()).isEqualTo(BookingStatus.PENDING_APPROVAL);
            assertThat(approvals.requestCount()).isEqualTo(1);
            assertThat(provider.bookingsCreated()).isZero();
        }

        @Test
        void meme_cle_apres_approval_renvoie_CONFIRMED_avec_un_PNR() {
            Offer offer = anOffer();
            String key = newKey();
            service.createBooking(bookingOf(offer, key));

            approvals.approve(key);
            BookingResult result = service.createBooking(bookingOf(offer, key));

            assertThat(result.status()).isEqualTo(BookingStatus.CONFIRMED);
            assertThat(result.pnr()).matches("[A-Z0-9]{6}");
            assertThat(provider.bookingsCreated()).isEqualTo(1);
        }

        @Test
        void meme_cle_autre_payload_donne_IDEMPOTENCY_CONFLICT() {
            Offer offer = anOffer();
            String key = newKey();
            service.createBooking(bookingOf(offer, key));

            var otherPayload = new BookingRequest(offer.offerId(), offer.totalPrice(), List.of("pax_1", "pax_2"),
                    "pm_visa_1", key);

            var error = assertToolError(ErrorCode.IDEMPOTENCY_CONFLICT, () -> service.createBooking(otherPayload));
            assertThat(error.code().retryable()).isFalse();
            assertThat(store.size()).isEqualTo(1);
        }

        @Test
        void rappel_apres_succes_renvoie_le_meme_resultat_et_une_seule_reservation() {
            Offer offer = anOffer();
            String key = newKey();
            service.createBooking(bookingOf(offer, key));
            approvals.approve(key);
            BookingResult first = service.createBooking(bookingOf(offer, key));

            BookingResult replay = service.createBooking(bookingOf(offer, key));
            BookingResult replayAgain = service.createBooking(bookingOf(offer, key));

            assertThat(replay).isEqualTo(first);
            assertThat(replayAgain).isEqualTo(first);
            assertThat(provider.bookingsCreated()).isEqualTo(1);
        }

        @Test
        void expectedPrice_different_du_prix_reel_donne_PRICE_CHANGED() {
            Offer offer = anOffer();
            Money staleness = new Money(offer.totalPrice().amount().subtract(BigDecimal.TEN), "EUR");
            var request = new BookingRequest(offer.offerId(), staleness, List.of("pax_1"), "pm_visa_1", newKey());

            assertToolError(ErrorCode.PRICE_CHANGED, () -> service.createBooking(request));
            // Rien n'est engagé : ni intention, ni demande d'approval, ni réservation.
            assertThat(store.size()).isZero();
            assertThat(approvals.requestCount()).isZero();
            assertThat(provider.bookingsCreated()).isZero();
        }

        @Test
        void prix_modifie_entre_approval_et_reservation_donne_PRICE_CHANGED_sans_debit() {
            Offer offer = anOffer();
            String key = newKey();
            service.createBooking(bookingOf(offer, key));
            approvals.approve(key);
            provider.changePrice(offer.offerId(), new Money(offer.totalPrice().amount().add(BigDecimal.ONE), "EUR"));

            assertToolError(ErrorCode.PRICE_CHANGED, () -> service.createBooking(bookingOf(offer, key)));
            // L'échec est mémorisé : le rappel avec la même clé renvoie la même erreur.
            assertToolError(ErrorCode.PRICE_CHANGED, () -> service.createBooking(bookingOf(offer, key)));
            assertThat(provider.bookingsCreated()).isZero();
        }

        @Test
        void montant_ecrit_differemment_et_passagers_dans_un_autre_ordre_ne_sont_pas_un_conflit() {
            Offer offer = anOffer();
            String key = newKey();
            service.createBooking(new BookingRequest(offer.offerId(), offer.totalPrice(), List.of("pax_1", "pax_2"),
                    "pm_visa_1", key));
            var samePayload = new BookingRequest(offer.offerId(),
                    new Money(offer.totalPrice().amount().setScale(4), "EUR"), List.of("pax_2", "pax_1"), "pm_visa_1", key);

            assertThat(service.createBooking(samePayload).status()).isEqualTo(BookingStatus.PENDING_APPROVAL);
        }

        @Test
        void approval_refusee_donne_APPROVAL_DENIED_et_rien_n_est_reserve() {
            Offer offer = anOffer();
            String key = newKey();
            service.createBooking(bookingOf(offer, key));
            approvals.deny(key);

            assertToolError(ErrorCode.APPROVAL_DENIED, () -> service.createBooking(bookingOf(offer, key)));
            assertToolError(ErrorCode.APPROVAL_DENIED, () -> service.createBooking(bookingOf(offer, key)));
            assertThat(provider.bookingsCreated()).isZero();
        }

        @Test
        void approval_jamais_donnee_donne_APPROVAL_EXPIRED() {
            Offer offer = anOffer();
            String key = newKey();
            service.createBooking(bookingOf(offer, key));
            clock.advance(Duration.ofMinutes(16));

            assertThat(approvals.approve(key)).as("une approval expirée ne peut plus être donnée").isFalse();
            assertToolError(ErrorCode.APPROVAL_EXPIRED, () -> service.createBooking(bookingOf(offer, key)));
        }

        @Test
        void paiement_refuse_donne_PAYMENT_DECLINED() {
            Offer offer = anOffer();
            String key = newKey();
            var request = new BookingRequest(offer.offerId(), offer.totalPrice(), List.of("pax_1"),
                    SimulatedOfferProvider.DECLINED_PAYMENT_METHOD, key);
            service.createBooking(request);
            approvals.approve(key);

            assertToolError(ErrorCode.PAYMENT_DECLINED, () -> service.createBooking(request));
        }

        @Test
        void offre_expiree_donne_OFFER_EXPIRED() {
            Offer offer = anOffer();
            provider.expire(offer.offerId());
            assertToolError(ErrorCode.OFFER_EXPIRED, () -> service.createBooking(bookingOf(offer, newKey())));
        }

        @Test
        void idempotencyKey_qui_n_est_pas_un_UUID_est_rejetee() {
            Offer offer = anOffer();
            assertToolError(ErrorCode.INVALID_ARGUMENT, () -> bookingOf(offer, "retry-1"));
        }
    }

    // ------------------------------------------------------------------ IN_PROGRESS et concurrence

    @Nested
    @DisplayName("create_booking au-delà du timeout et en concurrence")
    class InProgressAndConcurrency {

        @Test
        void reservation_plus_lente_que_le_timeout_renvoie_IN_PROGRESS_puis_CONFIRMED_avec_la_meme_cle()
                throws InterruptedException {
            var fastTimeout = new TravelBookingService(provider, store, approvals, clock, executor, Duration.ofMillis(50));
            provider.setBookingDelay(Duration.ofMillis(400));
            Offer offer = anOffer();
            String key = newKey();
            fastTimeout.createBooking(bookingOf(offer, key));
            approvals.approve(key);

            assertThat(fastTimeout.createBooking(bookingOf(offer, key)).status()).isEqualTo(BookingStatus.IN_PROGRESS);
            // Rappel pendant la réservation : renvoie l'état courant, ne relance rien.
            assertThat(fastTimeout.createBooking(bookingOf(offer, key)).status()).isEqualTo(BookingStatus.IN_PROGRESS);

            BookingResult result = awaitTerminal(() -> fastTimeout.createBooking(bookingOf(offer, key)));
            assertThat(result.status()).isEqualTo(BookingStatus.CONFIRMED);
            assertThat(result.pnr()).isNotBlank();
            assertThat(provider.bookingsCreated()).isEqualTo(1);
        }

        @Test
        void appels_concurrents_avec_la_meme_cle_ne_creent_qu_une_reservation() throws Exception {
            provider.setBookingDelay(Duration.ofMillis(100));
            Offer offer = anOffer();
            String key = newKey();
            service.createBooking(bookingOf(offer, key));
            approvals.approve(key);

            List<Callable<BookingResult>> calls = new ArrayList<>();
            for (int i = 0; i < 20; i++) {
                calls.add(() -> service.createBooking(bookingOf(offer, key)));
            }
            List<BookingResult> results = new ArrayList<>();
            try (var callers = Executors.newVirtualThreadPerTaskExecutor()) {
                for (Future<BookingResult> f : callers.invokeAll(calls)) {
                    results.add(f.get());
                }
            }

            BookingResult settled = awaitTerminal(() -> service.createBooking(bookingOf(offer, key)));
            Set<String> pnrs = results.stream().map(BookingResult::pnr).filter(p -> p != null)
                    .collect(Collectors.toSet());
            assertThat(pnrs).containsOnly(settled.pnr());
            assertThat(provider.bookingsCreated()).isEqualTo(1);
        }

        private BookingResult awaitTerminal(Callable<BookingResult> call) throws InterruptedException {
            long deadline = System.nanoTime() + Duration.ofSeconds(5).toNanos();
            while (System.nanoTime() < deadline) {
                try {
                    BookingResult result = call.call();
                    if (result.status() == BookingStatus.CONFIRMED) {
                        return result;
                    }
                } catch (Exception e) {
                    throw new AssertionError(e);
                }
                Thread.sleep(20);
            }
            throw new AssertionError("La réservation n'a pas abouti dans le délai");
        }
    }
}
