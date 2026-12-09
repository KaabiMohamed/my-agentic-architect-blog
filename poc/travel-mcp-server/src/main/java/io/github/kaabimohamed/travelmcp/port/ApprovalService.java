package io.github.kaabimohamed.travelmcp.port;

import io.github.kaabimohamed.travelmcp.domain.ApprovalStatus;

/**
 * Port vers le service d'approval hors du modèle (push applicatif ou CIBA en production).
 * Une demande est liée à la paire (idempotency key, empreinte du payload) : l'accord porte sur un payload précis.
 * Il n'existe aucun outil MCP pour approuver : le modèle ne peut pas fabriquer un accord.
 */
public interface ApprovalService {

    /** Crée la demande et notifie le voyageur. Idempotent : une seule demande par clé. */
    void requestApproval(String idempotencyKey, String payloadFingerprint, String summary);

    /** Statut de la demande pour ce payload. Une demande inconnue est {@code PENDING}. */
    ApprovalStatus statusOf(String idempotencyKey, String payloadFingerprint);
}
