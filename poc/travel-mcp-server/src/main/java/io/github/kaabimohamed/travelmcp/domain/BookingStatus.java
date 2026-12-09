package io.github.kaabimohamed.travelmcp.domain;

/** Statuts non terminaux ou de succès de create_booking. Les échecs sortent en erreurs typées. */
public enum BookingStatus {
    PENDING_APPROVAL, IN_PROGRESS, CONFIRMED
}
