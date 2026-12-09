package io.github.kaabimohamed.travelmcp.domain;

/**
 * Catalogue d'erreurs commun aux trois outils : chaque code porte son caractère retryable
 * et un hint qui dit au modèle quoi faire ensuite (fiche « Interfaces agent-ready »).
 */
public enum ErrorCode {

    INVALID_ARGUMENT(false, "Corriger l'argument indiqué ; s'il manque une information, la demander au voyageur."),
    INVALID_AIRPORT(false, "Demander au voyageur le code IATA exact de l'aéroport."),
    NO_AVAILABILITY(false, "Proposer d'autres dates ou d'autres aéroports au voyageur."),
    OFFER_NOT_FOUND(false, "Relancer search_offers."),
    OFFER_EXPIRED(false, "Relancer search_offers."),
    PRICE_CHANGED(false, "Relancer reprice_offer et redemander l'accord du voyageur sur le nouveau prix."),
    APPROVAL_DENIED(false, "S'arrêter et informer le voyageur ; ne pas réessayer."),
    APPROVAL_EXPIRED(false, "S'arrêter et informer le voyageur ; ne pas réessayer."),
    PAYMENT_DECLINED(false, "Proposer au voyageur un autre moyen de paiement de son profil."),
    IDEMPOTENCY_CONFLICT(false, "Même idempotencyKey, autre payload : bug côté agent. Ne pas réessayer avec cette clé."),
    BOOKING_FAILED(false, "Informer le voyageur : aucune réservation n'a été confirmée."),
    UPSTREAM_TIMEOUT(true, "Rappeler avec les mêmes arguments ; pour une écriture, avec la même idempotencyKey.");

    private final boolean retryable;
    private final String hint;

    ErrorCode(boolean retryable, String hint) {
        this.retryable = retryable;
        this.hint = hint;
    }

    public boolean retryable() {
        return retryable;
    }

    public String hint() {
        return hint;
    }
}
