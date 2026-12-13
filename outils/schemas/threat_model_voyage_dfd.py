"""Threat model voyage : data flow diagram en containers C4, frontières de confiance en groupes."""
import c4

TYPE_SCHEMA = "containers"

d = c4.diagramme("containers", "Threat model voyage : flux de données et frontières de confiance", 1400, 850,
                 name="Threat model DFD")

# Côté voyageur et contenu tiers : hors contrôle de la plateforme
c4.groupe(d, "tb-ext", 15, 100, 230, 340, "Confiance : côté voyageur")
c4.personne(d, "voyageur", 35, 135, "Voyageur", "chat · app mobile", w=180, h=80)
c4.systeme(d, "assistant", 35, 300, "Assistant externe", "LLM · client MCP · tenant tiers", externe=True,
           w=180, h=100)
c4.groupe(d, "tb-tiers", 15, 500, 230, 160, "Confiance : contenu tiers")
c4.systeme(d, "contenu", 35, 540, "Emails, PDF, avis", "pages web, descriptions fournisseurs", externe=True,
           w=180, h=100)

# Identité et edge
c4.groupe(d, "tb-idp", 305, 100, 205, 135, "Confiance : identité")
c4.systeme(d, "idp", 335, 130, "Identity provider", "OIDC · STS", externe=True, w=160, h=90)
c4.groupe(d, "tb-edge", 305, 270, 195, 160, "Confiance : edge")
c4.container(d, "gw", 330, 300, "API gateway", "application", "TLS · authN · quotas · rate limiting", w=155, h=100)

# Plateforme
c4.groupe(d, "tb-plat", 565, 100, 485, 620, "Confiance : plateforme agent-ready")
c4.base(d, "cache", 580, 130, "Search cache", "application", w=150, h=100, size=14)
c4.base(d, "idem", 735, 130, "Idempotency store", "Postgres", w=150, h=100, size=14)
c4.container(d, "approval", 890, 130, "Approval service", "application", w=145, h=100, size=14)
c4.container(d, "mcp", 580, 300, "MCP server", "application",
             "tool handlers · scopes · validation du schéma · token exchange", w=455, h=100)
c4.container(d, "orch", 580, 470, "Orchestrator", "Temporal", "booking saga", w=455, h=90)
c4.base(d, "audit", 580, 610, "Audit et traces", "OpenTelemetry", "audit des écritures", w=455, h=95)

# Systems of record et partenaires
c4.groupe(d, "tb-sor", 1140, 100, 255, 560, "Confiance : systems of record")
c4.systeme(d, "gds", 1165, 130, "Agrégateur GDS / NDC", "offres, prix", externe=True, w=200, h=90)
c4.systeme(d, "booking", 1165, 290, "Booking · ticketing", "PNR", externe=True, w=200, h=80)
c4.systeme(d, "psp", 1165, 420, "PSP", "paiement tokenisé", externe=True, w=200, h=80)
c4.systeme(d, "profil", 1165, 550, "Profil voyageur", "PII, documents", externe=True, w=200, h=80)

# Flux : les numéros 1 à 6 marquent les franchissements de frontière du tableau
c4.relation(d, "f-v-idp", "voyageur", "idp", "login,\nconsentement\n", "OIDC", n=4,
            exit=(1, 0.5), entry=(0, 0.5), pos=(250, 127, 85))
c4.relation(d, "f-v-a", "voyageur", "assistant", "envoie\nsa demande", exit=(0.5, 1), entry=(0.5, 0),
            pos=(131, 230, 90))
c4.relation(d, "f-a-c", "assistant", "contenu", "lit le contenu tiers :\ndonnée, pas instruction", n=5,
            reponse=True, exit=(0.5, 1), entry=(0.5, 0), pos=(133, 448, 175))
c4.relation(d, "f-a-gw", "assistant", "gw", "tools/call\n+ token\n", "MCP", n=1,
            exit=(1, 0.5), entry=(0, 0.5), pos=(250, 290, 80))
c4.relation(d, "f-gw-mcp", "gw", "mcp", "transmet\nl'appel\nauthentifié\n", "MCP", n=2,
            exit=(1, 0.5), entry=(0, 0.5), pos=(500, 357, 70))
c4.relation(d, "f-mcp-idp", "mcp", "idp", "échange le token\n(token exchange)", "OAuth2",
            exit=(0.03, 0), entry=(1, 0.75), points=[(593.65, 262), (535, 262), (535, 197.5)], pos=(330, 240, 190))
c4.relation(d, "f-mcp-cache", "mcp", "cache", "lit les\noffres", reponse=True,
            exit=(72.5 / 455, 0), entry=(0.5, 1), pos=(660, 248, 70))
c4.relation(d, "f-mcp-idem", "mcp", "idem", "écrit la\nclé", "SQL", exit=(227.5 / 455, 0), entry=(0.5, 1),
            pos=(815, 248, 70))
c4.relation(d, "f-mcp-appr", "mcp", "approval", "demande\nl'approval", exit=(382.5 / 455, 0), entry=(0.5, 1),
            pos=(970, 248, 75))
c4.relation(d, "f-mcp-orch", "mcp", "orch", "lance les écritures (saga)", "Temporal",
            exit=(0.5, 1), entry=(0.5, 0), pos=(816, 423, 240))
c4.relation(d, "f-orch-audit", "orch", "audit", "écrit l'audit\n", "OpenTelemetry",
            exit=(0.5, 1), entry=(0.5, 0), pos=(816, 566, 200))
c4.relation(d, "f-mcp-gds", "mcp", "gds", "cherche\noffres et prix", n=3, exit=(1, 0.2), entry=(0, 0.5),
            points=[(1052, 320), (1052, 175)], pos=(1060, 137, 100))
for id_, verbe, rep in (("booking", "réserve,\német le billet", False), ("psp", "paie\n(tokenisé)", False),
                        ("profil", "lit le profil\n(PII)", True)):
    y = d.boxes[id_].cy
    c4.relation(d, f"f-orch-{id_}", "orch", id_, verbe, n=3, reponse=rep, exit=(1, 0.5), entry=(0, 0.5),
                points=[(1070, 515), (1070, y)], pos=(1075, y - 38, 85))
c4.relation(d, "f-approval", "approval", "voyageur", "demande l'approval hors du modèle", "push ou CIBA", n=6,
            exit=(0.5, 0), entry=(0.8, 0), points=[(962.5, 82), (179, 82)], pos=(400, 62, 400))

d.text("note", 15, 745, 1375, 46,
       "Chaque groupe est une zone de confiance ; les numéros 1 à 6 marquent les flux qui franchissent une frontière de confiance (voir le tableau).\n"
       "Les réponses des fournisseurs (descriptions, conditions) reviennent aussi vers l'assistant : c'est du contenu tiers.",
       size=14, italic=True, color="#475569")
c4.legende(d, 15, 800, largeur_case=150)
