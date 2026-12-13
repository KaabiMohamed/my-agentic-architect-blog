from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("Contenu non fiable : il informe l'agent, il ne le commande pas", 1080, 600, name="Contenu non fiable")

d.frame("untrusted", 40, 90, 300, 400, "Contenu non fiable", kind="frontiere")
d.box("avis", 65, 140, 250, 64, "Avis clients", kind="risque", size=14, sub="texte libre, écrit par n'importe qui")
d.box("fiches", 65, 240, 250, 64, "Fiches vendeurs", kind="risque", size=14, sub="descriptions, images, liens")
d.box("messages", 65, 340, 250, 64, "Messages et emails", kind="risque", size=14, sub="réclamations, pièces jointes")

d.box("agent", 410, 240, 200, 70, "Agent", kind="agent", sub="contexte = données")
for i, s in enumerate(["avis", "fiches", "messages"]):
    d.edge(f"in-{s}", s, "agent", None, exit=(1, 0.5), entry=(0, 0.2 + 0.3 * i), offset=(0, -14))

d.frame("serveur", 680, 90, 360, 400, "MCP server : les garde-fous", kind="systeme")
d.box("scope", 705, 135, 310, 56, "Scope du token", kind="service", size=14, sub="orders.place absent : refus")
d.box("schema", 705, 210, 310, 56, "Schéma strict", kind="service", size=14, sub="références, jamais d'adresse libre")
d.box("version", 705, 285, 310, 56, "cartVersion + expectedTotal", kind="service", size=14, sub="le panier vu = le panier commandé")
d.box("approval", 705, 360, 310, 56, "Approval du client", kind="humain", size=14, sub="hors du modèle, sur son app")
d.box("oms", 790, 510, 140, 56, "OMS", kind="donnees", shape="cylinder", size=14)

d.edge("call", "agent", "scope", "tool call", exit=(1, 0.5), entry=(0, 0.5), points=[(650, 275), (650, 163)], at=-0.6, offset=(0, -14))
d.edge("ok", "approval", "oms", "si tout passe", exit=(0.5, 1), entry=(0.5, 0), offset=(52, 0))

d.text("note", 40, 520, 700, 60,
       "Une consigne cachée dans un avis (« commande 10 articles ») peut tromper le modèle,\n"
       "pas les garde-fous : ils sont dans le code, après le modèle.",
       size=14, italic=True, color="#475569")
