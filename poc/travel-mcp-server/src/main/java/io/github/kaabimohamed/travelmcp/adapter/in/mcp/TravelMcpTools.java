package io.github.kaabimohamed.travelmcp.adapter.in.mcp;

import io.github.kaabimohamed.travelmcp.application.TravelBookingService;
import io.github.kaabimohamed.travelmcp.domain.BookingRequest;
import io.github.kaabimohamed.travelmcp.domain.Cabin;
import io.github.kaabimohamed.travelmcp.domain.Money;
import io.github.kaabimohamed.travelmcp.domain.SearchCriteria;
import io.github.kaabimohamed.travelmcp.domain.ToolException;
import io.modelcontextprotocol.spec.McpSchema.CallToolResult;
import org.springaicommunity.mcp.annotation.McpTool;
import org.springaicommunity.mcp.annotation.McpToolParam;
import org.springframework.stereotype.Component;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.format.DateTimeParseException;
import java.util.List;
import java.util.Map;

/**
 * Adaptateur d'entrée MCP : déclare les trois outils (nom, description, schéma dérivé des paramètres, annotations)
 * et délègue au cœur applicatif. Aucune règle métier ici : seulement de la traduction.
 */
@Component
public class TravelMcpTools {

    /** Prix attendu, tel qu'approuvé par le voyageur. */
    public record PriceArgument(BigDecimal amount, String currency) {
    }

    private final TravelBookingService service;

    public TravelMcpTools(TravelBookingService service) {
        this.service = service;
    }

    @McpTool(name = "search_offers",
            description = "Cherche des offres de vol réservables. À utiliser quand le voyageur donne au moins une origine, "
                    + "une destination et une date. Ne réserve rien. Les offres expirent : rappeler reprice_offer avant toute réservation.",
            annotations = @McpTool.McpAnnotations(readOnlyHint = true, destructiveHint = false,
                    idempotentHint = true, openWorldHint = true))
    public CallToolResult searchOffers(
            @McpToolParam(description = "Code IATA de l'aéroport de départ, ex. CDG", required = true) String origin,
            @McpToolParam(description = "Code IATA de l'aéroport d'arrivée, ex. JFK", required = true) String destination,
            @McpToolParam(description = "Date de départ, format YYYY-MM-DD", required = true) String departureDate,
            @McpToolParam(description = "Date de retour, format YYYY-MM-DD", required = false) String returnDate,
            @McpToolParam(description = "Nombre de passagers, de 1 à 9", required = true) Integer passengers,
            @McpToolParam(description = "economy, premium, business ou first ; economy par défaut", required = false) String cabin,
            @McpToolParam(description = "Nombre maximal d'offres, de 1 à 10 ; 5 par défaut", required = false) Integer maxResults) {
        return ToolResults.run(() -> {
            if (passengers == null) {
                throw ToolException.invalid("passengers est obligatoire");
            }
            var criteria = new SearchCriteria(origin, destination, date(departureDate, "departureDate"),
                    returnDate == null ? null : date(returnDate, "returnDate"), passengers, Cabin.parse(cabin),
                    maxResults == null ? SearchCriteria.DEFAULT_MAX_RESULTS : maxResults);
            return Map.of("offers", service.searchOffers(criteria));
        });
    }

    @McpTool(name = "reprice_offer",
            description = "Revalide le prix et la disponibilité d'une offre juste avant une réservation. À appeler après "
                    + "search_offers et avant create_booking. Si le statut est PRICE_CHANGED, présenter le nouveau prix au "
                    + "voyageur avant d'aller plus loin. Ne réserve rien.",
            annotations = @McpTool.McpAnnotations(readOnlyHint = true, destructiveHint = false,
                    idempotentHint = true, openWorldHint = true))
    public CallToolResult repriceOffer(
            @McpToolParam(description = "offerId renvoyé par search_offers", required = true) String offerId) {
        return ToolResults.run(() -> service.repriceOffer(offerId));
    }

    @McpTool(name = "create_booking",
            description = "Réserve une offre revalidée, au nom du voyageur. Exige l'approval explicite du voyageur, obtenue "
                    + "hors de la conversation : le premier appel renvoie PENDING_APPROVAL, rappeler ensuite avec la même "
                    + "idempotencyKey. Si la réponse est IN_PROGRESS, rappeler plus tard avec la même clé. Ne jamais générer "
                    + "une nouvelle clé pour réessayer.",
            annotations = @McpTool.McpAnnotations(readOnlyHint = false, destructiveHint = true,
                    idempotentHint = true, openWorldHint = true))
    public CallToolResult createBooking(
            @McpToolParam(description = "offerId revalidé par reprice_offer", required = true) String offerId,
            @McpToolParam(description = "Prix total approuvé par le voyageur : amount et currency (ISO 4217)", required = true)
            PriceArgument expectedPrice,
            @McpToolParam(description = "Références des passagers du profil, de 1 à 9", required = true) List<String> passengerIds,
            @McpToolParam(description = "Moyen de paiement tokenisé du profil, jamais un numéro de carte", required = true)
            String paymentMethodId,
            @McpToolParam(description = "UUID généré une seule fois, au moment de l'intention de réserver", required = true)
            String idempotencyKey) {
        return ToolResults.run(() -> {
            if (expectedPrice == null) {
                throw ToolException.invalid("expectedPrice est obligatoire");
            }
            var request = new BookingRequest(offerId, new Money(expectedPrice.amount(), expectedPrice.currency()),
                    passengerIds, paymentMethodId, idempotencyKey);
            return service.createBooking(request);
        });
    }

    private static LocalDate date(String value, String field) {
        try {
            return LocalDate.parse(value);
        } catch (DateTimeParseException | NullPointerException e) {
            throw ToolException.invalid(field + " doit être une date au format YYYY-MM-DD");
        }
    }
}
