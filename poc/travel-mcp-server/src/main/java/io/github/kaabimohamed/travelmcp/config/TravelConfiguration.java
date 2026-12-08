package io.github.kaabimohamed.travelmcp.config;

import io.github.kaabimohamed.travelmcp.adapter.out.memory.InMemoryIdempotencyStore;
import io.github.kaabimohamed.travelmcp.adapter.out.memory.SimulatedApprovalService;
import io.github.kaabimohamed.travelmcp.adapter.out.memory.SimulatedOfferProvider;
import io.github.kaabimohamed.travelmcp.application.TravelBookingService;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.time.Clock;
import java.time.Duration;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Assemblage des ports et des adaptateurs : le seul endroit qui connaît les implémentations. */
@Configuration
public class TravelConfiguration {

    @Bean
    Clock clock() {
        return Clock.systemUTC();
    }

    @Bean
    SimulatedOfferProvider offerProvider(Clock clock, @Value("${travel.offer-ttl:PT15M}") Duration offerTtl) {
        return new SimulatedOfferProvider(clock, offerTtl);
    }

    @Bean
    InMemoryIdempotencyStore idempotencyStore() {
        return new InMemoryIdempotencyStore();
    }

    @Bean
    SimulatedApprovalService approvalService(Clock clock, @Value("${travel.approval-ttl:PT15M}") Duration approvalTtl) {
        return new SimulatedApprovalService(clock, approvalTtl);
    }

    @Bean(destroyMethod = "close")
    ExecutorService bookingExecutor() {
        return Executors.newVirtualThreadPerTaskExecutor();
    }

    @Bean
    TravelBookingService travelBookingService(SimulatedOfferProvider offers, InMemoryIdempotencyStore store,
                                              SimulatedApprovalService approvals, Clock clock,
                                              ExecutorService bookingExecutor,
                                              @Value("${travel.booking-timeout:PT30S}") Duration bookingTimeout) {
        return new TravelBookingService(offers, store, approvals, clock, bookingExecutor, bookingTimeout);
    }
}
