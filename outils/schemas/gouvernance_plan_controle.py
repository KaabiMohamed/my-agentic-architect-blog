"""Le control plane de gouvernance autour des agents et des outils. Diagramme de containers C4."""
import c4

TYPE_SCHEMA = "containers"

d = c4.diagramme("containers", "Control plane de gouvernance autour des agents et des outils", 1190, 800,
                 name="Gouvernance")

# Control plane
c4.frontiere(d, "cp", 30, 80, 1130, 175, "Control plane de gouvernance")
c4.container(d, "registry", 50, 125, "Agent & tool registry", "application", "owner · scopes · evals · statut",
             w=210, h=100, size=14)
c4.container(d, "policy", 340, 125, "Policy engine (PDP)", "OPA", "policy-as-code", w=230, h=100, size=14)
c4.container(d, "budget", 615, 125, "Quotas et budgets", "application", "par tenant · par agent", w=230, h=100, size=14)
c4.container(d, "kill", 890, 125, "Kill switch", "application", "agent · outil · tenant", w=240, h=100, size=14)

c4.relation(d, "r-p", "registry", "policy", "publie\nle bundle", exit=(1, 0.5), entry=(0, 0.5), pos=(266, 140, 72))

# Runtime
c4.frontiere(d, "rt", 30, 295, 1130, 385, "Runtime")
c4.container(d, "a1", 50, 345, "Assistant voyage", "application", agent=True, w=210, h=75, size=14)
c4.container(d, "a2", 50, 440, "Agent servicing", "application", agent=True, w=210, h=75, size=14)
c4.container(d, "gw", 360, 345, "Tool gateway (PEP)", "application",
             "identité · tenant · décision de policy · budget · approval · écriture d'audit", w=770, h=170)

c4.relation(d, "a1-gw", "a1", "gw", "envoie un\ntool call", exit=(1, 0.5), entry=(0, 37.5 / 170), pos=(268, 343, 90))
c4.relation(d, "a2-gw", "a2", "gw", "envoie un\ntool call", exit=(1, 0.5), entry=(0, 132.5 / 170), pos=(268, 438, 90))

c4.relation(d, "gw-p", "gw", "policy", "demande allow / deny\n+ obligations", exit=(95 / 770, 0), entry=(0.5, 1),
            pos=(462, 262, 160))
c4.relation(d, "gw-b", "gw", "budget", "lit le quota\nrestant", reponse=True, exit=(370 / 770, 0), entry=(0.5, 1),
            pos=(737, 262, 110))
c4.relation(d, "k-gw", "kill", "gw", "stop", exit=(0.5, 1), entry=(650 / 770, 0), pos=(1017, 272, 60))

# Outils, approval, audit
c4.container(d, "approval", 50, 575, "Approval service", "CIBA", "push", w=210, h=80, size=14)
outils = [("t1", 415, "search_offers", "lecture"), ("t2", 600, "create_booking", "écriture · approval"),
          ("t3", 785, "refund_booking", "écriture · plafond")]
for id, x, nom, desc in outils:
    c4.container(d, id, x, 575, nom, "application", desc, w=170, h=80, size=14)
    c4.relation(d, f"gw-{id}", "gw", id, "appelle", exit=((x + 85 - 360) / 770, 1), entry=(0.5, 0),
                pos=(x + 90, 532, 70))
c4.base(d, "audit", 970, 565, "Audit log", "stockage objet WORM", "append-only", w=185, h=100, size=14)
c4.relation(d, "gw-audit", "gw", "audit", "écrit un\névénement", exit=(702.5 / 770, 1), entry=(0.5, 0),
            pos=(1068, 522, 85))
c4.relation(d, "gw-ap", "gw", "approval", "déclenche\nune approval", exit=(25 / 770, 1), entry=(1, 0.5),
            points=[(385, 615)], pos=(270, 530, 100))

d.text("note", 30, 700, 1130, 30,
       "Les agents n'appellent jamais un outil en direct : chaque tool call passe par le PEP, qui décide, compte et trace.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 750, largeur_case=170)
