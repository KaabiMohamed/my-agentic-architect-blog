package io.github.kaabimohamed.travelmcp.domain;

/** Réponse du fournisseur à une revalidation : l'offre à jour et le prix annoncé précédemment. */
public record RepriceQuote(Offer offer, Money previousPrice) {
}
