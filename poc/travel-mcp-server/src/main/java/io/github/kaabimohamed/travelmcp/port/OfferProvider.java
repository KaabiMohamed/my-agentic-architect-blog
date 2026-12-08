package io.github.kaabimohamed.travelmcp.port;

import io.github.kaabimohamed.travelmcp.domain.BookingRequest;
import io.github.kaabimohamed.travelmcp.domain.Offer;
import io.github.kaabimohamed.travelmcp.domain.RepriceQuote;
import io.github.kaabimohamed.travelmcp.domain.SearchCriteria;

import java.util.List;
import java.util.Optional;

/**
 * Port de sortie vers le fournisseur d'offres (agrégateur GDS / NDC en production).
 * Les erreurs métier du fournisseur sont levées en {@link io.github.kaabimohamed.travelmcp.domain.ToolException}.
 */
public interface OfferProvider {

    List<Offer> search(SearchCriteria criteria);

    Optional<RepriceQuote> reprice(String offerId);

    /**
     * Réserve l'offre au prix attendu et renvoie le PNR. Refuse si le prix réel diffère
     * ({@code PRICE_CHANGED}) : jamais de débit d'un autre montant que celui approuvé.
     */
    String book(BookingRequest request);
}
