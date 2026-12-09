package io.github.kaabimohamed.travelmcp.adapter.in.web;

import io.github.kaabimohamed.travelmcp.adapter.out.memory.SimulatedApprovalService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

/**
 * Simule l'application du voyageur : c'est le canal hors du modèle par lequel arrive l'accord.
 * Volontairement absent du catalogue MCP. En production : push applicatif ou CIBA, authentifié par le voyageur.
 */
@RestController
@RequestMapping("/simulation/approvals/{idempotencyKey}")
public class ApprovalSimulationController {

    private final SimulatedApprovalService approvals;

    public ApprovalSimulationController(SimulatedApprovalService approvals) {
        this.approvals = approvals;
    }

    @GetMapping
    public ResponseEntity<Map<String, String>> show(@PathVariable String idempotencyKey) {
        return approvals.summaryOf(idempotencyKey)
                .map(summary -> ResponseEntity.ok(Map.of("idempotencyKey", idempotencyKey, "summary", summary)))
                .orElse(ResponseEntity.notFound().build());
    }

    @PostMapping("/approve")
    public ResponseEntity<Void> approve(@PathVariable String idempotencyKey) {
        return approvals.approve(idempotencyKey) ? ResponseEntity.noContent().build() : ResponseEntity.notFound().build();
    }

    @PostMapping("/deny")
    public ResponseEntity<Void> deny(@PathVariable String idempotencyKey) {
        return approvals.deny(idempotencyKey) ? ResponseEntity.noContent().build() : ResponseEntity.notFound().build();
    }
}
