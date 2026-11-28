from schemas import Diagram

d = Diagram("Assistant de voyage IA · C4 niveau 2 : conteneurs", 1080, 730, name="C4 conteneurs")

d.box("assistant", 30, 260, 140, 80, "Assistant IA\nexterne", kind="externe", size=14)
d.frame("plateforme", 230, 80, 810, 600, "Plateforme de voyage agent-ready", kind="systeme")

d.box("passerelle", 255, 250, 160, 100, "Passerelle API", kind="service", size=15, sub="authentification,\nscopes, quotas")
d.box("exposition", 445, 250, 175, 100, "Exposition agentique", kind="agent", size=15, sub="serveur MCP, serveur A2A,\ncatalogue d'outils")
d.box("orchestrateur", 650, 250, 165, 100, "Orchestrateur", kind="agent", size=15, sub="workflow durable,\nsaga, reprise")
d.box("cache", 650, 110, 165, 80, "Cache de recherche", kind="donnees", shape="cylinder", size=14, sub="tient le look-to-book")

services = [("recherche", "Recherche"), ("tarification", "Tarification"), ("reservation", "Réservation"),
            ("paiement", "Paiement"), ("servicing", "Servicing")]
for i, (id, label) in enumerate(services):
    y = 110 + i * 80
    d.box(id, 850, y, 165, 60, label, kind="service", size=15)
    d.edge(f"o-{id}", "orchestrateur", id, exit=(1, 0.5), entry=(0, 0.5), points=[(832, 300), (832, y + 30)])

d.box("reference", 850, 520, 165, 80, "Systèmes de référence", kind="donnees", shape="cylinder", size=13,
      sub="inventaire, tarifs, PNR")
d.box("observabilite", 255, 520, 560, 80, "Observabilité et gouvernance", kind="note", size=15,
      sub="traces de bout en bout · audit · évaluations · coût des tokens et des appels")

d.edge("a-p", "assistant", "passerelle", "MCP · A2A", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("p-e", "passerelle", "exposition", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e-o", "exposition", "orchestrateur", exit=(1, 0.5), entry=(0, 0.5))
d.edge("e-c", "exposition", "cache", "lecture d'abord", exit=(0.5, 0), entry=(0, 0.5), points=[(532.5, 150)], at=0.3)
d.edge("s-r", "servicing", "reference", "source de vérité", exit=(0.5, 1), entry=(0.5, 0), offset=(52, 0))
d.edge("obs", "observabilite", "orchestrateur", None, exit=(0.7, 0), entry=(0.5, 1), dashed=True, arrow="none", color="#94a3b8")
d.edge("obs2", "observabilite", "exposition", None, exit=(0.34, 0), entry=(0.5, 1), dashed=True, arrow="none", color="#94a3b8")
d.edge("obs3", "observabilite", "passerelle", None, exit=(0.05, 0), entry=(0.5, 1), dashed=True, arrow="none", color="#94a3b8")

d.text("note", 40, 695, 1000, 30,
       "L'exposition offre des capacités métier, pas un miroir des API ; les écritures passent par l'orchestrateur.",
       size=14, italic=True, color="#475569")
