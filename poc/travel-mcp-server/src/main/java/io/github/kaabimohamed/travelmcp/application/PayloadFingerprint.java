package io.github.kaabimohamed.travelmcp.application;

import io.github.kaabimohamed.travelmcp.domain.BookingRequest;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.List;

/**
 * Empreinte SHA-256 d'une forme canonique du payload de create_booking.
 * Canonique : montant sans zéros inutiles (450 == 450.00), passagers triés. La clé elle-même n'en fait pas partie.
 */
public final class PayloadFingerprint {

    private PayloadFingerprint() {
    }

    public static String of(BookingRequest request) {
        List<String> passengers = request.passengerIds().stream().sorted().toList();
        String canonical = String.join("|",
                "offerId=" + request.offerId(),
                "expectedPrice=" + request.expectedPrice().canonical(),
                "passengerIds=" + String.join(",", passengers),
                "paymentMethodId=" + request.paymentMethodId());
        try {
            byte[] hash = MessageDigest.getInstance("SHA-256").digest(canonical.getBytes(StandardCharsets.UTF_8));
            return HexFormat.of().formatHex(hash);
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException("SHA-256 indisponible", e);
        }
    }
}
