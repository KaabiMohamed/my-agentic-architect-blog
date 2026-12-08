package io.github.kaabimohamed.travelmcp.application;

import io.github.kaabimohamed.travelmcp.domain.BookingRequest;
import io.github.kaabimohamed.travelmcp.domain.Money;
import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.UUID;

import static org.assertj.core.api.Assertions.assertThat;

class PayloadFingerprintTest {

    private static final String KEY = UUID.randomUUID().toString();

    @Test
    void forme_canonique_ignore_l_echelle_du_montant_et_l_ordre_des_passagers() {
        var a = new BookingRequest("off_1", Money.of("450", "EUR"), List.of("pax_1", "pax_2"), "pm_1", KEY);
        var b = new BookingRequest("off_1", Money.of("450.00", "EUR"), List.of("pax_2", "pax_1"), "pm_1", KEY);
        assertThat(PayloadFingerprint.of(a)).isEqualTo(PayloadFingerprint.of(b));
    }

    @Test
    void un_champ_different_change_l_empreinte() {
        var a = new BookingRequest("off_1", Money.of("450", "EUR"), List.of("pax_1"), "pm_1", KEY);
        var b = new BookingRequest("off_1", Money.of("451", "EUR"), List.of("pax_1"), "pm_1", KEY);
        var c = new BookingRequest("off_1", Money.of("450", "EUR"), List.of("pax_1"), "pm_2", KEY);
        assertThat(PayloadFingerprint.of(a)).isNotEqualTo(PayloadFingerprint.of(b)).isNotEqualTo(PayloadFingerprint.of(c));
    }
}
