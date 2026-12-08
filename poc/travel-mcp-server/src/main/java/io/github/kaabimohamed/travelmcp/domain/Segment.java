package io.github.kaabimohamed.travelmcp.domain;

import java.time.LocalDate;

public record Segment(String flightNumber, String from, String to, LocalDate date) {
}
