package io.github.kaabimohamed.travelmcp.domain;

import java.time.LocalDate;
import java.util.regex.Pattern;

/** Arguments de search_offers, validés côté serveur quel que soit le schéma annoncé au client. */
public record SearchCriteria(String origin, String destination, LocalDate departureDate, LocalDate returnDate,
                             int passengers, Cabin cabin, int maxResults) {

    private static final Pattern IATA = Pattern.compile("^[A-Z]{3}$");
    public static final int DEFAULT_MAX_RESULTS = 5;

    public SearchCriteria {
        requireIata(origin, "origin");
        requireIata(destination, "destination");
        if (departureDate == null) {
            throw ToolException.invalid("departureDate est obligatoire (format YYYY-MM-DD)");
        }
        if (returnDate != null && returnDate.isBefore(departureDate)) {
            throw ToolException.invalid("returnDate doit être postérieure ou égale à departureDate");
        }
        if (passengers < 1 || passengers > 9) {
            throw ToolException.invalid("passengers doit être compris entre 1 et 9");
        }
        if (maxResults < 1 || maxResults > 10) {
            throw ToolException.invalid("maxResults doit être compris entre 1 et 10");
        }
        if (cabin == null) {
            cabin = Cabin.ECONOMY;
        }
    }

    private static void requireIata(String code, String field) {
        if (code == null || !IATA.matcher(code).matches()) {
            throw ToolException.invalid(field + " doit être un code IATA de trois lettres majuscules, ex. CDG");
        }
    }
}
