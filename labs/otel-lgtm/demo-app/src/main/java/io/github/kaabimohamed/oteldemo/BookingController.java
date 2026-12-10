package io.github.kaabimohamed.oteldemo;

import io.opentelemetry.api.GlobalOpenTelemetry;
import io.opentelemetry.api.common.AttributeKey;
import io.opentelemetry.api.common.Attributes;
import io.opentelemetry.api.metrics.LongCounter;
import io.opentelemetry.api.trace.Span;
import io.opentelemetry.api.trace.StatusCode;
import io.opentelemetry.api.trace.Tracer;
import io.opentelemetry.context.Scope;
import java.util.Map;
import java.util.UUID;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Profile;
import org.springframework.http.ResponseEntity;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestClient;

/**
 * booking-service : reprice l'offre auprès du pricing (HTTP), puis publie la réservation sur Kafka.
 * HTTP, Kafka et logs sont instrumentés par l'agent ; le span « booking.reprice » et la métrique
 * « bookings » sont écrits à la main, parce que l'agent ne connaît pas le métier.
 */
@RestController
@Profile("booking")
class BookingController {

    private static final Logger log = LoggerFactory.getLogger(BookingController.class);
    private static final AttributeKey<String> OUTCOME = AttributeKey.stringKey("booking.outcome");

    record BookingRequest(String offerId, int expectedPrice) {}

    record Quote(String offerId, int price) {}

    private final RestClient pricing;
    private final KafkaTemplate<String, String> kafka;
    private final Tracer tracer = GlobalOpenTelemetry.getTracer("booking-service");
    private final LongCounter bookings = GlobalOpenTelemetry.getMeter("booking-service")
            .counterBuilder("bookings")
            .setDescription("Réservations traitées, par issue")
            .setUnit("{booking}")
            .build();

    BookingController(RestClient.Builder builder, KafkaTemplate<String, String> kafka,
                      @Value("${app.pricing-url}") String pricingUrl) {
        this.pricing = builder.baseUrl(pricingUrl).build();
        this.kafka = kafka;
    }

    @PostMapping("/bookings")
    ResponseEntity<Map<String, Object>> create(@RequestBody BookingRequest request) {
        Quote quote = reprice(request.offerId());

        if (quote.price() != request.expectedPrice()) {
            // Résultat métier attendu : un événement sur le span, pas une erreur technique.
            Span.current().addEvent("price_changed", Attributes.of(
                    AttributeKey.longKey("price.expected"), (long) request.expectedPrice(),
                    AttributeKey.longKey("price.current"), (long) quote.price()));
            bookings.add(1, Attributes.of(OUTCOME, "price_changed"));
            log.info("Prix modifié pour l'offre {} : attendu {}, actuel {}",
                    request.offerId(), request.expectedPrice(), quote.price());
            return ResponseEntity.status(409).body(Map.of("status", "PRICE_CHANGED", "currentPrice", quote.price()));
        }

        String pnr = UUID.randomUUID().toString().substring(0, 6).toUpperCase();
        kafka.send("booking.confirmed", pnr, "{\"pnr\":\"" + pnr + "\",\"offerId\":\"" + request.offerId() + "\"}");
        bookings.add(1, Attributes.of(OUTCOME, "confirmed"));
        log.info("Réservation confirmée, PNR {}", pnr);
        return ResponseEntity.ok(Map.of("status", "CONFIRMED", "pnr", pnr));
    }

    private Quote reprice(String offerId) {
        Span span = tracer.spanBuilder("booking.reprice")
                .setAttribute("offer.id", offerId)
                .startSpan();
        try (Scope ignored = span.makeCurrent()) {
            return pricing.get().uri("/prices/{id}", offerId).retrieve().body(Quote.class);
        } catch (RuntimeException e) {
            span.recordException(e);
            span.setStatus(StatusCode.ERROR, "pricing indisponible");
            bookings.add(1, Attributes.of(OUTCOME, "error"));
            log.error("Repricing impossible pour l'offre {}", offerId);
            throw e;
        } finally {
            span.end();
        }
    }
}
