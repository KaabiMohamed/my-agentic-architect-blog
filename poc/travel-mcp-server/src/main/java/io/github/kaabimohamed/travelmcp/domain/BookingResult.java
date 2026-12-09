package io.github.kaabimohamed.travelmcp.domain;

/**
 * Sortie de create_booking. {@code nextStep} dit au modèle quoi faire : c'est un hint, comme pour les erreurs.
 */
public record BookingResult(BookingStatus status, String idempotencyKey, String offerId, Money totalPrice,
                            String pnr, String nextStep) {

    public static BookingResult pendingApproval(BookingIntent intent) {
        return new BookingResult(BookingStatus.PENDING_APPROVAL, intent.idempotencyKey(), intent.request().offerId(),
                intent.request().expectedPrice(), null,
                "Une demande d'approval a été envoyée au voyageur, hors de la conversation. "
                        + "Rappeler create_booking avec la même idempotencyKey et les mêmes arguments une fois l'approval donnée.");
    }

    public static BookingResult inProgress(BookingIntent intent) {
        return new BookingResult(BookingStatus.IN_PROGRESS, intent.idempotencyKey(), intent.request().offerId(),
                intent.request().expectedPrice(), null,
                "La réservation est en cours. Rappeler plus tard avec la même idempotencyKey ; ne jamais générer de nouvelle clé.");
    }

    public static BookingResult confirmed(BookingIntent intent) {
        return new BookingResult(BookingStatus.CONFIRMED, intent.idempotencyKey(), intent.request().offerId(),
                intent.request().expectedPrice(), intent.pnr(),
                "Réservation confirmée. Communiquer le PNR au voyageur.");
    }
}
