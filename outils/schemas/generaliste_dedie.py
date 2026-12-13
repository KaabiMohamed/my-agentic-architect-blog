"""Un seul MCP server, deux façons de le servir : diagramme de containers C4."""
import c4

TYPE_SCHEMA = "containers"

d = c4.diagramme("containers", "Un seul MCP server, deux façons de le servir", 1400, 880,
                 name="Généraliste ou agent dédié")

c4.groupe(d, "gen", 20, 70, 300, 300, "IA généraliste")
c4.personne(d, "user1", 45, 110, "Client", "dans son assistant habituel", w=250, h=80)
c4.systeme(d, "assistant", 45, 245, "Assistant généraliste", "prompt et modèle hors de ton contrôle",
           externe=True, w=250, h=100)

c4.groupe(d, "ded", 20, 430, 300, 300, "Agent dédié")
c4.container(d, "agent", 45, 470, "Agent du marchand", "application", "prompt, modèle, UI, evals sous ton contrôle",
             agent=True, w=250, h=100)
c4.personne(d, "user2", 45, 625, "Client", "sur ton site ou ton app", w=250, h=80)

c4.frontiere(d, "plateforme", 400, 70, 980, 520, "Ta plateforme")
c4.container(d, "a2a", 450, 350, "A2A server", "A2A", "délégation d'une mission entière", agent=True, w=240, h=95)
c4.container(d, "mcp", 800, 240, "MCP server", "MCP",
             "tool contracts + garde-fous ; guidage dans les réponses : facets, relaxations, hints",
             w=270, h=150)
c4.base(d, "backends", 1140, 250, "Systèmes existants", "application",
        "catalogue, panier, gestion des commandes (OMS)", w=220, h=130)

c4.relation(d, "g1", "user1", "assistant", "converse avec", exit=(0.5, 1), entry=(0.5, 0), pos=(178, 205, 110))
c4.relation(d, "g2", "assistant", "mcp", "appelle les outils", "MCP, tools/call", exit=(1, 0.5), entry=(0, 55 / 150),
            pos=(420, 270, 300))
c4.relation(d, "g3", "assistant", "a2a", "variante : délègue une mission entière", "A2A",
            exit=(1, 0.85), entry=(0, 0.5), points=[(370, 330), (370, 397.5)], pos=(450, 312, 330))
c4.relation(d, "d3", "a2a", "agent", "fait exécuter la mission", "A2A", exit=(0.5, 1), entry=(1, 0.4),
            points=[(570, 510)], pos=(420, 485, 200))
c4.relation(d, "d1", "user2", "agent", "converse avec", exit=(0.5, 0), entry=(0.5, 1), pos=(178, 588, 110))
c4.relation(d, "d2", "agent", "mcp", "appelle les outils", "MCP, tools/call", exit=(1, 0.75), entry=(0.5, 1),
            points=[(935, 545)], pos=(620, 550, 300))
c4.relation(d, "m1", "mcp", "backends", "appelle", exit=(1, 0.5), entry=(0, 0.5), pos=(1078, 290, 60))

d.text("note", 30, 750, 1360, 44,
       "Les tool contracts sont l'actif : construits une fois, servis aux deux. Moins tu contrôles le client, "
       "plus le guidage doit vivre dans les réponses du serveur.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 815, largeur_case=150)
