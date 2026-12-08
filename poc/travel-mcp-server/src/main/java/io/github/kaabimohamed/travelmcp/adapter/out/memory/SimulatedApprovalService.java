package io.github.kaabimohamed.travelmcp.adapter.out.memory;

import io.github.kaabimohamed.travelmcp.domain.ApprovalStatus;
import io.github.kaabimohamed.travelmcp.port.ApprovalService;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentMap;

/**
 * Approval simulée. La notification au voyageur est remplacée par un journal ; la réponse du voyageur arrive
 * par {@link #approve(String)} ou {@link #deny(String)}, appelées par les tests ou par l'endpoint de simulation,
 * jamais par un outil MCP.
 */
public class SimulatedApprovalService implements ApprovalService {

    private record Pending(String fingerprint, String summary, ApprovalStatus status, Instant expiresAt) {
        Pending with(ApprovalStatus newStatus) {
            return new Pending(fingerprint, summary, newStatus, expiresAt);
        }
    }

    private final ConcurrentMap<String, Pending> requests = new ConcurrentHashMap<>();
    private final Clock clock;
    private final Duration ttl;

    public SimulatedApprovalService(Clock clock, Duration ttl) {
        this.clock = clock;
        this.ttl = ttl;
    }

    @Override
    public void requestApproval(String idempotencyKey, String payloadFingerprint, String summary) {
        requests.putIfAbsent(idempotencyKey,
                new Pending(payloadFingerprint, summary, ApprovalStatus.PENDING, clock.instant().plus(ttl)));
    }

    @Override
    public ApprovalStatus statusOf(String idempotencyKey, String payloadFingerprint) {
        Pending request = requests.get(idempotencyKey);
        if (request == null) {
            return ApprovalStatus.PENDING;
        }
        if (!request.fingerprint().equals(payloadFingerprint)) {
            // L'accord a été donné pour un autre payload : il ne vaut pas pour celui-ci.
            return ApprovalStatus.DENIED;
        }
        if (request.status() == ApprovalStatus.PENDING && !clock.instant().isBefore(request.expiresAt())) {
            return ApprovalStatus.EXPIRED;
        }
        return request.status();
    }

    /** Réponse du voyageur dans son application, hors de la conversation. */
    public boolean approve(String idempotencyKey) {
        return answer(idempotencyKey, ApprovalStatus.APPROVED);
    }

    public boolean deny(String idempotencyKey) {
        return answer(idempotencyKey, ApprovalStatus.DENIED);
    }

    public Optional<String> summaryOf(String idempotencyKey) {
        return Optional.ofNullable(requests.get(idempotencyKey)).map(Pending::summary);
    }

    public int requestCount() {
        return requests.size();
    }

    private boolean answer(String idempotencyKey, ApprovalStatus answer) {
        Pending updated = requests.computeIfPresent(idempotencyKey,
                (key, current) -> current.status() == ApprovalStatus.PENDING
                        && clock.instant().isBefore(current.expiresAt()) ? current.with(answer) : current);
        return updated != null && updated.status() == answer;
    }
}
