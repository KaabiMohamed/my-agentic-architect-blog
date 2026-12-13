"""Un vol annulé, délégué en A2A : diagramme dynamique C4, style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Un vol annulé, délégué en A2A", 1140, 820, name="Vol annulé")

c4.frontiere(d, "opaque", 565, 78, 545, 612, "Distributeur : opaque pour l'assistant")

c4.personne(d, "v", 40, 110, "Voyageur", w=200, h=80)
c4.container(d, "a", 310, 110, "Assistant", "application", "A2A client", agent=True, w=200, h=80)
c4.container(d, "g", 590, 110, "Disruption agent", "application", "A2A server du distributeur", agent=True, w=230, h=80)
c4.container(d, "o", 860, 110, "Internal tools", "application", "MCP · REST", w=220, h=80)
for e in ("v", "a", "g", "o"):
    c4.ligne_de_vie(d, e, 670)

messages = [
    ("a", "g", "lit l'Agent Card", "A2A", False),
    ("a", "g", "envoie SendMessage (PNR)", "A2A", False),
    ("g", "a", "répond task : working", "A2A", True),
    ("g", "o", "interroge availability, pricing, policy", "MCP ou REST", False),
    ("o", "g", "renvoie deux options valides", None, True),
    ("g", "a", "passe en input-required (A ou B)", "A2A", False),
    ("a", "v", "propose A ou B", None, False),
    ("v", "a", "choisit A", None, True),
    ("a", "g", "envoie SendMessage (choix A)", "A2A", False),
    ("g", "o", "lance booking, ticketing", "MCP ou REST", False),
    ("g", "a", "clôt en completed + artifact (PNR)", "A2A", True),
]
for i, (s, t, label, techno, retour) in enumerate(messages):
    c4.message(d, f"m{i + 1}", s, t, 235 + i * 42, label, techno, n=i + 1, reponse=retour)

d.text("note", 40, 712, 1060, 30,
       "L'assistant ne voit que des task states et un artifact. À l'étape 6, l'agent rend la décision à l'humain (human-in-the-loop).",
       size=14, italic=True, color="#475569")
c4.legende(d, 40, 765, largeur_case=170)
