package io.github.kaabimohamed.travelmcp.domain;

import java.math.BigDecimal;
import java.util.regex.Pattern;

/** Montant et devise ISO 4217. La comparaison ignore l'échelle : 450 == 450.00. */
public record Money(BigDecimal amount, String currency) {

    private static final Pattern CURRENCY = Pattern.compile("^[A-Z]{3}$");

    public Money {
        if (amount == null || amount.signum() < 0) {
            throw ToolException.invalid("amount doit être un nombre positif");
        }
        if (currency == null || !CURRENCY.matcher(currency).matches()) {
            throw ToolException.invalid("currency doit être un code ISO 4217 sur trois lettres majuscules, ex. EUR");
        }
    }

    public static Money of(String amount, String currency) {
        return new Money(new BigDecimal(amount), currency);
    }

    public boolean sameAs(Money other) {
        return other != null && currency.equals(other.currency) && amount.compareTo(other.amount) == 0;
    }

    /** Forme canonique, utilisée dans l'empreinte du payload. */
    public String canonical() {
        return amount.stripTrailingZeros().toPlainString() + " " + currency;
    }
}
