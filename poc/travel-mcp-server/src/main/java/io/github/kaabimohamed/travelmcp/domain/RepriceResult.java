package io.github.kaabimohamed.travelmcp.domain;

import java.time.Instant;

/**
 * Sortie de reprice_offer. {@code newOfferId} reste null avec le fournisseur simulé :
 * il sert quand un fournisseur réémet l'offre lors de la revalidation.
 */
public record RepriceResult(RepriceStatus status, String offerId, Money price, Money previousPrice,
                            Instant expiresAt, String newOfferId) {
}
