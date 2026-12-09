package io.github.kaabimohamed.travelmcp.domain;

/** PRICE_CHANGED est un résultat métier normal, pas une erreur : il amène l'agent à consulter le voyageur. */
public enum RepriceStatus {
    CONFIRMED, PRICE_CHANGED, EXPIRED
}
