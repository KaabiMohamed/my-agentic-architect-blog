package io.github.kaabimohamed.travelmcp.domain;

import java.util.Locale;

public enum Cabin {
    ECONOMY, PREMIUM, BUSINESS, FIRST;

    public static Cabin parse(String value) {
        if (value == null || value.isBlank()) {
            return ECONOMY;
        }
        try {
            return Cabin.valueOf(value.trim().toUpperCase(Locale.ROOT));
        } catch (IllegalArgumentException e) {
            throw ToolException.invalid("cabin doit valoir economy, premium, business ou first");
        }
    }
}
