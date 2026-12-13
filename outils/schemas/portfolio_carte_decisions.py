from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("Assistant de voyage IA · carte des décisions d'architecture", 1140, 730, name="Carte des ADR")

# --- Cartes ADR (en haut) ---------------------------------------------------
d.box("adr1", 24, 90, 236, 110, "ADR-001 · agent ou workflow", kind="note", size=14,
      sub="hybride : l'agent comprend\net conseille, le workflow écrit")
d.box("adr2", 280, 90, 270, 110, "ADR-002 · exposition", kind="note", size=14,
      sub="MCP pour les assistants,\nREST sur le même noyau,\nA2A différé")
d.box("adr4", 760, 90, 300, 110, "ADR-004 · orchestration durable", kind="note", size=14,
      sub="saga orchestrée (Temporal),\nKafka pour les événements\nà la frontière")

# --- Zones de l'ADR-001 -------------------------------------------------------
d.frame("z-agent", 190, 262, 210, 180, "Agent · ADR-001", kind="zone")
d.frame("z-wf", 660, 262, 456, 180, "Workflow · ADR-001", kind="systeme")

# --- Architecture -------------------------------------------------------------
d.box("voyageur", 24, 330, 110, 90, "Voyageur", kind="humain", size=15)
d.box("assistant", 215, 316, 160, 104, "Assistant IA\nexterne", kind="externe", size=14,
      sub="comprend, compare,\nconseille")
d.box("mcp", 450, 316, 160, 104, "MCP server", kind="outil", size=14,
      sub="search_offers\nreprice_offer\ncreate_booking")
d.box("orch", 700, 316, 170, 104, "Orchestrator", kind="agent", size=14,
      sub="Temporal\nworkflowId = K")
d.box("sor", 940, 316, 160, 104, "Systems of record", kind="donnees", shape="cylinder", size=13,
      sub="PNR, paiement,\nticketing")
d.box("approval", 450, 540, 160, 90, "Approval service", kind="service", size=14,
      sub="push ou CIBA,\nlié à (K, empreinte)")

d.box("adr3", 660, 535, 320, 100, "ADR-003 · approval hors du modèle", kind="note", size=14,
      sub="deux appels avec la même idempotency key K,\naccord donné sur un canal du voyageur")

# --- Flux -----------------------------------------------------------------------
d.edge("v-a", "voyageur", "assistant", "demande", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -16))
d.edge("a-m", "assistant", "mcp", "MCP", exit=(1, 0.5), entry=(0, 0.5), offset=(0, 18))
d.edge("m-o", "mcp", "orch", "écritures", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -16))
d.edge("o-s", "orch", "sor", "saga", exit=(1, 0.5), entry=(0, 0.5), offset=(0, 18))
d.edge("m-ap", "mcp", "approval", "PENDING_APPROVAL", exit=(0.5, 1), entry=(0.5, 0))
d.edge("v-ap", "voyageur", "approval", "approval out-of-band", exit=(0.5, 1), entry=(0, 0.5),
       points=[(79, 585)], start_arrow="block", at=0.3)

# --- Rattachement des ADR -------------------------------------------------------------
GRIS = "#94a3b8"
d.edge("c2", "adr2", None, p1=(412.5, 368), exit=(0.4769, 1), dashed=True, arrow="open", color=GRIS)
d.edge("c4", "adr4", None, p1=(905, 368), exit=(0.4833, 1), dashed=True, arrow="open", color=GRIS)
d.edge("c3", "adr3", "approval", exit=(0, 0.5), entry=(1, 0.5), dashed=True, arrow="open", color=GRIS)

d.text("note", 24, 680, 1092, 30,
       "Une même idempotency key K relie l'intention (ADR-003), l'approval et le workflow de la saga (ADR-004).",
       size=14, italic=True, color="#475569")
