package io.github.kaabimohamed.travelmcp.domain;

import java.util.List;
import java.util.UUID;

/**
 * Arguments de create_booking. Les passagers et le moyen de paiement sont des références,
 * jamais des données personnelles ni un numéro de carte.
 */
public record BookingRequest(String offerId, Money expectedPrice, List<String> passengerIds,
                             String paymentMethodId, String idempotencyKey) {

    public BookingRequest {
        requireText(offerId, "offerId");
        if (expectedPrice == null) {
            throw ToolException.invalid("expectedPrice est obligatoire : c'est le prix approuvé par le voyageur");
        }
        if (passengerIds == null || passengerIds.isEmpty() || passengerIds.size() > 9) {
            throw ToolException.invalid("passengerIds doit contenir de 1 à 9 références de passagers");
        }
        passengerIds.forEach(id -> requireText(id, "passengerIds[]"));
        passengerIds = List.copyOf(passengerIds);
        requireText(paymentMethodId, "paymentMethodId");
        requireUuid(idempotencyKey);
    }

    private static void requireText(String value, String field) {
        if (value == null || value.isBlank()) {
            throw ToolException.invalid(field + " est obligatoire");
        }
    }

    private static void requireUuid(String key) {
        try {
            UUID.fromString(key);
        } catch (RuntimeException e) {
            throw ToolException.invalid("idempotencyKey doit être un UUID, généré une seule fois au moment de l'intention de réserver");
        }
    }
}
